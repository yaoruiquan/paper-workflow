#!/usr/bin/env python3
"""为论文工作流项目创建回退记录。"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from common import (
    STAGE_LABELS,
    resolve_project_dir,
    update_paper_md_stage,
    write_env_updates,
)


def update_env(root: Path, target_stage: int) -> None:
    write_env_updates(
        root / ".paper-workflow.env",
        {
            "CURRENT_STAGE": str(target_stage),
            "CURRENT_STAGE_NAME": STAGE_LABELS[target_stage],
        },
    )
    update_paper_md_stage(root, target_stage)


def count_route_rollbacks(rollback_dir: Path, from_stage: int, to_stage: int) -> tuple[int, int]:
    all_files = [item for item in rollback_dir.glob("rollback-*.md") if item.is_file()]
    route_prefix = f"rollback-{from_stage}-to-{to_stage}-"
    same_route = [item for item in all_files if item.name.startswith(route_prefix)]
    return len(all_files), len(same_route)


def main() -> int:
    parser = argparse.ArgumentParser(description="写入回退记录")
    parser.add_argument("project_dir", help="论文项目目录。相对路径会解析到 PAPER_WORKFLOW_ROOT 下。")
    parser.add_argument("--from-stage", type=int, required=True, choices=range(0, 7))
    parser.add_argument("--to-stage", type=int, required=True, choices=range(0, 7))
    parser.add_argument("--reason", required=True)
    parser.add_argument("--problem", default="")
    parser.add_argument("--affected", action="append", default=[], help="受影响产物路径，可重复")
    parser.add_argument("--recovery-plan", default="")
    parser.add_argument("--estimated-cost", default="")
    args = parser.parse_args()
    if args.to_stage >= args.from_stage:
        raise SystemExit("--to-stage 必须早于 --from-stage")

    root = resolve_project_dir(args.project_dir)
    rollback_dir = root / "stage" / "rollback"
    rollback_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    base_name = f"rollback-{args.from_stage}-to-{args.to_stage}-{stamp}"
    out = rollback_dir / f"{base_name}.md"
    suffix = 2
    while out.exists():
        out = rollback_dir / f"{base_name}-{suffix}.md"
        suffix += 1

    affected_lines = "\n".join(f"- {item}" for item in args.affected) if args.affected else "- 待填写"
    total_before, same_route_before = count_route_rollbacks(rollback_dir, args.from_stage, args.to_stage)
    same_route_after = same_route_before + 1
    total_after = total_before + 1

    escalation_note = ""
    if same_route_after >= 3:
        escalation_note = (
            f"\n## 人工决策提示\n\n"
            f"该路径（阶段 {args.from_stage} -> 阶段 {args.to_stage}）已累计回退 {same_route_after} 次，"
            f"请暂停自动迭代并由人工重新评估选题、实验设计或投稿目标。\n"
        )

    text = f"""# 回退：阶段 {args.from_stage} -> 阶段 {args.to_stage}

**时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**原因**: {args.reason}
**问题**: {args.problem or '待填写'}
**同路径累计次数**: {same_route_after}（项目总回退: {total_after}）

## 受影响产物

{affected_lines}

## 恢复计划

{args.recovery_plan or '待填写'}

## 预计成本

{args.estimated_cost or '待填写'}
{escalation_note}"""
    out.write_text(text, encoding="utf-8")
    update_env(root, args.to_stage)
    print(f"已写入: {out}")
    print(f"当前阶段: {args.to_stage} {STAGE_LABELS[args.to_stage]}")
    if same_route_after >= 3:
        print(
            f"警告: 阶段 {args.from_stage} -> 阶段 {args.to_stage} 已累计回退 {same_route_after} 次，请停止并请求人工决策。"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
