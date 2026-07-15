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


class GenericNodeLoader:
    def __init__(self):
        self.conn = Neo4jConnection()
        self.data_dir = Path(__file__).resolve().parents[2] / "data" / "processed"
        self.read_chunk_size = 5000
        self.batch_size = 500
        self.checkpoint_path = Path(__file__).resolve().parents[2] / "loader_checkpoint.json"
        self.failed_batches_path = Path(__file__).resolve().parents[2] / "failed_batches.log"
        self.summary: dict[str, dict[str, float | int | str]] = {}

    def _resume_state(self, csv_name: str) -> tuple[int, int, int]:
        checkpoint = load_checkpoint(self.checkpoint_path)
        if checkpoint.get("entity_name") != csv_name:
            return 0, 0, 0

        chunk_number = int(checkpoint.get("chunk_number", 0) or 0)
        batch_number = int(checkpoint.get("batch_number", 0) or 0)
        current_offset = int(checkpoint.get("current_offset", 0) or 0)
        return chunk_number, batch_number, current_offset

    def _save_progress(
        self,
        *,
        csv_name: str,
        batch_number: int,
        chunk_number: int,
        current_offset: int,
        row_total: int,
    ) -> None:
        save_checkpoint(
            self.checkpoint_path,
            {
                "entity_name": csv_name,
                "relationship_type": None,
                "batch_number": batch_number,
                "chunk_number": chunk_number,
                "current_offset": current_offset,
                "row_total": row_total,
                "stage": "entity",
            },
        )

    def _load_batch(self, label: str, id_field: str, rows: list[dict]) -> None:
        query = f"""
        UNWIND $rows AS row
        MERGE (n:{label} {{{id_field}: row.{id_field}}})
        SET n += row
        """

        def run_batch():
            with self.conn.driver.session() as session:
                session.execute_write(lambda tx: tx.run(query, rows=rows).consume())

        retry_batch(
            run_batch,
            max_retries=3,
            on_retry=lambda attempt, exc: (
                logger.warning(
                    f"Retry {attempt}/3 for {label} batch after error: {exc}"
                ),
                self.conn.refresh(),
            ),
        )

    def load_entity(self, csv_name: str, config: dict):
        csv_path = self.data_dir / f"{csv_name}.csv"

        if not csv_path.exists():
            logger.warning(f"{csv_name}.csv not found.")
            return

        label = config["label"]
        id_field = config["id"]

        logger.info("=" * 60)
        logger.info(f"Loading {label}")
        logger.info("=" * 60)

        total_rows = count_csv_rows(csv_path, chunksize=self.read_chunk_size)
        start_time = time.perf_counter()
        rows_completed = 0
        batch_number = 0

        resume_chunk, resume_batch_number, resume_offset = self._resume_state(csv_name)
        if resume_chunk or resume_batch_number or resume_offset:
            rows_completed = (resume_chunk * self.read_chunk_size) + resume_offset
            batch_number = resume_batch_number
            logger.info(
                f"Resuming {label} from chunk {resume_chunk} at offset {resume_offset}"
            )

        query_rows_label = f"{label}:{csv_name}"

        for chunk_index, chunk, start_offset in iter_csv_chunks(
            csv_path,
            chunksize=self.read_chunk_size,
            start_chunk=resume_chunk,
            start_offset=resume_offset,
        ):
            if chunk.empty:
                continue

            chunk_length = len(chunk)
            logger.debug(
                f"{query_rows_label} chunk={chunk_index} rows={chunk_length} offset={start_offset}"
            )

            for batch_start in range(0, chunk_length, self.batch_size):
                batch_frame = chunk.iloc[batch_start : batch_start + self.batch_size]
                if batch_frame.empty:
                    continue

                batch_number += 1
                batch_end = batch_start + len(batch_frame)

                normalized = batch_frame.astype(object).where(pd.notna(batch_frame), None)
                rows = normalized.to_dict("records")

                if not rows:
                    continue

                rows_before_batch = rows_completed
                batch_rows_count = len(rows)

                succeeded, attempts, error = retry_batch(
                    lambda: self._load_batch(label, id_field, rows),
                    max_retries=3,
                    on_retry=lambda attempt, exc: (
                        logger.warning(
                            f"{label} batch {batch_number} retry {attempt}/3 after {exc}"
                        ),
                        self.conn.refresh(),
                    ),
                )

                if not succeeded:
                    log_failed_batch(
                        self.failed_batches_path,
                        {
                            "stage": "entity",
                            "entity_name": csv_name,
                            "label": label,
                            "batch_number": batch_number,
                            "chunk_number": chunk_index,
                            "offset": batch_start,
                            "rows": batch_rows_count,
                            "error": repr(error),
                        },
                    )
                    logger.error(
                        f"Skipping failed {label} batch {batch_number} after {attempts} attempts"
                    )
                    rows_completed = rows_before_batch + batch_rows_count
                    current_offset = start_offset + batch_end
                else:
                    rows_completed = rows_before_batch + batch_rows_count
                    current_offset = start_offset + batch_end
                    logger.info(
                        f"{label} batch {batch_number} committed ({batch_rows_count:,} rows, attempt {attempts})"
                    )

                next_chunk = chunk_index
                next_offset = current_offset
                if current_offset >= chunk_length:
                    next_chunk = chunk_index + 1
                    next_offset = 0

                self._save_progress(
                    csv_name=csv_name,
                    batch_number=batch_number,
                    chunk_number=next_chunk,
                    current_offset=next_offset,
                    row_total=total_rows,
                )

                elapsed = time.perf_counter() - start_time
                rate = calculate_rate(rows_completed, elapsed)
                eta = calculate_eta(max(total_rows - rows_completed, 0), rate)
                memory = get_memory_usage_mb()
                memory_text = f"{memory:.1f} MB" if memory is not None else "n/a"

                logger.info(
                    f"{label} progress batch={batch_number} rows={rows_completed:,}/{total_rows:,} "
                    f"rate={rate:,.1f} rows/sec eta={eta} memory={memory_text} elapsed={format_duration(elapsed)}"
                )

        elapsed = time.perf_counter() - start_time
        rate = calculate_rate(rows_completed, elapsed)
        self.summary[label] = {
            "rows": rows_completed,
            "elapsed": elapsed,
            "rows_per_sec": rate,
        }

        logger.info(
            f"{label}: imported {rows_completed:,} nodes in {elapsed:.2f} sec at {rate:,.1f} rows/sec"
        )

    def load_all(self):
        logger.info("")
        logger.info("=" * 70)
        logger.info("STARTING NODE IMPORT")
        logger.info("=" * 70)

        self.conn.ensure_entity_indexes(ENTITY_CONFIG)

        for csv_name, config in ENTITY_CONFIG.items():
            self.load_entity(csv_name, config)

        logger.info("")
        logger.info("=" * 70)
        logger.info("NODE IMPORT SUMMARY")
        logger.info("=" * 70)

        total = 0
        for entity, stats in self.summary.items():
            total += int(stats["rows"])
            logger.info(
                f"{entity:<22}{int(stats['rows']):,} rows | {stats['rows_per_sec']:,.1f} rows/sec | {stats['elapsed']:.2f} sec"
            )

        logger.info("-" * 70)
        logger.info(f"{'TOTAL':<22}{total:,}")
        logger.info("=" * 70)

    def close(self):
        self.conn.close()