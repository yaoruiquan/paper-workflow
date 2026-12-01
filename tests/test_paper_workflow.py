#!/usr/bin/env python3
"""Unit tests for paper-workflow scripts."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL_ROOT / "scripts"


def run_script(script_name: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script_name), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def write_docx(
    path: Path,
    document_xml: str,
    styles_xml: str | None = None,
    headers: dict[str, str] | None = None,
) -> None:
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", document_xml)
        if styles_xml is not None:
            archive.writestr("word/styles.xml", styles_xml)
        for name, content in (headers or {}).items():
            archive.writestr(name, content)


STYLES_XML = """<?xml version="1.0" encoding="UTF-8"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:style w:type="paragraph" w:styleId="TitleDocument">
    <w:name w:val="Title_document"/>
  </w:style>
  <w:style w:type="paragraph" w:styleId="AuthorsStyle">
    <w:name w:val="Authors"/>
  </w:style>
  <w:style w:type="paragraph" w:styleId="AbstractStyle">
    <w:name w:val="Abstract"/>
  </w:style>
  <w:style w:type="paragraph" w:styleId="CCSStyle">
    <w:name w:val="CCSDescription"/>
  </w:style>
  <w:style w:type="paragraph" w:styleId="KeyWordsStyle">
    <w:name w:val="KeyWords"/>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Head1Style">
    <w:name w:val="Head1"/>
  </w:style>
  <w:style w:type="paragraph" w:styleId="RefHeadStyle">
    <w:name w:val="ReferenceHead"/>
  </w:style>
  <w:style w:type="paragraph" w:styleId="BibStyle">
    <w:name w:val="Bib_entry"/>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Normal">
    <w:rPr><w:rFonts w:eastAsia="SimSun"/></w:rPr>
  </w:style>
</w:styles>
"""


def build_acm_doc_xml(
    *,
    real_authors: bool = True,
    include_author_block: bool = True,
    with_page_break: bool = True,
    three_line_table: bool = True,
    repeated_header: bool = True,
) -> str:
    author_p = ""
    if include_author_block:
        author_text = "Alice Smith, Bob Lee" if real_authors else "First Author's Name *"
        author_p = f'<w:p><w:pPr><w:pStyle w:val="AuthorsStyle"/></w:pPr><w:r><w:t>{author_text}</w:t></w:r></w:p>'

    page_break = '<w:r><w:br w:type="page"/></w:r>' if with_page_break else ""
    tbl_style = '<w:tblStyle w:val="TableGrid"/>' if not three_line_table else ""
    tbl_borders = (
        """
        <w:tblBorders>
          <w:top w:val="single" w:sz="8"/>
          <w:bottom w:val="single" w:sz="8"/>
          <w:left w:val="none"/>
          <w:right w:val="none"/>
          <w:insideV w:val="none"/>
        </w:tblBorders>
        """
        if three_line_table
        else """
        <w:tblBorders>
          <w:top w:val="single" w:sz="4"/>
          <w:left w:val="single" w:sz="4"/>
          <w:bottom w:val="single" w:sz="4"/>
          <w:right w:val="single" w:sz="4"/>
          <w:insideV w:val="single" w:sz="4"/>
        </w:tblBorders>
        """
    )
    tbl_header = "<w:trPr><w:tblHeader/></w:trPr>" if repeated_header else ""
    refs_xml = "\n".join(
        f'<w:p><w:pPr><w:pStyle w:val="BibStyle"/></w:pPr><w:r><w:t>Author {i}. Paper {i}. 2025.</w:t></w:r></w:p>'
        for i in range(1, 7)
    )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
            xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
            xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">
  <w:body>
    <w:p><w:pPr><w:pStyle w:val="TitleDocument"/></w:pPr><w:r><w:t>Test Paper Title</w:t></w:r></w:p>
    {author_p}
    <w:p><w:pPr><w:pStyle w:val="AbstractStyle"/></w:pPr><w:r><w:t>Abstract text here.</w:t></w:r></w:p>
    <w:p><w:pPr><w:pStyle w:val="CCSStyle"/></w:pPr><w:r><w:t>CCS CONCEPTS • Computing methodologies → Machine learning.</w:t></w:r></w:p>
    <w:p><w:pPr><w:pStyle w:val="KeyWordsStyle"/></w:pPr><w:r><w:t>Additional Keywords and Phrases: workflows, evaluation</w:t></w:r></w:p>
    <w:p>{page_break}<w:pPr><w:pStyle w:val="Head1Style"/></w:pPr><w:r><w:t>1 INTRODUCTION</w:t></w:r></w:p>
    <w:p>
      <w:r><w:t>Prior work shows strong gains</w:t></w:r>
      <w:r><w:rPr><w:vertAlign w:val="superscript"/><w:sz w:val="16"/></w:rPr><w:t>[1, 2]</w:t></w:r>
      <w:r><w:t> and follow-ups</w:t></w:r>
      <w:r><w:rPr><w:vertAlign w:val="superscript"/><w:sz w:val="16"/></w:rPr><w:t>[3–6]</w:t></w:r>
      <w:r><w:t>.</w:t></w:r>
    </w:p>
    <w:p>
      <m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">
        <m:f><m:num><m:r><m:t>a</m:t></m:r></m:num><m:den><m:sSub><m:e><m:r><m:t>x</m:t></m:r></m:e><m:sub><m:r><m:t>i</m:t></m:r></m:sub></m:sSub></m:den></m:f>
      </m:oMath>
      <w:r><w:t xml:space="preserve">(1)</w:t></w:r>
    </w:p>
    <w:tbl w:id="1">
      <w:tblPr>{tbl_style}{tbl_borders}</w:tblPr>
      <w:tr>{tbl_header}<w:tc><w:tcPr><w:tcBorders><w:bottom w:val="single" w:sz="4"/></w:tcBorders></w:tcPr><w:p><w:r><w:t>Metric</w:t></w:r></w:p></w:tc></w:tr>
      <w:tr><w:tc><w:p><w:r><w:t>0.95</w:t></w:r></w:p></w:tc></w:tr>
    </w:tbl>
    <w:p><w:pPr><w:pStyle w:val="RefHeadStyle"/></w:pPr><w:r><w:t>REFERENCES</w:t></w:r></w:p>
    {refs_xml}
    <w:sectPr><w:cols w:num="1"/></w:sectPr>
  </w:body>
</w:document>
"""


