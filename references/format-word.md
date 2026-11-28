# Word / DOCX 格式协议

适用于 Word 会议/期刊投稿、双栏或单栏模板排版、OMML 公式/图表/表格结构验证及 Word-only 页数压缩。若使用 ACM Word 提交模板，还需配合阅读 `references/venue-acm-word.md`。

## 排版路径选择（以投稿事实源为准）

- 会议提供 Word 模板或用户要求交付 `.docx` 时，DOCX 是唯一主路径；验收标准是 DOCX 结构与模板一致性。
- LaTeX 仅在以下辅助场景使用，不得替代 DOCX 模板审查：维护 BibTeX/DOI、推导复杂公式再转为 Word OMML、或按需生成独立 `.tex` 备用分支。避免用 `Markdown -> LaTeX -> PDF/Word` 作为 Word 模板默认管线（极易丢失模板样式、栏宽、引用上标与前置区）。
- **Word-only 硬约束**：若用户明确要求“只要 Word / 不用 PDF / 不要 PDF”，禁止生成任何 PDF（包括临时 PDF、渲染检查 PDF 和页数检查 PDF）。此时以 DOCX/XML 结构检查作为最小格式验证，并在报告中将最终页数、分页和视觉效果标记为“需 Word/WPS 人工确认”。
- **页数事实源**：Word/WPS 打开结果是最终页数依据；LibreOffice/UNO 仅在用户明确允许时作辅助参考，不得替代 Word/WPS 验收。

## 通用 Word 生成规则

1. **版本化输出**：不覆盖旧版本，文件名带 `vN` 或语义后缀，并记录对应的 Markdown 源稿。
2. **分栏与前置区**：按模板要求设置单栏标题/作者/摘要区与双栏正文分节（`w:sectPr`）；作者信息若延期补齐，保留占位并在最终清单标注。
3. **表格规范**：
   - 表格宽度严格匹配目标单栏或通栏宽度，列宽固定；文字过长时优先精简文案或合并列，而非把字号压到不可读。
   - 所有可能跨页的表格首行必须设置重复标题行（OOXML：`w:tblHeader`），避免翻页后缺表头。
4. **强制换页**：用户要求指定章节另起一页时，插入真实 Word 分页符（`w:br w:type="page"`），不用空段落凑页。
5. **原生 OMML 公式**：公式必须写成真实 Word 数学对象，编号作为普通文本放在公式对象外；线性文本包在公式框内仍属不合格。
6. **中英文双稿**：分别保留独立源稿，中文字体需正确设置 `w:eastAsia` 属性。

## OMML 与 DOCX 结构审计

每次生成或修改 `.docx` 后运行结构审计脚本：

```bash
python3 <SKILL_DIR>/scripts/audit_docx_format.py "<paper.docx>" \
  --require-structured-math \
  --require-equation-numbers \
  --require-repeated-headers \
  --output "stage/6-review/artifacts/review-1-format/docx-audit.md"
```

可选参数按需追加：

- `--expect-section-columns "1,2"`：校验单栏前置区 + 双栏正文分节。
- `--expect-tables N --expect-figures N --expect-equations N`：校验图表公式数量。
- `--min-fractions N --min-subscripts N`：校验结构化 OMML 节点（`m:oMath`、`m:f`、`m:sSub`、`m:sSup`、`m:sSubSup`、`m:acc`）。
- `--forbid-linear "P_load(t)" --forbid-linear "Delta t"`：拦截残留的线性公式文本。
- `--require-east-asia "SimSun" --require-east-asia "宋体"`：检查中文稿东亚字体。

若当前运行环境额外提供了 OOXML/文档处理工具或插件，可用于增强样式/表格/图片检查，但同样必须遵守 Word-only 禁 PDF 约束（用户允许视觉检查时可仅输出 PNG 供内部 QA，最终仍只交付 DOCX）。

## Word-only 页数压缩流程

用户反馈 Word/WPS 中打开超出页数限制时，走可回退的小步压缩：

1. 保留完整源稿与完整 DOCX，不直接覆盖。
2. 新建短版源稿和对应 DOCX（如 `paper-en-short-8page.md` / `paper-en-short-8page.docx`）。
3. 记录压缩前后词数差；优先精简重复解释、冗长枚举和可合并段落，不删核心实验数据、图表、参考文献覆盖或关键结论。
4. 每次“再压一点”按约 150–250 英文词（或等量中文）小步推进，避免一次性过度删减。
5. 每轮生成后重跑 `audit_docx_format.py`（以及对应会议专项脚本），并将页数确认项写回审查报告。
