# 阶段关卡检查清单

`scripts/gate_check.py` 会自动检查下列必需产物是否存在、包含实质内容，且不含未清理的 `[TODO]`、`待填写`、`待补充`、`待运行`、`YYYY-MM-DD` 等占位符。

## 阶段 0：选刊关卡

必需产物（相对 `stage/0-venue/`）：

- `artifacts/venue-requirements.md`
- `artifacts/venue-candidates.md`
- `artifacts/venue-decision.md`

阻塞条件：

- 未确认用户的核心检索类别（如 EI / SCI / Scopus）或时间要求（截稿/会议时间）。
- 候选会议/期刊信息未经艾思科蓝实时核对，或关键链接/截稿日期缺失。
- 最终选定目标尚未通过 `scripts/set_venue.py` 同步到 `.paper-workflow.env` 与 `PAPER.md`。

## 阶段 1：选题关卡

必需产物（相对 `stage/1-topic/`）：

- `artifacts/topic-proposal.md`
- `artifacts/gap-analysis.md`
- `artifacts/literature-survey.md`
- `artifacts/core-refs.bib`
- `artifacts/feasibility-check.md`

阻塞条件：

- 贡献点仅换应用场景，缺乏方法或证据新意；或仅停留在调参层面。
- 核心数据、实验条件或算力预算不可行。
- 预期主张无法被设计为可验证实验。

## 阶段 2：实验设计关卡

必需产物（相对 `stage/2-experiment-design/`）：

- `artifacts/experiment-design.md`
- `artifacts/evaluation-protocol.md`
- `artifacts/baseline-plan.md`
- `artifacts/project-check.md`

阻塞条件：

- 基线无法运行或缺少公平对比口径。
- 评价指标定义不清，或缺少随机种子/配置/代码版本记录机制。
- 预计计算成本超出可用时间与资源。

## 阶段 3：实验运行关卡

通用必需产物：

- `stage/3-experiment-run/artifacts/main-results/`（目录内至少有 1 个实质结果文件）
- `experiment/logs/experiment-log.md`（项目级唯一运行日志；兼容旧项目 `stage/3-experiment-run/artifacts/experiment-log.md`）
- `stage/3-experiment-run/artifacts/anomaly-report.md`

按 `PAPER_PROFILE` 追加必需产物（相对 `stage/3-experiment-run/`）：

| Profile | 追加必需产物 |
|---|---|
| `generic` | `artifacts/statistical-tests/` |
| `ml-experiment` | `artifacts/statistical-tests/`, `artifacts/seed-stability-report.md` |
| `simulation` | `artifacts/validation-report.md`, `artifacts/result-audit.md` |
| `engineering-design` | `artifacts/constraint-check.md`, `artifacts/sensitivity/` |
| `review` | `artifacts/evidence-table.md`, `artifacts/source-quality-check.md` |

阻塞条件：

- 主结果包含未解释的 `NaN`/无穷值或缺失值。
- 缺少核心图表，或多种子方差/异常现象未解释。
- 结果不支持核心主张，且未创建回退记录。

## 阶段 4：大纲关卡

必需产物（相对 `stage/4-outline/`）：

- `artifacts/outline.md`
- `artifacts/page-budget.md`
- `artifacts/storyline.md`
- `artifacts/section-experiment-map.md`
- `artifacts/artifact-plan.md`

阻塞条件：

- 任一主要主张未映射到实验、图、表或文献引用。
- 页数预算与目标会议/期刊限制冲突，或大纲未体现实验结构。

## 阶段 5：写作关卡

必需产物（相对 `stage/5-writing/`）：

- `drafts/v1/`
- `drafts/v2/`
- `drafts/v3/`
- `checkpoints/content-freeze.md`

阻塞条件：

- 任一章节为空，或草稿目录内仍残留 `[TODO]` / 占位图。
- 章节之间术语、符号或数据不一致。
- 关键证据缺失时强行冻结内容。

## 阶段 6：审查关卡

必需产物（相对 `stage/6-review/`）：

- `artifacts/review-1-format/report.md`
- `artifacts/review-2-logic/report.md`
- `artifacts/review-3-language/report.md`
- `artifacts/final-check/submission-ready.md`

阻塞条件：

- 格式审查发现模板、图表、公式或参考文献与目标要求不符。
- 逻辑审查发现无证据支撑的主张，或缺少基线/消融/统计检验。
- 试图通过语言润色掩盖未解决的实验或逻辑问题。
