#!/usr/bin/env python3
"""根据 CSV 文件检查多随机种子指标稳定性。"""

from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

from common import write_output_text


def mean(values: list[float]) -> float:
    return sum(values) / len(values)


def stdev(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    avg = mean(values)
    return math.sqrt(sum((value - avg) ** 2 for value in values) / (len(values) - 1))


def main() -> int:
    parser = argparse.ArgumentParser(description="检查随机种子稳定性")
    parser.add_argument("csv_path")
    parser.add_argument("--group-col", default="experiment")
    parser.add_argument("--metric-col", default="metric")
    parser.add_argument("--seed-col", default="seed")
    parser.add_argument("--value-col", default="value")
    parser.add_argument("--cv-threshold", type=float, default=0.05)
    parser.add_argument("--min-seeds", type=int, default=2, help="每组最少唯一随机种子数")
    parser.add_argument("--output", help="将 Markdown 报告写入指定路径")
    args = parser.parse_args()

    groups: dict[tuple[str, str], list[float]] = defaultdict(list)
    seeds_by_group: dict[tuple[str, str], list[str]] = defaultdict(list)
    has_seed_col = False

    with Path(args.csv_path).expanduser().open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        has_seed_col = bool(reader.fieldnames and args.seed_col in reader.fieldnames)
        for row in reader:
            try:
                value = float(row[args.value_col])
            except (KeyError, ValueError, TypeError):
                continue
            if math.isnan(value) or math.isinf(value):
                continue
            key = (row.get(args.group_col, ""), row.get(args.metric_col, ""))
            groups[key].append(value)
            if has_seed_col:
                seed_val = (row.get(args.seed_col) or "").strip()
                if seed_val:
                    seeds_by_group[key].append(seed_val)

    lines = [
        "# 随机种子稳定性",
        "",
        "| 实验 | 指标 | 样本数 | 唯一Seed数 | 均值 | 标准差 | 变异系数 | 状态 |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    has_issue = not bool(groups)
    for (experiment, metric), values in sorted(groups.items()):
        avg = mean(values)
        std = stdev(values)
        cv = 0.0 if avg == 0 else abs(std / avg)
        seed_list = seeds_by_group.get((experiment, metric), [])
        unique_seeds = len(set(seed_list)) if has_seed_col else len(values)

        flags: list[str] = []
        if has_seed_col and len(seed_list) != len(values):
            flags.append("缺失Seed")
        if has_seed_col and len(set(seed_list)) < len(seed_list):
            flags.append("重复Seed")
        if unique_seeds < args.min_seeds:
            flags.append(f"Seed不足(<{args.min_seeds})")
        if len(values) >= 2 and cv > args.cv_threshold:
            flags.append("不稳定")

        status = "、".join(flags) if flags else "正常"
        has_issue = has_issue or bool(flags)
        lines.append(
            f"| {experiment} | {metric} | {len(values)} | {unique_seeds} | {avg:.6g} | {std:.6g} | {cv:.4f} | {status} |"
        )

    text = "\n".join(lines) + "\n"
    if args.output:
        write_output_text(args.output, text)
    print(text)
    return 2 if has_issue else 0


if __name__ == "__main__":
    raise SystemExit(main())
