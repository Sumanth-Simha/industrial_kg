from __future__ import annotations

import time
from pathlib import Path

import pandas as pd

from graph_db.config import ENTITY_CONFIG
from graph_db.connection import Neo4jConnection
from graph_db.loaders.bulk_utils import (
    batch_rows,
    calculate_eta,
    calculate_rate,
    count_csv_rows,
    format_duration,
    get_memory_usage_mb,
    iter_csv_chunks,
    load_checkpoint,
    log_failed_batch,
    retry_batch,
    save_checkpoint,
)
from graph_db.utils.logger import logger


class RelationshipLoader:
    def __init__(self):
        self.conn = Neo4jConnection()
        self.csv_path = Path(__file__).resolve().parents[2] / "data" / "processed" / "relationships.csv"
        self.checkpoint_path = Path(__file__).resolve().parents[2] / "loader_checkpoint.json"
        self.failed_batches_path = Path(__file__).resolve().parents[2] / "failed_batches.log"
        self.read_chunk_size = 5000
        self.batch_size = 500
        self.id_lookup = {config["label"]: config["id"] for config in ENTITY_CONFIG.values()}
        self.summary: dict[str, dict[str, float | int | str]] = {}

    def _resume_state(self) -> tuple[int, int, int]:
        checkpoint = load_checkpoint(self.checkpoint_path)
        if checkpoint.get("stage") != "relationships":
            return 0, 0, 0

        chunk_number = int(checkpoint.get("chunk_number", 0) or 0)
        batch_number = int(checkpoint.get("batch_number", 0) or 0)
        current_offset = int(checkpoint.get("current_offset", 0) or 0)
        return chunk_number, batch_number, current_offset

    def _save_progress(
        self,
        *,
        relationship_type: str,
        batch_number: int,
        chunk_number: int,
        current_offset: int,
        row_total: int,
        entity_name: str,
    ) -> None:
        save_checkpoint(
            self.checkpoint_path,
            {
                "entity_name": entity_name,
                "relationship_type": relationship_type,
                "batch_number": batch_number,
                "chunk_number": chunk_number,
                "current_offset": current_offset,
                "row_total": row_total,
                "stage": "relationships",
            },
        )

    def _run_relationship_batch(self, query: str, rows: list[dict]) -> None:
        def run_batch():
            with self.conn.driver.session() as session:
                session.execute_write(lambda tx: tx.run(query, rows=rows).consume())

        retry_batch(
            run_batch,
            max_retries=3,
            on_retry=lambda attempt, exc: (
                logger.warning(f"Retry {attempt}/3 for relationship batch after error: {exc}"),
                self.conn.refresh(),
            ),
        )

    def _relationship_query(
        self,
        source_label: str,
        target_label: str,
        source_key: str,
        target_key: str,
        relationship_type: str,
    ) -> str:
        return f"""
        UNWIND $rows AS row
        MATCH (a:{source_label} {{{source_key}: row.source_id}})
        MATCH (b:{target_label} {{{target_key}: row.target_id}})
        MERGE (a)-[:{relationship_type}]->(b)
        """

    def load(self):
        if not self.csv_path.exists():
            raise FileNotFoundError(f"{self.csv_path} not found.")

        logger.info("")
        logger.info("=" * 70)
        logger.info("STARTING RELATIONSHIP IMPORT")
        logger.info("=" * 70)

        self.conn.ensure_entity_indexes(ENTITY_CONFIG)

        total_rows = count_csv_rows(self.csv_path, chunksize=self.read_chunk_size)
        start_time = time.perf_counter()
        rows_completed = 0
        batch_number = 0

        resume_chunk, resume_batch_number, resume_offset = self._resume_state()
        if resume_chunk or resume_batch_number or resume_offset:
            rows_completed = (resume_chunk * self.read_chunk_size) + resume_offset
            batch_number = resume_batch_number
            logger.info(
                f"Resuming relationships from chunk {resume_chunk} at offset {resume_offset}"
            )

        for chunk_index, chunk, start_offset in iter_csv_chunks(
            self.csv_path,
            chunksize=self.read_chunk_size,
            start_chunk=resume_chunk,
            start_offset=resume_offset,
        ):
            if chunk.empty:
                continue

            chunk_length = len(chunk)
            chunk = chunk.astype(object).where(pd.notna(chunk), None)

            for batch_start in range(0, chunk_length, self.batch_size):
                batch_frame = chunk.iloc[batch_start : batch_start + self.batch_size]
                if batch_frame.empty:
                    continue

                batch_number += 1
                batch_end = batch_start + len(batch_frame)
                absolute_offset = start_offset + batch_end

                batch_frame = batch_frame.drop_duplicates(
                    subset=["source_entity", "target_entity", "relationship_type", "source_id", "target_id"]
                )

                grouped_batches = batch_frame.groupby(
                    ["source_entity", "target_entity", "relationship_type"],
                    sort=False,
                )

                for (source_label, target_label, relationship_type), group in grouped_batches:
                    if source_label not in self.id_lookup:
                        logger.warning(f"No mapping found for {source_label}")
                        continue

                    if target_label not in self.id_lookup:
                        logger.warning(f"No mapping found for {target_label}")
                        continue

                    source_key = self.id_lookup[source_label]
                    target_key = self.id_lookup[target_label]
                    query = self._relationship_query(
                        source_label,
                        target_label,
                        source_key,
                        target_key,
                        relationship_type,
                    )

                    for row_batch in batch_rows(group[["source_id", "target_id"]], self.batch_size):
                        rows = row_batch.to_dict("records")
                        if not rows:
                            continue

                        group_start_time = time.perf_counter()

                        succeeded, attempts, error = retry_batch(
                            lambda: self._run_relationship_batch(query, rows),
                            max_retries=3,
                            on_retry=lambda attempt, exc: (
                                logger.warning(
                                    f"{relationship_type} batch {batch_number} retry {attempt}/3 after {exc}"
                                ),
                                self.conn.refresh(),
                            ),
                        )

                        if not succeeded:
                            log_failed_batch(
                                self.failed_batches_path,
                                {
                                    "stage": "relationships",
                                    "entity_name": "relationships",
                                    "source_entity": source_label,
                                    "target_entity": target_label,
                                    "relationship_type": relationship_type,
                                    "batch_number": batch_number,
                                    "chunk_number": chunk_index,
                                    "offset": batch_start,
                                    "rows": len(rows),
                                    "error": repr(error),
                                },
                            )
                            logger.error(
                                f"Skipping failed {relationship_type} batch {batch_number} after {attempts} attempts"
                            )
                        else:
                            logger.info(
                                f"{relationship_type:<25} batch={batch_number:<6} rows={len(rows):>6,} attempt={attempts}"
                            )

                        type_stats = self.summary.setdefault(
                            relationship_type,
                            {"rows": 0, "elapsed": 0.0, "rows_per_sec": 0.0},
                        )
                        type_stats["rows"] += len(rows)
                        type_stats["elapsed"] += time.perf_counter() - group_start_time

                rows_completed += len(batch_frame)
                next_chunk = chunk_index
                next_offset = absolute_offset
                if batch_end >= chunk_length:
                    next_chunk = chunk_index + 1
                    next_offset = 0

                relationship_type_name = "|".join(
                    sorted({str(value) for value in batch_frame["relationship_type"].dropna().tolist()})
                ) or "unknown"

                self._save_progress(
                    relationship_type=relationship_type_name,
                    batch_number=batch_number,
                    chunk_number=next_chunk,
                    current_offset=next_offset,
                    row_total=total_rows,
                    entity_name="relationships",
                )

                elapsed = time.perf_counter() - start_time
                rate = calculate_rate(rows_completed, elapsed)
                eta = calculate_eta(max(total_rows - rows_completed, 0), rate)
                memory = get_memory_usage_mb()
                memory_text = f"{memory:.1f} MB" if memory is not None else "n/a"

                logger.info(
                    f"relationships progress batch={batch_number} rows={rows_completed:,}/{total_rows:,} "
                    f"rate={rate:,.1f} rows/sec eta={eta} memory={memory_text} elapsed={format_duration(elapsed)}"
                )

        elapsed = time.perf_counter() - start_time
        rate = calculate_rate(rows_completed, elapsed)

        logger.info("-" * 70)
        logger.info(f"Imported {rows_completed:,} relationships")
        logger.info(f"Completed in {elapsed:.2f} sec at {rate:,.1f} rows/sec")
        logger.info("=" * 70)

        for relationship_type, stats in self.summary.items():
            stats["rows_per_sec"] = calculate_rate(int(stats["rows"]), float(stats["elapsed"]))

    def close(self):
        self.conn.close()