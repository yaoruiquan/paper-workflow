# 关卡判定协议

每个阶段结束都必须产出 `gate-check.md`（自动自检）和 `GATE.md`（正式判定），格式定义见 `assets/gate-template.md`。

## 状态取值

- `PASS`：自检通过且无剩余阻塞项；允许推进至下一阶段。
- `CONDITIONAL_PASS`：仅剩局部可控问题，必须逐条写明缓解方案并由下一阶段吸收风险。
- `BLOCK`：缺少必需产物、存在未清理占位符或命中硬性阻塞条件；停留在当前阶段。
- `SKIPPED`：通过 `init_paper.py --start-stage N` 中途接入时，前置阶段自动标记的状态。

## 标准推进命令

优先使用 `scripts/advance_stage.py` 完成闭环（自动重跑自检、写入 `GATE.md`、同步更新 `.paper-workflow.env` 与 `PAPER.md`）：

```bash
# 通过并进入下一阶段
python3 <SKILL_DIR>/scripts/advance_stage.py "<project>" --stage 2 --decision PASS --reason "实验协议与基线脚本已验证"

# 条件通过（存在未通过自检项时必须给出 --condition 缓解方案）
python3 <SKILL_DIR>/scripts/advance_stage.py "<project>" --stage 3 --decision CONDITIONAL_PASS --condition "补跑第 5 个 seed（在写作 v1 阶段完成）" --reason "前 4 个 seed 趋势稳定"

# 阻塞并停留在当前阶段
python3 <SKILL_DIR>/scripts/advance_stage.py "<project>" --stage 4 --decision BLOCK --blocker "主主张 M2 缺少消融映射" --reason "证据映射不完整"
```

## 隐式触发规则

当用户要求直接进入下一阶段时，先检查当前阶段是否存在 `GATE.md`：若缺失，先运行 `scripts/gate_check.py`，再根据结果修复阻塞项或经明确批准后调用 `scripts/advance_stage.py`。
