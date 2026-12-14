from dataclasses import astuple, dataclass
from datetime import datetime, timedelta
from math import log10
from pathlib import Path
from typing import Literal

from vidqueue.config import CONFIG

LOG_ANALYZE_PATH = Path(CONFIG["paths"]["log_analyze_path"])

SCAN_MODE = Literal["fast", "deep"]
RECORD_STATUS = Literal["OK", "SKIPPED", "FAILED"]

METRIC_BY_MODE = {
    "fast": "SSIM",
    "deep": "VMAF",
}

TABLE_COLUMNS = (
    "File",
    "Status",
    "Quality",
    "Orig Duration",
    "Conv Duration",
    "Orig Size",
    "Conv Size",
    "Saved",
    "Reduction",
)


@dataclass(frozen=True)
class AnalysisRecord:
    paths: tuple[Path, Path]
    durations: tuple[float, float]
    mode: SCAN_MODE
    status: RECORD_STATUS
    score: float | None = None
    reduction: float | None = None
    sizes: tuple[int, int] | None = None
    note: str = ""


@dataclass(frozen=True)
class FormattedRow:
    file: str
    status: str
    quality: str
    orig_duration: str
    conv_duration: str
    size_orig: str
    size_conv: str
    saved: str
    reduction: str


def _format_bytes(size: int) -> str:

    sign = ''

    if size < 0:
        sign = '-'
        size = abs(size)

    if size == 0:
        return "0 B"

    units = ["B", "kB", "MB", "GB", "TB"]
    index = min(int(log10(size) // 3), len(units) - 1)

    value = round(size / 1000 ** index, 2)
    formatted = f"{value}".removesuffix(".0")

    return f"{sign}{formatted} {units[index]}"


def _format_duration(seconds: float):
    time_str = str(timedelta(seconds=round(seconds, 3)))
    head, dot, tail = time_str.partition(".")

    return f"{head}.{tail[:3]}" if dot else head


def _build_report_path(
        stem: str | None, timestamp: datetime,
        extension: str, log_dir_path: Path
) -> Path:

    formatted_time = timestamp.strftime('%Y-%m-%d_%H-%M-%S')
    file_name = (
        f"{formatted_time}_{stem}.{extension}"
        if stem
        else f"{formatted_time}.{extension}"
    )
    return log_dir_path / file_name


def _format_row_cells(record: AnalysisRecord) -> FormattedRow:
    conv_path = record.paths[1]
    dur_org = _format_duration(record.durations[0])
    dur_conv = _format_duration(record.durations[1])
    size_before, size_after = record.sizes or (0, 0)

    saved_bytes = _format_bytes(size_before - size_after)
    reduction = (
        f"{record.reduction}%" if record.reduction is not None else "N/A"
    )

    quality_str = f"{record.score}%" if record.score is not None else "N/A"

    return FormattedRow(
        conv_path.name,
        record.status,
        quality_str,
        dur_org,
        dur_conv,
        _format_bytes(size_before),
        _format_bytes(size_after),
        saved_bytes,
        reduction
    )


def _build_header_md(
        timestamp: datetime,
        stem: str | None = None,
        mode: SCAN_MODE | None = None,
) -> str:
    title = f"# Analysis Report — {stem}" if stem else "# Analysis Report"
    meta = f"**Date:** {timestamp:%Y-%m-%d %H:%M:%S}"
    if mode:
        metric = METRIC_BY_MODE.get(mode, mode)
        meta += f" | **Mode:** {mode} ({metric})"
    return f"{title}\n\n{meta}"


def _build_table_header_md() -> str:
    header = "| " + " | ".join(TABLE_COLUMNS) + " |"
    separator = "| " + " | ".join([":---:"] * len(TABLE_COLUMNS)) + " |"
    return f"{header}\n{separator}"


def _build_row_md(row: FormattedRow) -> str:

    md_row = " | ".join(data.replace("|", r"\|") for data in astuple(row))
    return "| " + md_row + " |"


def _build_table(records: list[AnalysisRecord]) -> str:
    header = _build_table_header_md()
    body = ""
    for record in records:
        items = _format_row_cells(record)
        body += "\n" + _build_row_md(items)

    return header + body


def _build_notes(records: list[AnalysisRecord]) -> str:
    return '\n'.join(
        f"- {record.paths[1].name}: {record.note}"
        for record in records
        if record.note
    )


def report(
        records: AnalysisRecord | list[AnalysisRecord],
        timestamp: datetime,
        stem: str | None = None,
        extension: str = 'md',
        dir_path: Path = LOG_ANALYZE_PATH,
) -> Path:

    if isinstance(records, AnalysisRecord):
        records = [records]

    dir_path.mkdir(parents=True, exist_ok=True)
    path = _build_report_path(stem, timestamp, extension, dir_path)

    mode = records[0].mode if records else None
    header = _build_header_md(timestamp, stem, mode)
    table = _build_table(records)
    content = f"{header}\n\n{table}"

    notes = _build_notes(records)
    if notes:
        content += f"\n\n## Notes\n\n{notes}"

    with open(path, 'w', encoding="UTF-8") as f:
        f.write(content + "\n")

    return path
