#!/usr/bin/env python3
"""检查论文工作流阶段必需产物。"""

from __future__ import annotations

import argparse
import re
from datetime import datetime
from pathlib import Path

from common import (
    STAGE_LABELS,
    STAGE_SLUGS,
    read_key_value_file,
    resolve_project_dir,
    stage_dir_for,
)

TEXT_SUFFIXES = {".md", ".txt", ".tex", ".bib", ".yaml", ".yml", ".json", ".jsonl", ".csv"}

PLACEHOLDER_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("[TODO]", re.compile(r"\[TODO\]", re.IGNORECASE)),
    ("待填写", re.compile(r"待填写")),
    ("待补充", re.compile(r"待补充")),
    ("待运行", re.compile(r"待运行")),
    ("YYYY-MM-DD", re.compile(r"\bYYYY-MM-DD\b")),
)

# Paths starting with "root:" resolve relative to project root; others resolve relative to stage dir.
# A tuple of paths means any one of them satisfies the requirement (first is primary).
REQUIRED: dict[int, list[str | tuple[str, ...]]] = {
    0: [
        "artifacts/venue-requirements.md",
        "artifacts/venue-candidates.md",
        "artifacts/venue-decision.md",
    ],
    1: [
        "artifacts/topic-proposal.md",
        "artifacts/gap-analysis.md",
        "artifacts/literature-survey.md",
        "artifacts/core-refs.bib",
        "artifacts/feasibility-check.md",
    ],
    2: [
        "artifacts/experiment-design.md",
        "artifacts/evaluation-protocol.md",
        "artifacts/baseline-plan.md",
        "artifacts/project-check.md",
    ],
    3: [
        "artifacts/main-results",
        ("root:experiment/logs/experiment-log.md", "artifacts/experiment-log.md"),
        "artifacts/anomaly-report.md",
    ],
    4: [
        "artifacts/outline.md",
        "artifacts/page-budget.md",
        "artifacts/storyline.md",
        "artifacts/section-experiment-map.md",
        "artifacts/artifact-plan.md",
    ],
    5: [
        "drafts/v1",
        "drafts/v2",
        "drafts/v3",
        "checkpoints/content-freeze.md",
    ],
    6: [
        "artifacts/review-1-format/report.md",
        "artifacts/review-2-logic/report.md",
        "artifacts/review-3-language/report.md",
        "artifacts/final-check/submission-ready.md",
    ],
}

PROFILE_REQUIRED: dict[str, dict[int, list[str | tuple[str, ...]]]] = {
    "generic": {
        3: ["artifacts/statistical-tests"],
    },
    "ml-experiment": {
        3: ["artifacts/statistical-tests", "artifacts/seed-stability-report.md"],
    },
    "simulation": {
        3: ["artifacts/validation-report.md", "artifacts/result-audit.md"],
    },
    "engineering-design": {
        3: ["artifacts/constraint-check.md", "artifacts/sensitivity"],
    },
    "review": {
        3: ["artifacts/evidence-table.md", "artifacts/source-quality-check.md"],
    },
}


def read_env(root: Path) -> dict[str, str]:
    return read_key_value_file(root / ".paper-workflow.env")


def requirements_for(root: Path, stage: int) -> list[str | tuple[str, ...]]:
    profile = read_env(root).get("PAPER_PROFILE", "generic") or "generic"
    if profile not in PROFILE_REQUIRED:
        profile = "generic"
    return REQUIRED[stage] + PROFILE_REQUIRED[profile].get(stage, [])


def resolve_spec_path(root: Path, stage_dir: Path, spec: str) -> Path:
    if spec.startswith("root:"):
        return root / spec[len("root:") :]
    return stage_dir / spec


def display_spec(spec: str | tuple[str, ...]) -> str:
    primary = spec[0] if isinstance(spec, tuple) else spec
    return primary[len("root:") :] if primary.startswith("root:") else primary


