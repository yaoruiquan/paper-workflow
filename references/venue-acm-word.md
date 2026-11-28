# ACM Word 提交模板专项协议

当目标模板为 ACM Word submission template 时，在 `references/format-word.md` 基础上严格执行本协议。

## 稳定编辑路线（复制模板 + 锚点替换）

1. **禁止从空白新建**：复制官方原始 `.docx` 模板作为输出基底，再做锚点定位与最小编辑，保留原有样式表与段落属性。
2. **建立前置区锚点表**：编辑前先确认模板中关键样式锚点：`Title_document`、`Short Title`、`Subtitle`、`Authors`、`Affiliation`、`Abstract`、`CCSDescription`、`KeyWords`、`ACMRefHead`、`ACMRef`、首个 `Head1`、`ReferenceHead` 和 `Bib_entry`。
3. **作者区处理**：
   - 作者、单位或通讯作者信息暂未提供时，保留模板原作者占位段，不要删除作者区。
   - 信息提供后仅替换对应 `Authors` / `Affiliation` 样式段落的文本，保留原样式；终稿审查时加 `--forbid-author-placeholders` 确保无残留占位文本。
4. **CCS 与 Keywords**：
   - 前置区顺序必须为：`Title_document` → `Authors` → `Abstract` → `CCSDescription`（以 `CCS CONCEPTS` 开头）→ `KeyWords`（以 `Additional Keywords and Phrases:` 开头或独立 Keywords 标题）→ 首个 `Head1`。
   - 清除所有模板假文本（如 `Insert your first CCS term here`、`Keyword number 2` 等）。
5. **正文引用样式**：
   - 若模板/会议要求右上角数字引用，必须写成真实上标 run（`w:vertAlign w:val="superscript"`）并设置小字号（默认上限 8.5pt，即 `17` half-points）。
   - 支持单条 `[1]`、并列 `[1, 2]` 及区间 `[1-3]` / `[1–3]` 引用，并与参考文献表双向覆盖。
6. **参考文献编号**：
   - 使用 ACM `Bib_entry` 自动编号样式时，写入 Word 前剥离源稿中的纯文本 `[n]` 前缀，避免出现自动编号与文本编号重复。
7. **三线表与跨页重复表头**：
   - 禁用 `TableGrid` / `Table Grid` 样式与竖线（`left`、`right`、`insideV`）。
   - 仅保留表头上边线、表头下边线与表尾下边线，并为首行设置 `w:tblHeader`。
8. **页眉页脚与页码域**：
   - 默认提交稿不残留模板页眉/页脚假文本，正文不出现 `PAGE`/`NUMPAGES` 域。

## 必跑验证命令

通用结构审计与 ACM 专项审计全部通过后方可交付：

```bash
# 1. 通用 DOCX 结构审计
python3 <SKILL_DIR>/scripts/audit_docx_format.py "<paper.docx>" \
  --require-structured-math --require-repeated-headers \
  --output "stage/6-review/artifacts/review-1-format/docx-audit.md"

# 2. ACM 专项审计（草稿/预排版阶段，允许延期作者占位）
python3 <SKILL_DIR>/scripts/check_acm_docx.py "<paper.docx>" \
  --output "stage/6-review/artifacts/review-1-format/acm-audit.md"

# 3. 若要求指定标题另起一页，或终稿禁止作者占位：
python3 <SKILL_DIR>/scripts/check_acm_docx.py "<paper.docx>" \
  --require-page-break-before-heading "INTRODUCTION" \
  --forbid-author-placeholders \
  --output "stage/6-review/artifacts/review-1-format/acm-audit.md"
```

常用开关：`--no-single-column-check`（双栏 ACM 终稿）、`--min-references N`、`--allow-header-footer-text`、`--no-three-line-tables`。
