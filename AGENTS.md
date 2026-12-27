# 血液肿瘤医学文献 → 科研级高定立体图文 PPT 工作台 v5.0（AGENTS.md）

> 严格精炼。面向血液肿瘤与临床医学文献的高保真 **原生可编辑 PPTX + 汇报伴随包** 生产工作台。各阶段规范位于 `.agents/skills/01..05`，可复用工程内核与混合质检器位于 `scripts/`。

## 1. 目录结构
- `inbox_pdfs/`：原始医学文献 PDF（支持单篇精读或多篇指南/III 期临床横向综合）
- `scripts/`：v5.0 可复用工程内核（保留 v4 脚本向后兼容）
  - `v5_pptx_core.py`：4 套医学皮肤（`luminous-white` / `ash-keynote-dark` / `nejm-editorial-ivory` / `pharma-brand-custom`）、零阴影卡片/表格、`add_kpi_callout()` 大字 KPI 卡、`add_flow_node()`/`add_flow_connector()` 原生可编辑流程图、`add_native_bar_chart()` 原生 Excel 柱图、`add_tb()` 原生支持 `**加粗**`、`*基因斜体*` 与 `^原生上标^`
  - `v5_visual_engine.py`：真排版上下标引擎 `draw_rich_text()`（彻底根除 `⁻⁴`/`⁻⁵` 缺字豆腐块与 `10^-5` 丑陋 ASCII）、4 套主题配色同步、深浅背景自适应无缝透明抠图 `seamless_alpha_matting()`、3D 高光渐变柱图 `draw_3d_bar()`
  - `v5_pdf_fig_extract.py`：360-DPI PDF 原图无损提取器（`--inspect` 坐标网格定位 + `--crop` 无损裁剪 + 自动背景增白/透明与留白裁切），专用于原汁原味保留 NEJM/Lancet/Blood KM 曲线与森林图
  - `v5_pixel_qa.py`：混合 XML 几何/字形/溯源 + 180-DPI 像素级（留白率/边缘裁切/白页检测）+ 自动化 **PPTEval 三维评分** 质检器
- `work/`：中间产物
  - `work/<课题>_evidence.md` 与结构化 `work/<课题>_evidence.json`（单一数据源 Single Source of Truth）
  - `work/<课题>_outline.md` / `outline.json`、可复用 3D 资产库 `work/assets/library_3d/`、质检报告 `work/<课题>_qa_report.md`
  - Phase 5 汇报伴随包：`work/<课题>_speaker_script.md`（8/15/30 分钟定时逐字稿）与 `work/<课题>_defense_qa.md`（评审/KOL 尖锐问答预案）
- `output_decks/`：最终原生可编辑 `.pptx` 与 180-DPI 逐页渲染图 `previews/`

## 2. 五大硬验收门禁（v5.0 Verification Gates）
1. **单一数据源与 Story Spine 门禁**：Phase 1 输出 `evidence.md` + `evidence.json`（多篇文献用 `/swarm` 并行抽取）；Phase 2 基于 Story Spine 规划全册大纲与字数预算（封面 ≤80 字、数据页 ≤180 字、概念页 ≤240 字，善用 `add_kpi_callout()` 留白），确认后生成 3 页样片。
2. **数据真实性与全溯源门禁**：零编造数据、零样本量漂移、零口径缺失；原文未报道明确标注；每页 Speaker Notes 必须含 `【数据溯源】`（尾页含 `【总参考文献与数据溯源】`）。
3. **100% 立体视觉 + 原生可编辑混合门禁**：全册 100% 页面配备立体 3D 图像、300-DPI 3D 图表、360-DPI 无损 PDF 原图（配中文原生矢量标注）或原生可编辑 DrawingML 流程图/Excel 图表；严禁灰框接缝与默认阴影（`effectRef idx="0"`）。
4. **混合 XML + 180-DPI 像素级终审门禁**：必须通过 `python3 scripts/v5_pixel_qa.py <deck.pptx> <previews_dir>`（**P0 = 0**，像素留白率建议 ≥35%），叠加独立 Fresh-Eyes 零幻觉医学审计与逐页 180-DPI 目视复核，输出 PPTEval 三维评分。
5. **汇报伴随包交付门禁（按需启用 Phase 5）**：面向答辩、ASH/EHA/CSCO 学术演讲或药企医学科会，同步交付分时演讲稿与 KOL 问答防守矩阵。

## 3. v5.0 七大科学版式原语与四大医学主题
- **四大主题皮肤**：`luminous-white`（默认科研纯白，适合线上/线下学术报告）、`ash-keynote-dark`（深海海军蓝，适合大会主旨暗场投影）、`nejm-editorial-ivory`（暖象牙白期刊风，适合综述/指南精读）、`pharma-brand-custom`（品牌自定义色槽）。
- **七大版式原语**：`hero-3d-kpi`（封面 3D 雕塑+KPI）、`big-number-kpi`（大字 KPI 卡+呼吸留白）、`3d-split-stack`（42% 3D 玻璃拟态+轻盈卡片）、`chart-plus-3d`（3D/原生图表+3D 插画+洞察）、`pdf-fig-callout`（360-DPI PDF 原图+原生中文标注）、`full-table-badge`（全宽原生表格+3D 微徽章）、`native-flow-schema`（原生可编辑 DrawingML 临床诊疗流程图）。

## 4. 绝不可逾越的红线
1. **严禁编造数据**：原文未报道一律明确标注“原文未报道”，绝不臆测补全或画假预测曲线。
2. **全原生可编辑**：文本、表格、流程图、标注气泡均由 `scripts/v5_pptx_core.py` 原生 `Heiti SC` 生成，严禁 AI 生图模型渲染中文正文，零水印。
