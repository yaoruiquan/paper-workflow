#!/usr/bin/env python3
"""Audit DOCX structure for conference-paper formatting checks."""

from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from common import write_output_text

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
}


def qn(ns: str, name: str) -> str:
    return f"{{{NS[ns]}}}{name}"


def read_zip_text(path: Path, member: str) -> str:
    with zipfile.ZipFile(path) as archive:
        return archive.read(member).decode("utf-8")


def read_optional_zip_text(path: Path, member: str) -> str:
    with zipfile.ZipFile(path) as archive:
        if member not in archive.namelist():
            return ""
        return archive.read(member).decode("utf-8")


def count_section_columns(doc_root: ET.Element) -> list[str]:
    columns: list[str] = []
    for section in doc_root.findall(".//w:sectPr", NS):
        cols = section.find("./w:cols", NS)
        num = cols.attrib.get(qn("w", "num")) if cols is not None else None
        columns.append(num or "1")
    return columns


def collect_non_math_texts(element: ET.Element, out: list[str]) -> None:
    if element.tag in {qn("m", "oMath"), qn("m", "oMathPara")}:
        return
    if element.tag == qn("w", "t") and element.text:
        out.append(element.text)
    for child in element:
        collect_non_math_texts(child, out)


def find_equation_numbers(doc_root: ET.Element) -> list[str]:
    found: list[str] = []
    for paragraph in doc_root.findall(".//w:p", NS):
        non_math_tokens: list[str] = []
        collect_non_math_texts(paragraph, non_math_tokens)
        matched_in_para = False
        for token in non_math_tokens:
            match = re.fullmatch(r"\s*\((\d+)\)\s*", token)
            if match:
                found.append(match.group(1))
                matched_in_para = True
        if not matched_in_para and paragraph.find(".//m:oMath", NS) is not None:
            joined = "".join(non_math_tokens).strip()
            tail = re.search(r"\((\d+)\)\s*$", joined)
            if tail:
                found.append(tail.group(1))
    return found


def collect_east_asia_fonts(doc_root: ET.Element, styles_root: ET.Element | None = None) -> list[str]:
    fonts: set[str] = set()
    roots = [doc_root] + ([styles_root] if styles_root is not None else [])
    for root in roots:
        for rfonts in root.findall(".//w:rFonts", NS):
            val = rfonts.attrib.get(qn("w", "eastAsia"))
            if val:
                fonts.add(val)
    return sorted(fonts)


def count_repeated_header_tables(doc_root: ET.Element) -> int:
    count = 0
    for tbl in doc_root.findall(".//w:tbl", NS):
        first_row = tbl.find("./w:tr", NS)
        if first_row is not None and first_row.find("./w:trPr/w:tblHeader", NS) is not None:
            count += 1
    return count


def all_plain_text(doc_root: ET.Element) -> str:
    lines: list[str] = []
    for p in doc_root.findall(".//w:p", NS):
        parts = [node.text for node in p.findall(".//w:t", NS) if node.text]
        parts.extend(node.text for node in p.findall(".//m:t", NS) if node.text)
        if parts:
            lines.append("".join(parts))
    return "\n".join(lines)


def summarize(doc_root: ET.Element, styles_root: ET.Element | None = None) -> dict[str, object]:
    tables = doc_root.findall(".//w:tbl", NS)
    return {
        "sections": len(doc_root.findall(".//w:sectPr", NS)),
        "section_columns": count_section_columns(doc_root),
        "tables": len(tables),
        "tables_repeated_header": count_repeated_header_tables(doc_root),
        "figures": len(doc_root.findall(".//wp:inline", NS)) + len(doc_root.findall(".//wp:anchor", NS)),
        "omath": len(doc_root.findall(".//m:oMath", NS)),
        "fractions": len(doc_root.findall(".//m:f", NS)),
        "subscripts": len(doc_root.findall(".//m:sSub", NS)),
        "superscripts": len(doc_root.findall(".//m:sSup", NS)),
        "subsuperscripts": len(doc_root.findall(".//m:sSubSup", NS)),
        "accents": len(doc_root.findall(".//m:acc", NS)),
        "equation_numbers": find_equation_numbers(doc_root),
        "east_asia_fonts": collect_east_asia_fonts(doc_root, styles_root),
    }


def add_expectation_issue(issues: list[str], label: str, actual: object, expected: object) -> None:
    if actual != expected:
        issues.append(f"{label}: expected {expected}, got {actual}")