class WorkflowStateMachineTests(unittest.TestCase):
    def test_stage0_auto_start_and_set_venue_lifecycle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            # 1. No --target-venue -> starts at Stage 0
            proj = Path(tmp) / "paper-venue"
            res = run_script("init_paper.py", str(proj), "--title", "UAV Energy", "--profile", "simulation")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("CURRENT_STAGE=0", (proj / ".paper-workflow.env").read_text(encoding="utf-8"))
            self.assertIn("阶段 0 - 选刊", (proj / "PAPER.md").read_text(encoding="utf-8"))
            self.assertEqual(run_script("gate_check.py", str(proj), "--stage", "0").returncode, 2)

            # Fill Stage 0 artifacts + run set_venue.py
            s0 = proj / "stage/0-venue/artifacts"
            (s0 / "venue-requirements.md").write_text("# 需求\n检索：EI；截稿：最近三月。\n", encoding="utf-8")
            (s0 / "venue-candidates.md").write_text("# 候选\n1. AI-CS 2026 (EI, Scopus)\n", encoding="utf-8")
            sv = run_script(
                "set_venue.py",
                str(proj),
                "--venue",
                "AI-CS 2026",
                "--type",
                "conference",
                "--indexing",
                "EI, Scopus",
                "--deadline",
                "2026-12-04",
                "--event-date",
                "2026-12-18",
                "--publisher",
                "IEEE",
                "--field",
                "人工智能",
                "--pages",
                "6",
                "--url",
                "https://www.ais.cn/attendees/index/example",
                "--reason",
                "主题匹配且满足EI与时间要求",
            )
            self.assertEqual(sv.returncode, 0, sv.stdout + sv.stderr)
            env_text = (proj / ".paper-workflow.env").read_text(encoding="utf-8")
            self.assertIn("TARGET_VENUE=AI-CS 2026", env_text)
            self.assertIn("VENUE_INDEXING=EI, Scopus", env_text)
            self.assertIn("VENUE_DEADLINE=2026-12-04", env_text)
            paper_text = (proj / "PAPER.md").read_text(encoding="utf-8")
            self.assertIn("**目标会议/期刊**: AI-CS 2026", paper_text)
            self.assertIn("**检索类别**: EI, Scopus", paper_text)
            self.assertTrue((s0 / "venue-decision.md").exists())

            # Pass Stage 0 -> advances to Stage 1
            adv = run_script("advance_stage.py", str(proj), "--stage", "0", "--decision", "PASS", "--reason", "venue fixed")
            self.assertEqual(adv.returncode, 0, adv.stdout + adv.stderr)
            self.assertIn("CURRENT_STAGE=1", (proj / ".paper-workflow.env").read_text(encoding="utf-8"))
            self.assertIn("阶段 1 - 选题", (proj / "PAPER.md").read_text(encoding="utf-8"))

            # Rollback from Stage 1 to Stage 0 works
            rb = run_script("rollback.py", str(proj), "--from-stage", "1", "--to-stage", "0", "--reason", "missed deadline")
            self.assertEqual(rb.returncode, 0, rb.stdout + rb.stderr)
            self.assertIn("CURRENT_STAGE=0", (proj / ".paper-workflow.env").read_text(encoding="utf-8"))

            # 2. Specifying --target-venue auto-skips Stage 0 -> starts at Stage 1
            proj2 = Path(tmp) / "paper-known-venue"
            res2 = run_script("init_paper.py", str(proj2), "--title", "Known", "--target-venue", "ACM MM")
            self.assertEqual(res2.returncode, 0, res2.stderr)
            self.assertIn("CURRENT_STAGE=1", (proj2 / ".paper-workflow.env").read_text(encoding="utf-8"))
            self.assertIn("**状态**: SKIPPED", (proj2 / "stage/0-venue/GATE.md").read_text(encoding="utf-8"))

    def test_fresh_project_does_not_falsely_pass_stage3(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "paper-a"
            res = run_script("init_paper.py", str(proj), "--title", "Paper A", "--profile", "simulation")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue((proj / ".gitignore").exists())

            gate = run_script("gate_check.py", str(proj), "--stage", "3")
            self.assertEqual(gate.returncode, 2)
            self.assertIn("artifacts/main-results", gate.stdout)
            self.assertIn("experiment/logs/experiment-log.md", gate.stdout)
            self.assertIn("含未完成占位符", gate.stdout)
            self.assertIn("artifacts/anomaly-report.md", gate.stdout)

    def test_start_stage_skips_earlier_stages_and_syncs_paper_md(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "paper-mid"
            res = run_script("init_paper.py", str(proj), "--title", "Midway", "--start-stage", "4")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("CURRENT_STAGE=4", (proj / ".paper-workflow.env").read_text(encoding="utf-8"))
            self.assertIn("阶段 4 - 大纲", (proj / "PAPER.md").read_text(encoding="utf-8"))
            self.assertIn("**状态**: SKIPPED", (proj / "stage/1-topic/GATE.md").read_text(encoding="utf-8"))
            self.assertFalse((proj / "stage/4-outline/GATE.md").exists())

    def test_advance_stage_and_rollback_cycle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp) / "paper-flow"
            run_script("init_paper.py", str(proj), "--title", "Flow")

            # Passing before artifacts exist must be refused
            blocked = run_script("advance_stage.py", str(proj), "--stage", "1", "--decision", "PASS", "--reason", "try")
            self.assertEqual(blocked.returncode, 2)

            # Fill Stage 1 required artifacts
            s1 = proj / "stage/1-topic/artifacts"
            (s1 / "topic-proposal.md").write_text("# Topic\nConcrete research problem.\n", encoding="utf-8")
            (s1 / "gap-analysis.md").write_text("# Gap\nClear gap identified.\n", encoding="utf-8")
            (s1 / "literature-survey.md").write_text("# Survey\nKey baselines compared.\n", encoding="utf-8")
            (s1 / "core-refs.bib").write_text("@article{k2025, title={A}, author={B}, year={2025}}\n", encoding="utf-8")
            (s1 / "feasibility-check.md").write_text("# Feasibility\nBudget verified.\n", encoding="utf-8")

            ok = run_script("advance_stage.py", str(proj), "--stage", "1", "--decision", "PASS", "--reason", "ready")
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("CURRENT_STAGE=2", (proj / ".paper-workflow.env").read_text(encoding="utf-8"))
            self.assertIn("阶段 2 - 实验设计", (proj / "PAPER.md").read_text(encoding="utf-8"))

            status = run_script("status.py", str(proj))
            self.assertEqual(status.returncode, 0)
            self.assertIn("当前阶段: 2 实验设计", status.stdout)
            self.assertIn("| 1 | stage/1-topic (存在) | PASS | PASS |", status.stdout)

            # Three rollbacks on same route trigger escalation warning and create 3 distinct files
            for i in range(1, 4):
                rb = run_script(
                    "rollback.py",
                    str(proj),
                    "--from-stage",
                    "2",
                    "--to-stage",
                    "1",
                    "--reason",
                    f"attempt {i}",
                )
                self.assertEqual(rb.returncode, 0, rb.stderr)
                if i == 3:
                    self.assertIn("累计回退 3 次", rb.stdout)

            rb_files = list((proj / "stage/rollback").glob("rollback-2-to-1-*.md"))
            self.assertEqual(len(rb_files), 3)
            self.assertIn("阶段 1 - 选题", (proj / "PAPER.md").read_text(encoding="utf-8"))


class ExperimentScriptsTests(unittest.TestCase):
    def test_check_stat_and_summarize_and_sign_test(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            empty_dir = tmp_path / "empty"
            empty_dir.mkdir()
            empty_res = run_script("check_stat.py", str(empty_dir))
            self.assertEqual(empty_res.returncode, 2)

            csv_path = tmp_path / "results.csv"
            csv_path.write_text(
                "experiment,metric,seed,value,baseline,method\n"
                "exp1,acc,1,0.80,0.70,0.80\n"
                "exp1,acc,2,0.81,0.71,0.81\n"
                "exp1,acc,3,0.80,0.72,0.80\n"
                "exp1,acc,4,0.82,0.73,0.82\n"
                "exp1,acc,5,0.81,0.74,0.81\n"
                "exp1,acc,6,0.80,0.75,0.80\n",
                encoding="utf-8",
            )
            nested_out = tmp_path / "nested/dir/report.md"
            stat_res = run_script("check_stat.py", str(csv_path), "--output", str(nested_out))
            self.assertEqual(stat_res.returncode, 0, stat_res.stdout)
            self.assertTrue(nested_out.exists())

            sum_out = tmp_path / "nested/summary.md"
            sum_res = run_script("summarize_results.py", str(csv_path), "--output", str(sum_out))
            self.assertEqual(sum_res.returncode, 0)
            self.assertIn("标准差", sum_out.read_text(encoding="utf-8"))

            sign_out = tmp_path / "nested/sign.md"
            sign_res = run_script("sign_test.py", str(csv_path), "--output", str(sign_out))
            self.assertEqual(sign_res.returncode, 0, sign_res.stdout)
            self.assertIn("优于基线: 6", sign_out.read_text(encoding="utf-8"))

    def test_seed_stability_detects_duplicate_seeds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "dup_seeds.csv"
            csv_path.write_text(
                "experiment,metric,seed,value\n"
                "exp1,f1,42,0.90\n"
                "exp1,f1,42,0.90\n",
                encoding="utf-8",
            )
            res = run_script("check_seed_stability.py", str(csv_path))
            self.assertEqual(res.returncode, 2)
            self.assertIn("重复Seed", res.stdout)
            self.assertIn("Seed不足(<2)", res.stdout)


class DocxAuditTests(unittest.TestCase):
    def test_audit_docx_format_elementtree_checks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            docx = Path(tmp) / "paper.docx"
            write_docx(docx, build_acm_doc_xml(), styles_xml=STYLES_XML)
            out = Path(tmp) / "reports/docx-audit.md"
            res = run_script(
                "audit_docx_format.py",
                str(docx),
                "--expect-sections",
                "1",
                "--expect-section-columns",
                "1",
                "--expect-tables",
                "1",
                "--expect-equations",
                "1",
                "--min-fractions",
                "1",
                "--min-subscripts",
                "1",
                "--require-structured-math",
                "--require-equation-numbers",
                "--require-repeated-headers",
                "--require-east-asia",
                "SimSun",
                "--output",
                str(out),
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertTrue(out.exists())
            self.assertIn("**状态**: PASS", out.read_text(encoding="utf-8"))

    def test_check_acm_docx_real_authors_and_grouped_citations(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            docx = Path(tmp) / "acm-real.docx"
            write_docx(docx, build_acm_doc_xml(real_authors=True), styles_xml=STYLES_XML)
            res = run_script(
                "check_acm_docx.py",
                str(docx),
                "--min-references",
                "6",
                "--forbid-author-placeholders",
                "--require-page-break-before-heading",
                "INTRODUCTION",
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("| author_status | filled |", res.stdout)
            self.assertIn("| body_citations | 1,2,3,4,5,6 |", res.stdout)

    def test_check_acm_docx_catches_placeholders_and_bad_table(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            docx = Path(tmp) / "acm-bad.docx"
            write_docx(
                docx,
                build_acm_doc_xml(
                    real_authors=False,
                    with_page_break=False,
                    three_line_table=False,
                    repeated_header=False,
                ),
                styles_xml=STYLES_XML,
            )
            res = run_script(
                "check_acm_docx.py",
                str(docx),
                "--min-references",
                "6",
                "--forbid-author-placeholders",
                "--require-page-break-before-heading",
                "INTRODUCTION",
            )
            self.assertEqual(res.returncode, 2)
            self.assertIn("author placeholder remains", res.stdout)
            self.assertIn("missing page break before heading: INTRODUCTION", res.stdout)
            self.assertIn("TableGrid", res.stdout)
            self.assertIn("w:tblHeader", res.stdout)


if __name__ == "__main__":
    unittest.main()
