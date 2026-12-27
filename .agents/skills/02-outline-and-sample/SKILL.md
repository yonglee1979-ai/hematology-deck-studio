---
name: 02-outline-and-sample
description: v5.0 Story Spine 大纲规划：结合四大医学主题、七大科学版式原语、逐页字数预算（Big-Number KPI 呼吸感）与 3 页风格样片门禁。
---

# Phase 2：v5.0 叙事脊梁大纲（门禁 1）与 3 页样片（门禁 2）

## 门禁 1：完整 x 页大纲（写入 `work/<课题>_outline.md`）
先确定全册 **主题皮肤**（`luminous-white` / `ash-keynote-dark` / `nejm-editorial-ivory` / `pharma-brand-custom`），再按 **Story Spine 叙事主线**（痛点/生物学 → 既往标准 → 突破性临床实证 → 安全性与管理 → 标志物/MRD → 展望与披露）逐页规划以下 **7 项要素**：
1. **页码与版式原语**：从 v5.0 七大原语中择一标注：
   - `hero-3d-kpi`（封面 3D 雕塑 + 3 项核心 KPI）
   - `big-number-kpi`（大字 KPI 卡片 + 高留白呼吸页）
   - `3d-split-stack`（42% 无缝 3D 玻璃拟态插画 + 2–3 张轻盈卡片）
   - `chart-plus-3d`（300-DPI 3D/原生图表 + 3D 主题插画 + 临床洞察）
   - `pdf-fig-callout`（360-DPI PDF 原图无损提取 + 原生中文矢量标注）
   - `full-table-badge`（全宽原生医学表格 + 右上悬浮 3D 微徽章）
   - `native-flow-schema`（原生可编辑 DrawingML 临床诊疗流程图）
2. **结论先行标题（Action Title）**：单行凝练（≤28 汉字），直接陈述该页学术结论。
3. **字数预算控制（留白革命）**：
   - 封面页 ≤ 80 字；核心数据/KPI 页 ≤ 180 字；机制/概念页 ≤ 240 字；全宽汇总表页 ≤ 520 字（硬上限 650 字）。
   - 优先使用 `add_kpi_callout()` 提取关键数字，避免大段密集正文，保障 180-DPI 像素留白率 ≥ 35%。
4. **证据锚点 ID**：绑定 `evidence.json` 中的 `id` 及原文页码/Table/Figure 编号。
5. **立体视觉组件**：指定该页复用的 `work/assets/library_3d/` 资产或新建 3D 插画、300-DPI 图表、原生 Excel 图表、DrawingML 流程图或 360-DPI PDF 原图。
6. **讲解要点**：写入 PPT Speaker Notes 的口头逻辑与统计口径提示。
7. **预期汇报时长分配**：标注该页建议讲授秒数（供 Phase 5 生成定时逐字稿）。

> ⛔ **BLOCKING**：大纲完成后按需确认（若用户已直接下达全量生成指令则自动推进）。

## 门禁 2：3 页核心风格样片
生成并渲染 3 页代表性样片（`hero-3d-kpi` + `big-number-kpi`/`3d-split-stack` + `chart-plus-3d`/`pdf-fig-callout`），确认所选主题皮肤、留白呼吸感、真上下标排版与零灰框 3D 视觉后进入 Phase 3。
