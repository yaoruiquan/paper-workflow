#!/usr/bin/env python3
"""将数值结果文件汇总为 Markdown 表格。"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any

from common import write_output_text


def rows_from_file(path: Path) -> list[dict[str, Any]]:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with path.open(newline="", encoding="utf-8") as fh:
            return list(csv.DictReader(fh))
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else [data]
    if suffix == ".jsonl":
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return []


def numeric(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        num = float(str(value).strip())
    except ValueError:
        return None
    return None if math.isnan(num) or math.isinf(num) else num


def stdev(nums: list[float], avg: float) -> float:
    if len(nums) < 2:
        return 0.0
    return math.sqrt(sum((x - avg) ** 2 for x in nums) / (len(nums) - 1))


def summarize(path: Path) -> list[tuple[str, str, int, float, float]]:
    values: dict[str, list[float]] = defaultdict(list)
    for row in rows_from_file(path):
        if not isinstance(row, dict):
            continue
        for key, value in row.items():
            num = numeric(value)
            if num is not None:
                values[key].append(num)
    rows: list[tuple[str, str, int, float, float]] = []
    for key, nums in values.items():
        if not nums:
            continue
        avg = sum(nums) / len(nums)
        rows.append((str(path), key, len(nums), avg, stdev(nums, avg)))
    return rows


def iter_files(root: Path) -> list[Path]:
    if root.is_file():
        return [root]
    return sorted(path for path in root.rglob("*") if path.is_file() and path.suffix.lower() in {".csv", ".json", ".jsonl"})


def main() -> int:
    parser = argparse.ArgumentParser(description="汇总结果文件")
    parser.add_argument("path")
    parser.add_argument("--output")
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    lines = ["# 结果汇总", "", "| 文件 | 指标 | 样本数 | 均值 | 标准差 |", "|---|---|---:|---:|---:|"]
    for file_path in iter_files(root):
        for source, metric, count, avg, std in summarize(file_path):
            lines.append(f"| {source} | {metric} | {count} | {avg:.6g} | {std:.6g} |")
    text = "\n".join(lines) + "\n"
    if args.output:
        write_output_text(args.output, text)
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
