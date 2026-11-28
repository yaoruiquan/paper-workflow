#!/usr/bin/env python3
"""写入阶段 GATE.md 判定并同步推进项目阶段。"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from common import (
    STAGE_LABELS,
    STAGE_SLUGS,
    resolve_project_dir,
    stage_dir_for,
    update_paper_md_stage,
    write_env_updates,
)
from gate_check import check_stage, report_text


def render_gate_md(
    stage: int,
    decision: str,
    reviewer: str,
    reason: str,
    rows: list[tuple[str, bool, str]],
    conditions: list[str],
    blockers: list[str],
    next_action: str,
) -> str:
    today = datetime.now().strftime("%Y-%m-%d")
    passed = [item for item, ok, _ in rows if ok]
    failed = [f"{item}（{detail}）" for item, ok, detail in rows if not ok]
    all_blockers = failed + blockers if decision == "BLOCK" else blockers

    lines = [
        f"# 关卡：阶段 {stage} - {STAGE_LABELS[stage]}",
        "",
        f"**状态**: {decision}",
        f"**检查时间**: {today}",
        f"**检查人**: {reviewer}",
        "",
        "## 已通过项",
    ]
    if passed:
        lines.extend(f"- [x] {item}" for item in passed)
    else:
        lines.append("- 无")

    lines.extend(["", "## 条件通过项"])
    if conditions:
        lines.extend(f"- [ ] {item}" for item in conditions)
    elif decision == "CONDITIONAL_PASS" and failed:
        lines.extend(f"- [ ] {item}" for item in failed)
    else:
        lines.append("- 无")

    lines.extend(["", "## 阻塞项"])
    if all_blockers:
        lines.extend(f"- [ ] {item}" for item in all_blockers)
    else:
        lines.append("- 无")

    lines.extend(
        [
            "",
            "## 判定理由",
            "",
            reason,
            "",
            "## 下一步动作",
            "",
            next_action,
            "",
        ]
    )
    return "\n".join(lines)


def default_next_action(stage: int, decision: str) -> str:
    if decision == "BLOCK":
        return f"留在阶段 {stage}（{STAGE_LABELS[stage]}），先解决阻塞项并重跑自检。"
    if stage < 6:
        next_stage = stage + 1
        return f"进入阶段 {next_stage}（{STAGE_LABELS[next_stage]}）。"
    return "论文已通过全部 6 个阶段关卡，准备最终投稿打包与人工终检。"


def main() -> int:
    parser = argparse.ArgumentParser(description="写入 GATE.md 并推进论文阶段")
    parser.add_argument("project_dir", help="论文项目目录。相对路径会解析到 PAPER_WORKFLOW_ROOT 下。")
    parser.add_argument("--stage", type=int, required=True, choices=sorted(STAGE_SLUGS))
    parser.add_argument("--decision", choices=["PASS", "CONDITIONAL_PASS", "BLOCK"], default="PASS")
    parser.add_argument("--reason", required=True, help="关卡判定理由")
    parser.add_argument("--reviewer", default="Agent")
    parser.add_argument("--condition", action="append", default=[], help="条件通过项及缓解方案，可重复")
    parser.add_argument("--blocker", action="append", default=[], help="额外阻塞项，可重复")
    parser.add_argument("--next-action", default="")
    parser.add_argument("--allow-placeholders", action="store_true")
    parser.add_argument("--force", action="store_true", help="即使 gate_check 未通过也允许写入 PASS")
    args = parser.parse_args()

    root = resolve_project_dir(args.project_dir)
    stage_dir = stage_dir_for(root, args.stage)
    stage_dir.mkdir(parents=True, exist_ok=True)

    check_status, rows = check_stage(root, args.stage, allow_placeholders=args.allow_placeholders)
    (stage_dir / "gate-check.md").write_text(
        report_text(args.stage, check_status, rows),
        encoding="utf-8",
    )

    if args.decision == "PASS" and check_status != "PASS" and not args.force:
        print(f"拒绝写入 PASS：阶段 {args.stage} 自检未通过。请先补齐以下项，或改用 CONDITIONAL_PASS / BLOCK：")
        for item, ok, reason in rows:
            if not ok:
                print(f"- {item}: {reason}")
        return 2

    if args.decision == "CONDITIONAL_PASS" and not args.condition and check_status != "PASS":
        print("拒绝写入 CONDITIONAL_PASS：存在未通过项时，必须通过 --condition 写明缓解方案。")
        return 2

    next_action = args.next_action or default_next_action(args.stage, args.decision)
    gate_path = stage_dir / "GATE.md"
    gate_path.write_text(
        render_gate_md(
            stage=args.stage,
            decision=args.decision,
            reviewer=args.reviewer,
            reason=args.reason,
            rows=rows,
            conditions=args.condition,
            blockers=args.blocker,
            next_action=next_action,
        ),
        encoding="utf-8",
    )
    print(f"已写入: {gate_path}")

    env_path = root / ".paper-workflow.env"
    if args.decision in {"PASS", "CONDITIONAL_PASS"} and args.stage < 6:
        next_stage = args.stage + 1
        write_env_updates(
            env_path,
            {
                "CURRENT_STAGE": str(next_stage),
                "CURRENT_STAGE_NAME": STAGE_LABELS[next_stage],
            },
        )
        update_paper_md_stage(root, next_stage)
        print(f"当前阶段已推进至: {next_stage} {STAGE_LABELS[next_stage]}")
    else:
        write_env_updates(
            env_path,
            {
                "CURRENT_STAGE": str(args.stage),
                "CURRENT_STAGE_NAME": STAGE_LABELS[args.stage],
            },
        )
        update_paper_md_stage(root, args.stage)
        print(f"当前阶段保持: {args.stage} {STAGE_LABELS[args.stage]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
