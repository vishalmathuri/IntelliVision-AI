# app/pipelines/extraction/csv_extractor.py

from pathlib import Path

import pandas as pd


def extract_csv(path: Path) -> tuple[str, int]:
    """Convert CSV headers and rows into readable text."""
    dataframe = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
        on_bad_lines="error",
    )

    if dataframe.empty and len(dataframe.columns) == 0:
        return "", 0

    lines = ["Columns: " + ", ".join(str(c) for c in dataframe.columns)]

    for index, row in dataframe.iterrows():
        values = [f"{column}: {value}" for column, value in row.items()]
        lines.append(f"Row {index + 1}: " + "; ".join(values))

    return "\n".join(lines), len(dataframe)
