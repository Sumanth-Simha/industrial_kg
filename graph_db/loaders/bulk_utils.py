from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Any, Iterable, Iterator

import pandas as pd

try:
    import psutil
except Exception:  # pragma: no cover - optional dependency
    psutil = None


def count_csv_rows(csv_path: Path, chunksize: int = 5000) -> int:
    total_rows = 0

    for chunk in pd.read_csv(csv_path, chunksize=chunksize):
        total_rows += len(chunk)

    return total_rows


def get_memory_usage_mb() -> float | None:
    if psutil is None:
        return None

    try:
        return psutil.Process().memory_info().rss / (1024 * 1024)
    except Exception:
        return None


def format_duration(seconds: float | None) -> str:
    if seconds is None or math.isinf(seconds) or math.isnan(seconds):
        return "unknown"

    total_seconds = max(int(seconds), 0)
    hours, remainder = divmod(total_seconds, 3600)
    minutes, remaining_seconds = divmod(remainder, 60)

    if hours:
        return f"{hours:02d}:{minutes:02d}:{remaining_seconds:02d}"

    return f"{minutes:02d}:{remaining_seconds:02d}"


def calculate_rate(rows_processed: int, elapsed_seconds: float) -> float:
    if elapsed_seconds <= 0:
        return 0.0

    return rows_processed / elapsed_seconds


def calculate_eta(rows_remaining: int, rows_per_second: float) -> str:
    if rows_remaining <= 0 or rows_per_second <= 0:
        return "00:00"

    return format_duration(rows_remaining / rows_per_second)


def load_checkpoint(checkpoint_path: Path) -> dict[str, Any]:
    if not checkpoint_path.exists():
        return {}

    try:
        return json.loads(checkpoint_path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save_checkpoint(checkpoint_path: Path, payload: dict[str, Any]) -> None:
    checkpoint_path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")


def log_failed_batch(log_path: Path, payload: dict[str, Any]) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, default=str) + "\n")


def batch_rows(frame: pd.DataFrame, batch_size: int) -> Iterator[pd.DataFrame]:
    for start in range(0, len(frame), batch_size):
        yield frame.iloc[start : start + batch_size]


def row_offset_for_chunk(chunk_index: int, chunk_size: int, chunk_offset: int) -> int:
    return (chunk_index * chunk_size) + chunk_offset


def iter_csv_chunks(
    csv_path: Path,
    *,
    chunksize: int,
    start_chunk: int = 0,
    start_offset: int = 0,
) -> Iterator[tuple[int, pd.DataFrame, int]]:
    for chunk_index, chunk in enumerate(pd.read_csv(csv_path, chunksize=chunksize)):
        if chunk_index < start_chunk:
            continue

        if chunk_index == start_chunk and start_offset:
            yield chunk_index, chunk.iloc[start_offset:].copy(), start_offset
            continue

        yield chunk_index, chunk, 0


def retry_batch(
    run_batch,
    *,
    max_retries: int,
    on_retry=None,
) -> tuple[bool, int, Exception | None]:
    last_error: Exception | None = None

    for attempt in range(1, max_retries + 1):
        try:
            run_batch()
            return True, attempt, None
        except Exception as exc:  # pragma: no cover - runtime failure path
            last_error = exc
            if attempt == max_retries:
                return False, attempt, last_error

            if on_retry is not None:
                on_retry(attempt, exc)

            time.sleep(min(2 ** (attempt - 1), 8))

    return False, max_retries, last_error