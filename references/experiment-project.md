# 实验项目规范

在项目 `experiment/` 下维护可复现、可追溯的实验工程，确保论文中每个关键数值都能定位到具体配置、日志和结果文件。

## 目录与运行日志

- 目录结构由 `init_paper.py` 自动创建：`configs/`、`data/`、`src/`、`scripts/`、`results/{raw,processed}/`、`figures/`、`logs/experiment-log.md`。
- 唯一实验运行日志位于 `experiment/logs/experiment-log.md`（模板见 `assets/experiment-log-template.md`），每次运行至少记录：实验编号、日期时间、Git 提交号或代码快照、数据集版本、配置文件、随机种子、硬件环境、原始/处理后输出路径、图表路径与已知异常。
- 论文最终采纳的汇总表、定稿图与审计结论输出到 `stage/3-experiment-run/artifacts/`。

## 自动化数据检查

每批实验完成后运行对应脚本并将报告落盘：

```bash
# 缺失值 / NaN / inf / IQR 离群检测
python3 <SKILL_DIR>/scripts/check_stat.py "<project>/experiment/results" --output "<project>/stage/3-experiment-run/artifacts/stat-audit.md"

# 多随机种子稳定性（校验唯一 seed 数、重复 seed 与 CV）
python3 <SKILL_DIR>/scripts/check_seed_stability.py "<csv_path>" --group-col experiment --metric-col metric --seed-col seed --value-col value --output "<project>/stage/3-experiment-run/artifacts/seed-stability-report.md"

# 数值汇总表（均值与标准差）
python3 <SKILL_DIR>/scripts/summarize_results.py "<project>/experiment/results" --output "<project>/stage/3-experiment-run/artifacts/main-results/summary.md"

# 配对双侧符号检验
python3 <SKILL_DIR>/scripts/sign_test.py "<csv_path>" --baseline-col baseline --method-col method --lower-is-better --output "<project>/stage/3-experiment-run/artifacts/statistical-tests/sign-test.md"
```

同步执行人工核对：

- 存在公开基线报告值时，核对复现偏差并说明原因。
- 将所有异常实验、失败运行和边界失效记录到 `stage/3-experiment-run/artifacts/anomaly-report.md`。
- 论文中的每个关键指标数值必须能追溯到结果文件或审计报告，不凭控制台临时输出手抄。

## 按 `PAPER_PROFILE` 聚焦验收

| Profile | Stage 3 重点验证项 |
|---|---|
| `simulation` | 模型物理/数学守恒、边界与约束可行性、参数敏感性及结果审计（`validation-report.md`, `result-audit.md`） |
| `ml-experiment` | 多随机种子稳定性、显著性检验、公平基线复现与消融分析（`statistical-tests/`, `seed-stability-report.md`） |
| `engineering-design` | 硬约束满足度、参数扫描、设计权衡与边界条件（`constraint-check.md`, `sensitivity/`） |
| `review` | 文献纳入/排除标准、证据矩阵、来源质量与引用覆盖（`evidence-table.md`, `source-quality-check.md`） |
| `generic` | 通用统计检验与主结果可追溯性（`statistical-tests/`） |

## 投稿级图表要求

进入 Stage 4 前确认图表已达到可投稿标准：

- 优先矢量格式（`.pdf`、`.svg`），位图需高分辨率（≥ 300 DPI），定量结果图禁止使用截图。
- 坐标轴、图例、单位和术语与正文严格一致；按目标单栏/双栏宽度检查最终缩放字号，确保无文字出框、重叠或裁切。
- 系统/方法架构图需体现清晰模块层级与信息/数据/控制流向，避免无语义的纯方框堆砌。
- 每张图对应明确实验结果或方法模块，不放装饰图。
