---
name: paper-workflow
description: 管理论文从选刊选会（艾思科蓝 ais.cn）、选题、文献调研、实验设计、实验运行、大纲规划、草稿迭代到格式/逻辑/语言审查的 Stage-Gate 工作流。适用于用户给出大致方向希望推荐合适会议或期刊、交互式确定论文题目、初始化或中途接手论文项目、检查实验数据或 seed 稳定性、按页数规划大纲、撰写版本化草稿、执行审稿与回退，或进行会议/Word/ACM 模板格式审查。
---

# paper-workflow

Stage-Gate 论文工作流（Stage 0–6）。以阶段产物、`GATE.md` 关卡记录和脚本输出为事实源，不凭聊天记忆推进。

> **脚本路径约定**：下文 `<SKILL_DIR>` 指本 `SKILL.md` 所在目录；在任意工作目录下均执行 `python3 <SKILL_DIR>/scripts/<script>.py ...`。若 `<SKILL_DIR>/.env` 配置了 `PAPER_WORKFLOW_ROOT`，相对项目名会自动解析到该总目录下。

## 任务路由表（按需只读对应引用）

| 用户意图 | 阶段 | 必读引用 | 核心脚本 / 模板 |
|---|---|---|---|
| 初始化项目、中途接手、查看状态 | 全局 | `references/workflow.md` | `init_paper.py`, `status.py` |
| 给方向/题目推荐合适会议或期刊（艾思科蓝） | Stage 0 | `references/venue-selection.md` | `set_venue.py`, `assets/venue-candidates-template.md` |
| 选题收敛、空白分析、文献调研 | Stage 1 | `references/stage-gates.md` | `gate_check.py`, `advance_stage.py` |
| 实验设计、数据/稳定性/显著性检查 | Stage 2-3 | `references/experiment-project.md` | `check_stat.py`, `check_seed_stability.py`, `summarize_results.py`, `sign_test.py` |
| 页数预算、大纲、章节-证据映射、草稿迭代 | Stage 4-5 | `references/writing-outline.md` | `assets/section-experiment-map-template.md`, `assets/artifact-plan-template.md` |
| 格式 / 逻辑 / 语言三遍审查 | Stage 6 | `references/review-protocol.md` | `assets/review-report-template.md` |
| Word 排版、Word-only 边界、OMML 公式/压缩 | Stage 6 分支 | `references/format-word.md` | `audit_docx_format.py` |
| ACM Word 模板专项生成与检查 | Stage 6 分支 | `references/venue-acm-word.md` | `check_acm_docx.py` |
| 关卡判定与阶段推进 / 证据不足回退 | 全局 | `references/gate-protocol.md`, `references/rollback-protocol.md` | `gate_check.py`, `advance_stage.py`, `rollback.py` |

## 执行入口

1. **完整项目模式**（管理整篇论文或推进阶段）：
   - 检查目标目录是否存在 `.paper-workflow.env`；不存在则运行 `init_paper.py`（未指定 `--target-venue` 时自动从 **Stage 0 选刊** 开始；已指定 `--target-venue` 时自动跳过 Stage 0 从 **Stage 1 选题** 开始；中途接手可显式传 `--start-stage N`）。
   - 读取 `.paper-workflow.env`、`PAPER.md` 与当前 stage 目录，按路由表加载对应 `references/*.md`。
   - 阶段完成前先运行 `gate_check.py` 自检，再运行 `advance_stage.py` 写入 `GATE.md` 并同步推进阶段。
2. **单点任务 / 审计模式**（用户只要求按方向在艾思科蓝选刊推荐、只查已有实验 CSV 或只审现成 `.docx`）：
   - 直接读取路由表中对应的专项引用并执行相应脚本或输出报告，不强行初始化全量阶段目录。

## 核心不变量

1. **产物落盘**：所有阶段结论写入 `stage/` 或 `experiment/`，选刊结果通过 `set_venue.py` 同步到项目元数据，草稿按版本写入 `stage/5-writing/drafts/vN/`，每遍审查写入 `stage/6-review/artifacts/review-*/report.md`。
2. **先过关再推进**：没有 `GATE.md` 且未通过 `gate_check.py` / `advance_stage.py` 时，禁止声称该阶段已完成。
3. **证据不足先回退**：写作或审查发现实验缺口、数据不支持主张时，先运行 `rollback.py` 留痕，再用补充证据解决，禁止用语言润色掩盖逻辑或数据问题。
4. **先验证再交付**：每次生成或修复产物都必须运行最小验证脚本并记录验证命令与剩余风险；选刊禁止编造会议/截稿信息；Word-only 场景严格遵守 `references/format-word.md` 与 `references/venue-acm-word.md` 的硬约束（禁止生成任何 PDF）。
5. **事实源冲突裁决**：脚本输出和显式阶段产物优先于 `PAPER.md` 和聊天记录。

## 常用命令速查

```bash
# 初始化（未传 --target-venue 自动从 Stage 0 选刊开始）/ 查看状态
python3 <SKILL_DIR>/scripts/init_paper.py "<project>" --title "<初步题目或方向>" --profile simulation
python3 <SKILL_DIR>/scripts/status.py "<project>"

# Stage 0 写入选定的会议或期刊并同步元数据
python3 <SKILL_DIR>/scripts/set_venue.py "<project>" --venue "<名称>" --type conference --indexing "EI, Scopus" --deadline "2026-12-04" --field "<领域>" --url "<链接>" --reason "<选定理由>"

# 关卡自检 / 判定推进 / 回退
python3 <SKILL_DIR>/scripts/gate_check.py "<project>" --stage 0
python3 <SKILL_DIR>/scripts/advance_stage.py "<project>" --stage 0 --decision PASS --reason "<判定理由>"
python3 <SKILL_DIR>/scripts/rollback.py "<project>" --from-stage 6 --to-stage 3 --reason "<回退原因>"

# 实验检查
python3 <SKILL_DIR>/scripts/check_stat.py "<project>/experiment/results" --output "<stat-audit.md>"
python3 <SKILL_DIR>/scripts/check_seed_stability.py "<csv_path>" --group-col experiment --metric-col metric --seed-col seed --value-col value --output "<seed-report.md>"
python3 <SKILL_DIR>/scripts/summarize_results.py "<project>/experiment/results" --output "<summary.md>"
python3 <SKILL_DIR>/scripts/sign_test.py "<csv_path>" --baseline-col baseline --method-col method --lower-is-better --output "<sign-test.md>"

# DOCX 通用与 ACM 专项审计
python3 <SKILL_DIR>/scripts/audit_docx_format.py "<paper.docx>" --require-structured-math --require-repeated-headers --output "<docx-audit.md>"
python3 <SKILL_DIR>/scripts/check_acm_docx.py "<paper.docx>" --output "<acm-audit.md>"
```
