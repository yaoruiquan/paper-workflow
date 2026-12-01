#!/usr/bin/env python3
"""写入 Stage 0 敲定的目标会议/期刊信息并同步到 .paper-workflow.env 与 PAPER.md。"""

from __future__ import annotations

import argparse
from datetime import datetime

from common import (
    resolve_project_dir,
    stage_dir_for,
    update_paper_md_fields,
    write_env_updates,
)


def render_decision_md(args: argparse.Namespace) -> str:
    today = datetime.now().strftime("%Y-%m-%d")
    venue_type_label = "学术会议" if args.type == "conference" else "期刊"
    lines = [
        "# 选刊/选会最终决策",
        "",
        f"**决策日期**: {today}",
        f"**目标会议/期刊**: {args.venue}",
        f"**类型**: {venue_type_label}",
        f"**信息来源 / 链接**: {args.url or '艾思科蓝 (https://www.ais.cn/)'}",
        f"**检索类别**: {args.indexing}",
        f"**出版商**: {args.publisher or '未注明'}",
        f"**研究领域**: {args.field or '未注明'}",
        f"**截稿时间**: {args.deadline or '未注明'}",
        f"**会议/出版时间**: {args.event_date or '未注明'}",
        f"**地点**: {args.location or '不限'}",
        f"**页数要求**: {args.pages if args.pages else '见官方模板'}",
        f"**模板 / 格式要求**: {args.format_hint or '以官方投稿指南与模板为准'}",
        "",
        "## 选定理由",
        "",
        args.reason or "满足用户目标研究方向、检索类别与时间窗口要求。",
        "",
        "## 后续约束同步",
        "",
        "- 已同步更新 `.paper-workflow.env` 与 `PAPER.md`。",
        "- Stage 1 选题与 Stage 4 页数预算需对齐上述目标会议/期刊范围与篇幅要求。",
        "- 投稿前请务必在官方 CfP / 艾思科蓝详情页二次核对最新截稿时间、模板版本与版面费。",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="写入目标会议/期刊决策并同步项目元数据")
    parser.add_argument("project_dir", help="论文项目目录。相对路径会解析到 PAPER_WORKFLOW_ROOT 下。")
    parser.add_argument("--venue", required=True, help="选定的会议或期刊名称")
    parser.add_argument("--type", choices=["conference", "journal"], default="conference", help="会议或期刊")
    parser.add_argument("--indexing", required=True, help="检索类别，例如 EI, Scopus, IEEE Xplore 或 SCI")
    parser.add_argument("--deadline", default="", help="截稿时间，例如 2026-12-04")
    parser.add_argument("--event-date", default="", help="会议时间或预计见刊周期，例如 2026-12-18")
    parser.add_argument("--publisher", default="", help="出版商，例如 IEEE / ACM / Springer / Elsevier")
    parser.add_argument("--location", default="", help="会议地点，例如 中国·广州市")
    parser.add_argument("--field", default="", help="研究领域，例如 人工智能")
    parser.add_argument("--pages", type=int, default=0, help="目标页数限制")
    parser.add_argument("--url", default="", help="艾思科蓝详情页或官网链接")
    parser.add_argument("--format-hint", default="", help="模板/格式提示，例如 ACM Word 模板 / IEEE 双栏 LaTeX")
    parser.add_argument("--reason", default="", help="选定该会议/期刊的核心理由")
    parser.add_argument("--no-decision-file", action="store_true", help="仅更新元数据，不覆写 stage/0-venue/artifacts/venue-decision.md")
    args = parser.parse_args()

    root = resolve_project_dir(args.project_dir)
    env_updates: dict[str, str] = {
        "TARGET_VENUE": args.venue,
        "VENUE_TYPE": args.type,
        "VENUE_INDEXING": args.indexing,
    }
    if args.publisher:
        env_updates["VENUE_PUBLISHER"] = args.publisher
    if args.deadline:
        env_updates["VENUE_DEADLINE"] = args.deadline
    if args.url:
        env_updates["VENUE_URL"] = args.url
    if args.field:
        env_updates["FIELD"] = args.field
    if args.pages:
        env_updates["PAGE_LIMIT"] = str(args.pages)

    write_env_updates(root / ".paper-workflow.env", env_updates)

    paper_fields: dict[str, str] = {
        "目标会议/期刊": args.venue,
        "检索类别": args.indexing,
    }
    if args.pages:
        paper_fields["页数限制"] = str(args.pages)
    if args.field:
        paper_fields["研究领域"] = args.field
    if args.deadline:
        paper_fields["截稿时间"] = args.deadline
    if args.url:
        paper_fields["会议/期刊链接"] = args.url
    update_paper_md_fields(root, paper_fields)

    if not args.no_decision_file:
        decision_path = stage_dir_for(root, 0) / "artifacts" / "venue-decision.md"
        decision_path.parent.mkdir(parents=True, exist_ok=True)
        decision_path.write_text(render_decision_md(args), encoding="utf-8")
        print(f"已写入: {decision_path}")

    print(f"已同步目标会议/期刊: {args.venue} ({args.indexing})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
