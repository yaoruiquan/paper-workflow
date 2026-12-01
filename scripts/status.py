#!/usr/bin/env python3
"""打印论文工作流状态。"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from common import STAGES, read_key_value_file, resolve_project_dir, stage_dir_for


def read_env(root: Path) -> dict[str, str]:
    return read_key_value_file(root / ".paper-workflow.env")


def parse_status(path: Path, missing_label: str) -> str:
    if not path.exists():
        return missing_label
    text = path.read_text(encoding="utf-8", errors="ignore")
    match = re.search(r"\*\*(?:Status|状态)\*\*\s*:\s*([A-Z_]+)", text)
    return match.group(1) if match else "未知"


def rollback_count(root: Path) -> int:
    rollback_dir = root / "stage" / "rollback"
    if not rollback_dir.exists():
        return 0
    return sum(1 for item in rollback_dir.glob("rollback-*.md") if item.is_file())


def main() -> int:
    parser = argparse.ArgumentParser(description="打印论文工作流状态")
    parser.add_argument("project_dir", help="论文项目目录。相对路径会解析到 PAPER_WORKFLOW_ROOT 下。")
    args = parser.parse_args()
    root = resolve_project_dir(args.project_dir)
    env = read_env(root)
    print(f"项目: {root}")
    print(f"标题: {env.get('PAPER_TITLE', '') or '待填写'}")
    print(f"目标会议/期刊: {env.get('TARGET_VENUE', '') or '待填写'}")
    if env.get("VENUE_INDEXING"):
        print(f"检索类别: {env.get('VENUE_INDEXING')}")
    if env.get("VENUE_DEADLINE"):
        print(f"截稿时间: {env.get('VENUE_DEADLINE')}")
    print(f"论文类型: {env.get('PAPER_PROFILE', 'generic') or 'generic'}")
    print(f"当前阶段: {env.get('CURRENT_STAGE', 'unknown')} {env.get('CURRENT_STAGE_NAME', '')}")
    print(f"回退次数: {rollback_count(root)}")
    print("")
    print("| 阶段 | 目录 | 自检 | 关卡 |")
    print("|---:|---|---|---|")
    for number, slug, _label in STAGES:
        stage_dir = stage_dir_for(root, number)
        exists = "存在" if stage_dir.exists() else "缺失"
        check = parse_status(stage_dir / "gate-check.md", "未自检")
        gate = parse_status(stage_dir / "GATE.md", "无关卡")
        print(f"| {number} | stage/{number}-{slug} ({exists}) | {check} | {gate} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
