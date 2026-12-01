# Stage 0：选刊与选会协议（艾思科蓝）

在进入 Stage 1 选题收敛前，先根据用户的大致方向/题目，通过**艾思科蓝（AiScholar，`https://www.ais.cn/`）** 筛选并敲定目标会议或期刊，让后续选题、页数预算与模板排版从一开始就对齐真实投稿目标。

## 一、信息收集与补问规则

拿到用户的大致题目或研究方向后，区分**自动推断项**与**必须确认项**：

1. **Agent 自行判断（不反复追问）**：
   - **研究领域**：按方向映射到艾思科蓝的领域分类（`数学`、`物理学与力学`、`航空航天科学`、`地球科学`、`生物学与生物工程`、`医学与医学工程`、`人工智能`、`计算机科学与技术`、`电子与通信技术`、`更多` 下的细分学科）。
   - **搜索关键词**：提炼 2–4 个核心中英文关键词，用于平台关键词搜索。
   - **默认栏目分流**：
     - 检索目标为 `EI` / `CPCI` / `CPCI-S` / `IEEE Xplore` / `Inspec` / `Scopus`（会议）→ 优先查 **「学术会议」** 栏目。
     - 检索目标为 `SCI` / `SCIE` / `SSCI` / `ESCI` / `A&HCI`（期刊）→ 优先查 **「SCI期刊」** 栏目。
     - 用户同时接受会议与期刊或只说 `Scopus` / `CNKI` 时，两栏一并排查或先向用户确认偏好。
2. **用户未说明时必须先询问确认（2 项硬条件）**：
   - **检索类别**：期望被哪个数据库检索（`EI`、`SCI`、`SCIE`、`SSCI`、`ESCI`、`Scopus`、`IEEE Xplore`、`CPCI`、`CPCI-S`、`CNKI`、`A&HCI`、`Inspec`、`Google Scholar` 等）。
   - **时间要求**：期望的**截稿时间**与/或**会议时间**窗口（如 `最近一周`、`最近一月`、`最近三月`、`最近半年`、`最近一年`，或毕业/评奖/结题的最晚见刊/录用节点）。
3. **可选条件（用户提了即应用，未提默认不限）**：
   - 会议地点：`亚洲`、`欧洲`、`北美洲`、`大洋洲`、`非洲` 或指定国内城市。
   - 出版商/历史口碑偏好：如 `IEEE`、`ACM`、`Springer`、`SPIE`，以及是否优先往届连续稳定检索的会议。
   - 期刊附加偏好（查「SCI期刊」时）：分区（JCR/中科院）、审稿周期、是否接受 OA/版面费范围。

确认完毕后，先将筛选条件落盘到 `stage/0-venue/artifacts/venue-requirements.md`。

## 二、艾思科蓝（`https://www.ais.cn/`）检索执行方式

按以下优先级获取真实数据，**禁止凭记忆编造会议名称、截稿日期、检索标签或链接**：

1. **优先：浏览器实时操作**（如 `ego-browser` 或当前可用的浏览器工具，复用用户已登录的 `ais.cn` 会话）
   - 会议列表页：`https://www.ais.cn/attendees`（可直接组合 URL 查询参数快速筛选，如 `https://www.ais.cn/attendees?type=7&retrieval=3&paperTime=23`）：
     - `type`（研究领域）：`15` 数学、`27` 物理学与力学、`29` 航空航天科学、`16` 地球科学、`35` 生物学与生物工程、`39` 医学与医学工程、`8` 人工智能、`7` 计算机科学与技术（其他细分领域可在页面点“更多”选择）。
     - `retrieval`（会议检索）：`1` SSCI、`2` SCI、`3` EI、`4` CPCI、`5` CNKI、`6` A&HCI、`7` Scopus、`8` Inspec、`9` IEEE Xplore、`10` SCIE、`12` Google Scholar。
     - `time`（会议时间） / `paperTime`（截稿时间）：`21` 最近一周、`22` 最近一月、`23` 最近三月、`24` 最近半年、`25` 最近一年。
     - `continet`（会议地点，注意站点参数拼写）：`1` 亚洲、`2` 欧洲、`3` 北美洲、`4` 大洋洲、`5` 非洲。
   - 期刊列表页：`https://www.ais.cn/journal`（查 SCI/SSCI/ESCI 期刊时切换至此页）。
   - 从筛选结果中挑选最贴合方向的 **5–8 个初筛项**，逐一点开详情页（`/attendees/index/<id>`）核实：
     - 真实截稿时间与会议时间；
     - 出版商（如 IEEE / ACM / Springer）与往届检索稳定性；
     - 征稿主题（Call for Papers）是否覆盖用户方向；
     - 投稿模板类型（Word / LaTeX、单双栏）与页数要求。
2. **兜底：Web 搜索**（当当前环境无可用浏览器工具时）
   - 使用 `site:ais.cn` 组合关键词、年份与检索类别检索，并在候选表中明确标注“通过 Web 搜索获取，需在 `ais.cn` 页面或官网二次核对最新截稿日期”。

## 三、推荐输出与用户决策

1. 按 `assets/venue-candidates-template.md` 生成 `stage/0-venue/artifacts/venue-candidates.md`，给出 **3–5 个精选候选** 的横向对比表，并按“主题契合度 > 检索稳定性 > 时间充裕度 > 出版商/模板友好度”排序给出明确 Top 1–2 推荐理由与风险提示（如截稿过近、无往届记录、高版面费风险）。
2. 请用户确认最终选择（或调整筛选条件重新查一轮）。
3. 用户拍板后，运行 `scripts/set_venue.py` 写入 `stage/0-venue/artifacts/venue-decision.md` 并同步更新 `.paper-workflow.env` 与 `PAPER.md`：

```bash
python3 <SKILL_DIR>/scripts/set_venue.py "<project>" \
  --venue "<选定的会议或期刊全称>" \
  --type conference \
  --indexing "EI, Scopus, IEEE Xplore" \
  --deadline "2026-12-04" \
  --event-date "2026-12-18" \
  --publisher "IEEE" \
  --location "中国·广州市" \
  --field "人工智能" \
  --pages 6 \
  --url "https://www.ais.cn/..." \
  --format-hint "IEEE 双栏 Word 模板" \
  --reason "<选定核心理由>"
```

4. 执行 Stage 0 关卡检查并推进至 Stage 1（选题）：

```bash
python3 <SKILL_DIR>/scripts/gate_check.py "<project>" --stage 0
python3 <SKILL_DIR>/scripts/advance_stage.py "<project>" --stage 0 --decision PASS --reason "已确定目标会议/期刊与投稿约束"
```

## 风险提示（必须告知用户）

艾思科蓝属于第三方会务/投稿中介平台，适合做快速初筛和一站式查证；**在最终缴费或正式提交前，应提醒用户在会议/期刊官网与学校认可目录二次核实检索资质、最新截稿时间与版面费**。
