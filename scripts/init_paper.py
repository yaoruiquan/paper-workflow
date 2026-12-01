#!/usr/bin/env python3
"""初始化阶段关卡式论文项目。"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from common import (
    PROFILES,
    SKILL_ROOT,
    STAGE_LABELS,
    STAGES,
    resolve_project_dir,
    stage_dir_for,
    workflow_root,
)


def render_template(relative_path: str, values: dict[str, str]) -> str:
    path = SKILL_ROOT / relative_path
    text = path.read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace(f"{{{{{key}}}}}", value)
    return text


def write_once(path: Path, text: str, force: bool = False) -> None:
    if path.exists() and not force:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def effective_start_stage(args: argparse.Namespace) -> int:
    if args.start_stage is not None:
        return args.start_stage
    return 1 if (args.target_venue or "").strip() else 0


def env_text(args: argparse.Namespace, root: Path, start_stage: int) -> str:
    lines = [
        f"PAPER_PROJECT_DIR={root}",
        f"PAPER_TITLE={args.title or ''}",
        f"TARGET_VENUE={args.target_venue or ''}",
        "VENUE_TYPE=",
        "VENUE_INDEXING=",
        "VENUE_PUBLISHER=",
        "VENUE_DEADLINE=",
        "VENUE_URL=",
        f"PAGE_LIMIT={args.pages or ''}",
        f"FIELD={args.field or ''}",
        f"PAPER_PROFILE={args.profile}",
    ]
    configured_root = workflow_root()
    if configured_root is not None:
        lines.append(f"PAPER_WORKFLOW_ROOT={configured_root}")
    lines.extend(
        [
            f"CURRENT_STAGE={start_stage}",
            f"CURRENT_STAGE_NAME={STAGE_LABELS[start_stage]}",
            "AUTHOR_MODE=single",
            "EXPERIMENT_TRACKING=local",
            "",
        ]
    )
    return "\n".join(lines)


def paper_md(args: argparse.Namespace, start_stage: int) -> str:
    text = render_template(
        "assets/paper-starter/PAPER.md",
        {
            "TITLE": args.title or "未命名论文",
            "TARGET_VENUE": args.target_venue or "待填写",
            "PAGE_LIMIT": str(args.pages or "待填写"),
            "FIELD": args.field or "待填写",
            "PAPER_PROFILE": args.profile,
            "INITIALIZED_AT": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        },
    )
    if start_stage != 1:
        text = text.replace(
            "阶段 1 - 选题",
            f"阶段 {start_stage} - {STAGE_LABELS[start_stage]}",
        )
    return text


def gate_check_stub(stage_num: int, name: str) -> str:
    text = render_template(
        "assets/gate-template.md",
        {
            "STAGE_NUM": str(stage_num),
            "STAGE_NAME": name,
            "DATE": datetime.now().strftime("%Y-%m-%d"),
        },
    )
    return (
        text
        + f"\n运行 `python3 {SKILL_ROOT}/scripts/gate_check.py <project_dir> --stage {stage_num}`，"
        + "可自动检查必需产物是否就绪。\n"
    )


def skipped_gate_md(stage_num: int, name: str, start_stage: int, reason: str) -> str:
    today = datetime.now().strftime("%Y-%m-%d")
    return (
        f"# 关卡：阶段 {stage_num} - {name}\n\n"
        f"**状态**: SKIPPED\n"
        f"**检查时间**: {today}\n"
        f"**检查人**: Agent\n\n"
        f"## 判定理由\n\n"
        f"{reason}\n\n"
        f"## 下一步动作\n\n"
        f"直接从阶段 {start_stage}（{STAGE_LABELS[start_stage]}）开始推进；如后续发现前置缺口，按回退协议补齐。\n"
    )


def create_stage(
    root: Path,
    stage_num: int,
    display: str,
    start_stage: int,
    skip_reason: str,
    force: bool = False,
) -> None:
    stage_dir = stage_dir_for(root, stage_num)
    (stage_dir / "artifacts").mkdir(parents=True, exist_ok=True)
    write_once(stage_dir / "gate-check.md", gate_check_stub(stage_num, display), force=force)
    if stage_num < start_stage:
        write_once(
            stage_dir / "GATE.md",
            skipped_gate_md(stage_num, display, start_stage, skip_reason),
            force=force,
        )
    if stage_num == 3:
        for child in [
            "artifacts/main-results",
            "artifacts/ablation",
            "artifacts/sensitivity",
            "artifacts/statistical-tests",
        ]:
            (stage_dir / child).mkdir(parents=True, exist_ok=True)
    if stage_num == 5:
        for version in ["v1", "v2", "v3"]:
            (stage_dir / "drafts" / version).mkdir(parents=True, exist_ok=True)
        (stage_dir / "checkpoints").mkdir(parents=True, exist_ok=True)
    if stage_num == 6:
        for child in [
            "artifacts/review-1-format",
            "artifacts/review-2-logic",
            "artifacts/review-3-language",
            "artifacts/final-check",
        ]:
            (stage_dir / child).mkdir(parents=True, exist_ok=True)


def init_project(args: argparse.Namespace) -> tuple[Path, int]:
    root = resolve_project_dir(args.project_dir)
    start_stage = effective_start_stage(args)
    if args.start_stage is not None:
        skip_reason = f"项目通过 `--start-stage {start_stage}` 中途接入，本阶段标记为前置已完成/跳过。"
    else:
        skip_reason = f"初始化时已指定目标会议/期刊（{args.target_venue}），自动跳过阶段 0 选刊。"

    root.mkdir(parents=True, exist_ok=True)
    write_once(root / ".paper-workflow.env", env_text(args, root, start_stage), force=args.force)
    write_once(root / "PAPER.md", paper_md(args, start_stage), force=args.force)
    write_once(
        root / ".gitignore",
        (SKILL_ROOT / "assets" / "paper-starter" / ".gitignore").read_text(encoding="utf-8"),
        force=args.force,
    )
    write_once(root / "bibliography" / "references.bib", "% 在这里添加 BibTeX 参考文献。\n", force=args.force)

    for child in [
        "experiment/configs",
        "experiment/data",
        "experiment/src",
        "experiment/scripts",
        "experiment/results/raw",
        "experiment/results/processed",
        "experiment/figures",
        "experiment/logs",
    ]:
        (root / child).mkdir(parents=True, exist_ok=True)

    write_once(
        root / "experiment" / "logs" / "experiment-log.md",
        (SKILL_ROOT / "assets" / "experiment-log-template.md").read_text(encoding="utf-8"),
        force=args.force,
    )

    for stage_num, _slug, display in STAGES:
        create_stage(
            root,
            stage_num,
            display,
            start_stage=start_stage,
            skip_reason=skip_reason,
            force=args.force,
        )
    (root / "stage" / "rollback").mkdir(parents=True, exist_ok=True)
    return root, start_stage


def main() -> int:
    parser = argparse.ArgumentParser(description="初始化论文工作流项目")
    parser.add_argument("project_dir", help="论文项目目录。相对路径会解析到 PAPER_WORKFLOW_ROOT 下。")
    parser.add_argument("--title", default="")
    parser.add_argument("--target-venue", default="")
    parser.add_argument("--pages", type=int, default=0)
    parser.add_argument("--field", default="")
    parser.add_argument(
        "--profile",
        choices=list(PROFILES),
        default="generic",
        help="论文类型，用于选择阶段关卡要求",
    )
    parser.add_argument(
        "--start-stage",
        type=int,
        choices=range(0, 7),
        default=None,
        help="起始阶段（0-6）；不传时：未指定 --target-venue 从 0（选刊）开始，已指定则从 1（选题）开始",
    )
    parser.add_argument("--force", action="store_true", help="覆盖脚手架文件")
    args = parser.parse_args()
    root, start_stage = init_project(args)
    print(f"已初始化: {root}")
    print(f"当前阶段: {start_stage} {STAGE_LABELS[start_stage]}")
    print(f"查看状态: python3 {SKILL_ROOT}/scripts/status.py {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
