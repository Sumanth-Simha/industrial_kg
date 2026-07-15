from __future__ import annotations

from pathlib import Path
from typing import Iterable
import json
import re
import zipfile
import xml.etree.ElementTree as ET

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DATA = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA = PROJECT_ROOT / "data" / "processed"
GRAPH_DATA = PROJECT_ROOT / "data" / "graph"


def ensure_processed_folder():
    PROCESSED_DATA.mkdir(parents=True, exist_ok=True)


def ensure_graph_folder():
    GRAPH_DATA.mkdir(parents=True, exist_ok=True)


def save_dataframe(df: pd.DataFrame, filename: str):
    ensure_processed_folder()

    output_path = PROCESSED_DATA / filename

    df.to_csv(output_path, index=False)

    print(f"Saved {len(df)} records -> {output_path}")


def save_graph_dataframe(df: pd.DataFrame, relative_path: str):
    ensure_graph_folder()

    output_path = GRAPH_DATA / relative_path
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(output_path, index=False)

    print(f"Saved {len(df)} records -> {output_path}")


def load_csv(path: Path, **kwargs) -> pd.DataFrame:
    return pd.read_csv(path, **kwargs)


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def extract_docx_text(path: Path) -> str:
    if path.suffix.lower() != ".docx" or not path.exists():
        return ""

    try:
        with zipfile.ZipFile(path) as archive:
            with archive.open("word/document.xml") as document_xml:
                tree = ET.parse(document_xml)
    except (KeyError, FileNotFoundError, zipfile.BadZipFile, ET.ParseError):
        return ""

    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    texts = [node.text for node in tree.findall(".//w:t", namespace) if node.text]
    return "\n".join(texts)


def iter_source_files(root: Path, patterns: Iterable[str] = ("*.csv", "*.txt", "*.json", "*.docx", "*.pdf")):
    for pattern in patterns:
        yield from root.rglob(pattern)


def slugify(value: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9]+", "_", value.strip().lower())
    return normalized.strip("_")


def merge_frames(frames: list[pd.DataFrame]) -> pd.DataFrame:
    non_empty = [frame for frame in frames if not frame.empty]

    if not non_empty:
        return pd.DataFrame()

    merged = pd.concat(non_empty, ignore_index=True, sort=False)
    return merged.drop_duplicates().reset_index(drop=True)