# paper-workflow

A stage-gated research paper workflow skill for AI coding agents (Claude Code / Codex / Antigravity). It manages papers from topic selection and reproducible experiments through evidence-mapped drafting, structured review, and OOXML/DOCX format auditing—using files, gate records, and script outputs as the source of truth rather than chat memory.

## Workflow Overview

```text
Stage 1: Topic ─▶ Stage 2: Experiment Design ─▶ Stage 3: Experiment Run
                                                          │
Stage 6: Review ◀─ Stage 5: Versioned Writing ◀─ Stage 4: Outline & Evidence Map
   │
   └── Any evidence gap triggers explicit rollback (stage/rollback/)
```

- **State-machine lifecycle**: `init_paper.py` → `gate_check.py` → `advance_stage.py` / `rollback.py` → `status.py`.
- **Profile-aware Stage 3 gates**: adapts required verification artifacts across `generic`, `simulation`, `ml-experiment`, `engineering-design`, and `review`.
- **Two entry modes**: full 6-stage project tracking (including `--start-stage N` for mid-way handoff) or standalone auditing on existing CSV/JSON results and `.docx` drafts.
- **Zero-dependency tooling**: pure Python 3 standard library scripts for statistical checks, multi-seed stability, paired sign tests, and ElementTree-based DOCX/ACM OOXML audits.

## Quick Start

Optionally configure a default workspace root in `.env` (see [`.env.example`](.env.example)):

```bash
cp .env.example .env
# Set PAPER_WORKFLOW_ROOT=/path/to/paper-projects
```

Initialize a project and inspect status:

```bash
python3 scripts/init_paper.py "my-paper" \
  --title "Paper Title" \
  --target-venue "ACM Conference" \
  --pages 8 \
  --profile simulation

python3 scripts/status.py "my-paper"
```

Attach to an existing paper mid-way (marks earlier gates as `SKIPPED`):

```bash
python3 scripts/init_paper.py "existing-paper" --start-stage 5 --profile ml-experiment
```

## CLI Reference

### Stage-Gate Lifecycle

```bash
# Validate required artifacts and check for unfinished placeholders
python3 scripts/gate_check.py "<project>" --stage 3

# Write GATE.md and advance CURRENT_STAGE in .paper-workflow.env & PAPER.md
python3 scripts/advance_stage.py "<project>" --stage 3 --decision PASS --reason "All experiment audits passed"

# Record rollback and move CURRENT_STAGE backward (warns at >= 3 rollbacks on the same route)
python3 scripts/rollback.py "<project>" --from-stage 6 --to-stage 3 --reason "Missing ablation baseline"
```

### Experiment Audits

```bash
python3 scripts/check_stat.py "<project>/experiment/results" --output "<stat-audit.md>"
python3 scripts/check_seed_stability.py "<csv_path>" --group-col experiment --metric-col metric --seed-col seed --value-col value --output "<seed-report.md>"
python3 scripts/summarize_results.py "<project>/experiment/results" --output "<summary.md>"
python3 scripts/sign_test.py "<csv_path>" --baseline-col baseline --method-col method --lower-is-better --output "<sign-test.md>"
```

### DOCX & ACM Template Audits

```bash
# Generic OOXML structure, OMML math nodes, and repeated table headers
python3 scripts/audit_docx_format.py "<paper.docx>" \
  --require-structured-math \
  --require-equation-numbers \
  --require-repeated-headers \
  --output "<docx-audit.md>"

# ACM Word submission-template audit (front matter, CCS/Keywords, citations, three-line tables, page breaks)
python3 scripts/check_acm_docx.py "<paper.docx>" \
  --require-page-break-before-heading "INTRODUCTION" \
  --forbid-author-placeholders \
  --output "<acm-audit.md>"
```

## Repository Structure

```text
paper-workflow/
├── SKILL.md                   # Lean agent entry router, invariants, and command sheet
├── references/                # Progressive-disclosure protocols
│   ├── workflow.md            # 6-stage architecture & directory boundaries
│   ├── stage-gates.md         # Per-stage and per-profile gate checklists
│   ├── gate-protocol.md       # PASS / CONDITIONAL_PASS / BLOCK / SKIPPED rules
│   ├── rollback-protocol.md   # Rollback paths and escalation rules
│   ├── experiment-project.md  # Experiment layout, logging, and figure standards
│   ├── writing-outline.md     # Page budgets, evidence mapping, and versioned drafts
│   ├── review-protocol.md     # 3-pass review (format -> logic -> language)
│   ├── format-word.md         # Generic DOCX / Word-only / OMML / compression rules
│   └── venue-acm-word.md      # ACM Word template adapter
├── scripts/                   # Zero-dependency Python CLI scripts
├── assets/                    # Starter files and reusable Markdown templates
└── tests/                     # Unit test suite
```

## Verification

```bash
python3 -m py_compile scripts/*.py tests/*.py
python3 -m unittest discover -s tests -v
```