def check_text_file(path: Path, allow_placeholders: bool = False) -> tuple[bool, str]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    stripped = text.strip()
    if not stripped:
        return False, "空文件"

    if path.suffix.lower() == ".md":
        body_lines = [
            line.strip()
            for line in stripped.splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        if not body_lines:
            return False, "仅含标题占位"
    elif path.suffix.lower() == ".bib":
        content_lines = [
            line.strip()
            for line in stripped.splitlines()
            if line.strip() and not line.strip().startswith("%")
        ]
        if not content_lines:
            return False, "无有效 BibTeX 条目"

    if not allow_placeholders:
        for label, pattern in PLACEHOLDER_PATTERNS:
            if pattern.search(stripped):
                return False, f"含未完成占位符: {label}"
    return True, "ok"


def check_path(path: Path, allow_placeholders: bool = False) -> tuple[bool, str]:
    if not path.exists():
        return False, "缺失"
    if path.is_file():
        if path.suffix.lower() in TEXT_SUFFIXES:
            return check_text_file(path, allow_placeholders=allow_placeholders)
        return (path.stat().st_size > 0, "ok" if path.stat().st_size > 0 else "空文件")
    if path.is_dir():
        files = [
            item
            for item in sorted(path.rglob("*"))
            if item.is_file() and not item.name.startswith(".")
        ]
        if not files:
            return False, "目录无实质文件"
        substantive_count = 0
        placeholder_hits: list[str] = []
        for file_path in files:
            ok, reason = check_path(file_path, allow_placeholders=allow_placeholders)
            if ok:
                substantive_count += 1
            elif reason.startswith("含未完成占位符"):
                placeholder_hits.append(f"{file_path.name}({reason})")
        if placeholder_hits:
            return False, "; ".join(placeholder_hits[:3])
        if substantive_count == 0:
            return False, "目录内文件均为空或占位"
        return True, "ok"
    return False, "缺失"


def check_requirement(
    root: Path,
    stage_dir: Path,
    spec: str | tuple[str, ...],
    allow_placeholders: bool = False,
) -> tuple[str, bool, str]:
    label = display_spec(spec)
    candidates = spec if isinstance(spec, tuple) else (spec,)
    last_reason = "缺失"
    for candidate in candidates:
        ok, reason = check_path(
            resolve_spec_path(root, stage_dir, candidate),
            allow_placeholders=allow_placeholders,
        )
        if ok:
            return label, True, "ok"
        if reason != "缺失" or last_reason == "缺失":
            last_reason = reason
    return label, False, last_reason


def check_stage(
    root: Path,
    stage: int,
    allow_placeholders: bool = False,
) -> tuple[str, list[tuple[str, bool, str]]]:
    stage_dir = stage_dir_for(root, stage)
    rows = [
        check_requirement(root, stage_dir, item, allow_placeholders=allow_placeholders)
        for item in requirements_for(root, stage)
    ]
    status = "PASS" if all(ok for _, ok, _ in rows) else "BLOCK"
    return status, rows


def report_text(stage: int, status: str, rows: list[tuple[str, bool, str]]) -> str:
    lines = [
        f"# 关卡检查：阶段 {stage} - {STAGE_LABELS[stage]}",
        "",
        f"**状态**: {status}",
        f"**检查时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "## 必需项",
        "",
    ]
    for item, ok, reason in rows:
        mark = "x" if ok else " "
        suffix = "" if ok else f" （{reason}）"
        lines.append(f"- [{mark}] {item}{suffix}")
    lines.extend(["", "## 阻塞项", ""])
    missing = [(item, reason) for item, ok, reason in rows if not ok]
    if missing:
        lines.extend(f"- {item}: {reason}" for item, reason in missing)
    else:
        lines.append("- 无")
    lines.extend(["", "## 下一步动作", ""])
    if status == "PASS":
        lines.append(
            f"运行 `advance_stage.py <project_dir> --stage {stage} --decision PASS --reason \"...\"` 写入 `GATE.md` 并推进阶段。"
        )
    else:
        lines.append("先补齐上方阻塞项后重跑 `gate_check.py`，或经明确批准后执行 `CONDITIONAL_PASS`。")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="检查阶段关卡")
    parser.add_argument("project_dir", help="论文项目目录。相对路径会解析到 PAPER_WORKFLOW_ROOT 下。")
    parser.add_argument("--stage", type=int, required=True, choices=sorted(STAGE_SLUGS))
    parser.add_argument("--no-write", action="store_true")
    parser.add_argument("--allow-placeholders", action="store_true", help="忽略 [TODO]/待填写 等占位符检查")
    args = parser.parse_args()
    root = resolve_project_dir(args.project_dir)
    status, rows = check_stage(root, args.stage, allow_placeholders=args.allow_placeholders)
    text = report_text(args.stage, status, rows)
    if not args.no_write:
        out = stage_dir_for(root, args.stage) / "gate-check.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"已写入: {out}")
    print(text)
    return 0 if status == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
