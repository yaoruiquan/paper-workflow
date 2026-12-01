"""Shared constants and helpers for paper-workflow scripts."""

from __future__ import annotations

import os
import re
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]

STAGES: tuple[tuple[int, str, str], ...] = (
    (0, "venue", "选刊"),
    (1, "topic", "选题"),
    (2, "experiment-design", "实验设计"),
    (3, "experiment-run", "实验运行"),
    (4, "outline", "大纲"),
    (5, "writing", "写作"),
    (6, "review", "审查"),
)

STAGE_SLUGS: dict[int, str] = {num: slug for num, slug, _ in STAGES}
STAGE_LABELS: dict[int, str] = {num: label for num, _, label in STAGES}
PROFILES: tuple[str, ...] = (
    "generic",
    "simulation",
    "ml-experiment",
    "engineering-design",
    "review",
)


def read_key_value_file(path: Path) -> dict[str, str]:
    data: dict[str, str] = {}
    if not path.exists():
        return data
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        data[key.strip()] = value.strip().strip("\"'")
    return data


def write_env_updates(env_path: Path, updates: dict[str, str]) -> None:
    lines = env_path.read_text(encoding="utf-8").splitlines() if env_path.exists() else []
    seen: set[str] = set()
    updated: list[str] = []
    for line in lines:
        matched = False
        for key, value in updates.items():
            if line.startswith(f"{key}="):
                updated.append(f"{key}={value}")
                seen.add(key)
                matched = True
                break
        if not matched:
            updated.append(line)
    for key, value in updates.items():
        if key not in seen:
            updated.append(f"{key}={value}")
    env_path.parent.mkdir(parents=True, exist_ok=True)
    env_path.write_text("\n".join(updated).rstrip() + "\n", encoding="utf-8")


def update_paper_md_stage(root: Path, stage_num: int) -> None:
    paper_md = root / "PAPER.md"
    if not paper_md.exists():
        return
    text = paper_md.read_text(encoding="utf-8")
    replacement = f"## 当前阶段\n\n阶段 {stage_num} - {STAGE_LABELS[stage_num]}"
    new_text, count = re.subn(
        r"## 当前阶段\s*\n+[^\n#]+",
        replacement,
        text,
        count=1,
    )
    if count:
        paper_md.write_text(new_text, encoding="utf-8")


def update_paper_md_fields(root: Path, fields: dict[str, str]) -> None:
    """Update bold key-value metadata lines (e.g. **目标会议/期刊**: ...) in PAPER.md."""
    paper_md = root / "PAPER.md"
    if not paper_md.exists():
        return
    text = paper_md.read_text(encoding="utf-8")
    lines = text.splitlines()
    remaining = {k: v for k, v in fields.items() if v}
    if not remaining:
        return

    updated_lines: list[str] = []
    last_meta_idx = -1
    for line in lines:
        replaced = False
        for label, value in list(remaining.items()):
            if line.startswith(f"**{label}**:"):
                updated_lines.append(f"**{label}**: {value}")
                remaining.pop(label)
                replaced = True
                break
        if not replaced:
            updated_lines.append(line)
        if updated_lines[-1].startswith("**") and "**:" in updated_lines[-1]:
            last_meta_idx = len(updated_lines) - 1

    if remaining:
        extra = [f"**{label}**: {value}" for label, value in remaining.items()]
        insert_at = last_meta_idx + 1 if last_meta_idx >= 0 else 1
        updated_lines[insert_at:insert_at] = extra

    paper_md.write_text("\n".join(updated_lines).rstrip() + "\n", encoding="utf-8")


def stage_dir_for(root: Path, stage_num: int) -> Path:
    return root / "stage" / f"{stage_num}-{STAGE_SLUGS[stage_num]}"


def write_output_text(output_path: str | Path, text: str) -> Path:
    path = Path(output_path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def skill_env() -> dict[str, str]:
    return read_key_value_file(SKILL_ROOT / ".env")


def workflow_root() -> Path | None:
    configured = os.environ.get("PAPER_WORKFLOW_ROOT") or skill_env().get("PAPER_WORKFLOW_ROOT")
    if not configured:
        return None
    return Path(configured).expanduser().resolve()


def resolve_project_dir(project_dir: str | Path) -> Path:
    path = Path(project_dir).expanduser()
    if path.is_absolute():
        return path.resolve()
    root = workflow_root()
    if root is not None:
        return (root / path).resolve()
    return path.resolve()