def audit(
    xml: str,
    args: argparse.Namespace,
    styles_xml: str = "",
) -> tuple[dict[str, object], list[str]]:
    doc_root = ET.fromstring(xml.encode("utf-8"))
    styles_root = ET.fromstring(styles_xml.encode("utf-8")) if styles_xml else None
    summary = summarize(doc_root, styles_root)
    plain_text = all_plain_text(doc_root)
    issues: list[str] = []

    if args.expect_sections is not None:
        add_expectation_issue(issues, "sections", summary["sections"], args.expect_sections)
    if args.expect_tables is not None:
        add_expectation_issue(issues, "tables", summary["tables"], args.expect_tables)
    if args.expect_figures is not None:
        add_expectation_issue(issues, "figures", summary["figures"], args.expect_figures)
    if args.expect_equations is not None:
        add_expectation_issue(issues, "Word math objects", summary["omath"], args.expect_equations)
    if args.expect_section_columns:
        expected_columns = [item.strip() for item in args.expect_section_columns.split(",") if item.strip()]
        add_expectation_issue(issues, "section columns", summary["section_columns"], expected_columns)

    if args.min_fractions is not None and int(summary["fractions"]) < args.min_fractions:
        issues.append(f"fractions: expected at least {args.min_fractions}, got {summary['fractions']}")
    if args.min_subscripts is not None and int(summary["subscripts"]) < args.min_subscripts:
        issues.append(f"subscripts: expected at least {args.min_subscripts}, got {summary['subscripts']}")
    if args.require_structured_math and summary["omath"]:
        structured = sum(
            int(summary[key]) for key in ("fractions", "subscripts", "superscripts", "subsuperscripts", "accents")
        )
        if structured == 0:
            issues.append("equations are OMML objects but contain no structured math nodes")
    if args.require_equation_numbers and not summary["equation_numbers"]:
        issues.append("no equation numbers were found outside OMML math zones")
    if args.require_repeated_headers and int(summary["tables"]) > int(summary["tables_repeated_header"]):
        issues.append(
            f"tables missing repeated header (w:tblHeader): {summary['tables_repeated_header']}/{summary['tables']}"
        )
    if args.require_east_asia:
        accepted_fonts = set(args.require_east_asia)
        found_fonts = set(summary["east_asia_fonts"])
        if not accepted_fonts.intersection(found_fonts):
            issues.append(f"eastAsia font not found; accepted {sorted(accepted_fonts)}, got {sorted(found_fonts)}")

    for marker in args.forbid_linear:
        if marker and (marker in xml or marker in plain_text):
            issues.append(f"linear formula marker found: {marker}")
    return summary, issues


def markdown(path: Path, summary: dict[str, object], issues: list[str]) -> str:
    lines = [
        "# DOCX 格式审计",
        "",
        f"**文件**: `{path}`",
        f"**状态**: {'PASS' if not issues else 'BLOCK'}",
        "",
        "## 结构摘要",
        "",
        "| 项目 | 数值 |",
        "|---|---:|",
    ]
    for key in [
        "sections",
        "tables",
        "tables_repeated_header",
        "figures",
        "omath",
        "fractions",
        "subscripts",
        "superscripts",
        "subsuperscripts",
        "accents",
    ]:
        lines.append(f"| {key} | {summary[key]} |")
    lines.extend(
        [
            f"| section_columns | {', '.join(summary['section_columns']) or '-'} |",
            f"| equation_numbers | {', '.join(summary['equation_numbers']) or '-'} |",
            f"| eastAsia_fonts | {', '.join(summary['east_asia_fonts']) or '-'} |",
            "",
            "## 问题",
            "",
        ]
    )
    if issues:
        lines.extend(f"- {issue}" for issue in issues)
    else:
        lines.append("- 无")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="审计 DOCX 会议论文格式结构")
    parser.add_argument("docx_path")
    parser.add_argument("--output", help="将 Markdown 审计报告写入指定路径")
    parser.add_argument("--expect-sections", type=int)
    parser.add_argument("--expect-section-columns", help="逗号分隔的分栏数，例如 1,2")
    parser.add_argument("--expect-tables", type=int)
    parser.add_argument("--expect-figures", type=int)
    parser.add_argument("--expect-equations", type=int)
    parser.add_argument("--min-fractions", type=int)
    parser.add_argument("--min-subscripts", type=int)
    parser.add_argument("--require-structured-math", action="store_true")
    parser.add_argument("--require-equation-numbers", action="store_true")
    parser.add_argument("--require-repeated-headers", action="store_true", help="要求所有表格首行设置 w:tblHeader")
    parser.add_argument("--require-east-asia", action="append", default=[], help="要求出现指定 eastAsia 字体，可重复")
    parser.add_argument("--forbid-linear", action="append", default=[], help="禁止出现的线性公式占位文本，可重复")
    args = parser.parse_args()

    path = Path(args.docx_path).expanduser().resolve()
    xml = read_zip_text(path, "word/document.xml")
    styles_xml = read_optional_zip_text(path, "word/styles.xml")
    summary, issues = audit(xml, args, styles_xml=styles_xml)
    text = markdown(path, summary, issues)
    if args.output:
        write_output_text(args.output, text)
    print(text)
    return 0 if not issues else 2


if __name__ == "__main__":
    raise SystemExit(main())
