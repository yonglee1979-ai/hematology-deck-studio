# 血液肿瘤医学文献 → 科研级 Graphical-Abstract 高定 PPT 工作台 v7.0（AGENTS.md）

> **v7.0 One-Shot PDF→Deck 黄金标准**。用户发送一篇血液肿瘤/临床医学 PDF 后，端到端全自动一次交付 **Nature Reviews / Apple Keynote 视觉级混合原生可编辑 PPTX + 180-DPI 逐页高清图 + 15 分钟定时演讲稿与 KOL 答辩预案 + 100% 数值防幻觉与像素质检报告**。

## 1. v7.0 六大核心设计铁律（经 `/grill-me` 锁定）
1. **全自动一站式交付（Zero-Pause One-Shot）**：用户发来 PDF 即可直接走完「证据提取 → 叙事大纲 → 视觉构建 → 双门禁质检 → 演讲伴随包」全流程，无需中途暂停审批；交付后按用户反馈精修单页。
2. **混合 Graphical-Abstract 视觉架构（杜绝纯白线框重复）**：
   - **视觉色彩体系**：深编辑藏青 `#0B1F3A`（封面、章节过渡页、重点聚焦卡、底部核心结论条）+ 柔雾浅底 `#F4F6FA`（消除纯白刺眼反光）+ 300-DPI 柔和环境投影白卡（`draw_soft_card`），配医学青 `#0097A7`/`#26D0CE` 与珊瑚橙 `#E86F33` 警示高光。
   - **原生可编辑 + 高定信息图混排**：标题、页签、核心结论条、原生医学表格（支持真上标 `10⁶`）、Speaker Notes 100% 原生可编辑 `Heiti SC`；核心分子机制图、环形仪表盘（`draw_ring_gauge`）、免疫天平、水平进度条与深色原生 3D 封面艺术采用 300-DPI 定制渲染。
3. **目标受众定位**：血液科临床专家与学术会议（ASH / EHA / 科室文献精读），保持深度机制严谨性、精确统计口径与临床转化视角。
4. **PDF 原图智能双轨策略**：复杂原文献 KM 曲线与多通路原图采用 `v5_pdf_fig_extract.py` 360-DPI 无损提取并叠加原生中文标注；核心疗效、安全性与平台对比采用 v7.0 环形仪表盘、森林图或分子示意图重绘。
5. **体裁自适应页数与视觉节奏**：随机对照试验（RCT）默认 **12–16 页**，深度综述/指南默认 **20–24 页**；每 **4–6 页**插入一页深编辑藏青 `#0B1F3A` 章节分隔页打破视觉疲劳；严禁相邻页面重复相同版式，表格页底部必须配 3 卡临床精华解读条杜绝大片留白空洞。
6. **默认全套打包交付**：每次同步产出 `.pptx` + 180-DPI `previews/slide-*.png` + 15 分钟 `speaker_script.md` & `defense_qa.md` + `v6_evidence_verifier.py --strict`（100% 溯源）与 `v5_pixel_qa.py`（P0=0, P1=0）报告。

## 2. 目录结构与 v7.0 工具链
- `scripts/v7_editorial_kit.py`：**v7.0 Nature-Reviews 视觉编辑内核**（`draw_soft_card`、`draw_ring_gauge`、`make_chapter_divider_bg`、`composite_dark_cover_art`、`draw_horizontal_bar_panel`、`add_editorial_header`、`add_takeaway_strip`、`add_dark_chapter_slide`、`add_styled_table`）。
- `scripts/v6_evidence_verifier.py`：**确定性数值防幻觉核查器**（扫描全部 `%`/`HR`/`P`/`n=` 与科学计数法，强制 100% 命中 `evidence.json`）。
- `scripts/v6_med_charts.py` / `scripts/v6_asset_library.py` / `scripts/v6_speaker_kit_gen.py`：300-DPI 血液学统计图、3D 资产库复用、定时演讲稿与 KOL 答辩预案生成器。
- `scripts/v5_pptx_core.py` / `scripts/v5_visual_engine.py` / `scripts/v5_pdf_fig_extract.py` / `scripts/v5_pixel_qa.py`：原生 DrawingML 排版、真上下标、360-DPI 原图无损提取与 180-DPI 混合像素终审。
- `.agents/skills/01..05/`：五阶段标准技能规范。

## 3. 绝不可逾越的红线
1. **严禁编造数据**：原文未报道一律明确标注“原文未单列 / 原文未报道”，严禁补全未报道亚组或假预测曲线。
2. **零线框平庸**：禁止连续套用单调三框白底模板；每页文字精炼（常规页 ≤ 300 字），关键结论直击要点。
3. **零中文 AI 生图水印**：AI 3D 插画仅作无字视觉主体（深色封面图优先直接生成 `#0B1F3A` 深底原生 3D 艺术），全部文字由 `Heiti SC` 精准排版。
