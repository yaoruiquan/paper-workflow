# 论文工作流

采用“Stage 0–6 + 关卡 + 回退”状态机模型，先对齐目标会议/期刊再围绕可追溯证据推进论文。

## 阶段概览

| 阶段 | 名称 | 主要产物 | 关卡目标 |
|---:|---|---|---|
| 0 | 选刊 | 筛选条件、艾思科蓝候选对比表、选定决策 | 先锁定检索类别、时间与投稿模板 |
| 1 | 选题 | 选题方案、研究空白分析、文献调研、可行性评估 | 避免题目薄弱或不可执行 |
| 2 | 实验设计 | 实验方案、评估协议、基线计划、工程检查 | 确认实验能回答研究问题 |
| 3 | 实验运行 | 实验日志、定稿结果与图表、异常报告、Profile 专项审计 | 确认结果完整且合理 |
| 4 | 大纲 | 大纲、页数预算、故事线、章节-实验映射、产物计划 | 确认有证据后再写草稿 |
| 5 | 写作 | 版本化草稿（`v1`/`v2`/`v3`+）、内容冻结记录 | 确认草稿持续收敛 |
| 6 | 审查 | 格式/逻辑/语言三遍审查报告、投稿就绪清单 | 确认达到投稿准备状态 |

## 项目目录职责划分

若 `.env` 配置了 `PAPER_WORKFLOW_ROOT`，每篇论文创建在其下独立子目录中：

```text
<paper-name>/
├── .paper-workflow.env        # 状态机元数据（阶段、Profile、目标会议）
├── .gitignore                 # 忽略临时大文件与缓存
├── PAPER.md                   # 论文总览（研究问题、贡献、当前阶段）
├── bibliography/
│   └── references.bib         # 统一参考文献库
├── experiment/                # 可执行实验工作区（代码、配置、原始输出、唯一运行日志）
│   ├── configs/
│   ├── data/
│   ├── src/
│   ├── scripts/
│   ├── results/{raw,processed}/
│   ├── figures/
│   └── logs/experiment-log.md
└── stage/                     # 面向论文决策与审稿的阶段产物
    ├── 0-venue/               # 艾思科蓝选刊/选会需求、候选对比与决策
    ├── 1-topic/
    ├── 2-experiment-design/
    ├── 3-experiment-run/      # 论文定稿主结果、异常报告、统计/审计报告
    ├── 4-outline/
    ├── 5-writing/             # drafts/vN/ 与 checkpoints/content-freeze.md
    ├── 6-review/              # review-1-format / review-2-logic / review-3-language / final-check
    └── rollback/              # 回退留痕记录
```

职责边界：`experiment/` 保存可复现代码、配置、原始结果与唯一 `experiment-log.md`；`stage/3-experiment-run/artifacts/` 保存筛选后进入论文的主结果汇总、图/表成品、异常报告与审计结论，避免两处重复维护日志。

## 阶段推进与中途接手

- **正常推进**：每个阶段结束先运行 `scripts/gate_check.py` 生成 `gate-check.md`，再运行 `scripts/advance_stage.py` 写入 `GATE.md` 并同步更新 `.paper-workflow.env` 与 `PAPER.md` 的当前阶段。
- **自动起点与中途接手**：初始化时若未传 `--target-venue`，默认从 `Stage 0`（选刊）开始；已传 `--target-venue` 时自动跳过 `Stage 0` 从 `Stage 1`（选题）开始；也可显式传 `--start-stage N`（0–6），前置阶段自动标记为 `SKIPPED`。
- **回退**：后续阶段发现证据不足或实验设计缺陷时，先运行 `scripts/rollback.py` 写入回退记录并切回目标阶段，再补齐证据。
- **按类型分流**：初始化通过 `--profile` 指定 `generic`、`simulation`、`ml-experiment`、`engineering-design` 或 `review`，Stage 3 关卡据此加载差异化检查项。
