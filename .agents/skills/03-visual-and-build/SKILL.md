---
name: 03-visual-and-build
description: v6.0 Evidence-as-Code 声明式编译与血液学立体视觉构建引擎：集成 v6_deck_compiler.py、v6_med_charts.py、v6_asset_library.py、v5_pdf_fig_extract.py 与 v5_pptx_core.py。
---

# Phase 3：v6.0 声明式编译与全页立体视觉构建

## 1. 优先复用 3D 医学资产库（`scripts/v6_asset_library.py`）
- 生成新插画前先检索 `work/assets/library_3d/`：
  `python3 scripts/v6_asset_library.py search <关键词>`
- 缺失主题时并发调用 `image-generator` 生成纯白棚拍无字 3D 玻璃拟态插画（`ZERO text, ZERO letters, ZERO numbers, ZERO watermarks`），并立即经 `v6_asset_library.py register <img.png> --id <id> --tags <tags> --matte` 自动透明抠图入库复用。

## 2. 血液学专业统计图工厂（`scripts/v6_med_charts.py`）+ 360-DPI PDF 原图无损提取
- **原生血液学科研图**（支持在 `deck_spec.json` 的 `chart_spec` 中直接声明自动渲染）：
  - `forest`：亚组 HR + 95% CI 森林图（自动绘制 `HR=1.0` 虚线、菱形总效应量与获益方向箭头）
  - `km`：阶梯状 Kaplan-Meier 生存曲线（支持删失刻度 `+`、HR/P 统计插框与对齐的 `No. at Risk` 风险人数表）
  - `response_stacked`：血液学缓解深度堆叠柱图（CR / CRi / PR + 顶部 ORR 总览）
  - `grouped_3d_bars`：多臂 3D 高光渐变对比柱图
- **高保真 PDF 原图提取**：对 NEJM/Lancet/Blood 原文献复杂图，先用 `v5_pdf_fig_extract.py --inspect` 定位网格，再用 `--crop` 360-DPI 无损提取并配 `pdf-fig-callout` 原生中文标注。

## 3. 声明式编译（优先 `v6_deck_compiler.py`）或深度定制（`v5_pptx_core.py`）
- **标准/快速全量构建**：编写 `work/<课题>_deck_spec.json`，文本与 KPI 通过 `{{E01.value}}` 绑定 `work/<课题>_evidence.json`，一键运行：
  `python3 scripts/v6_deck_compiler.py work/<课题>_deck_spec.json --evidence work/<课题>_evidence.json --out output_decks/<Deck>.pptx`
  自动完成 7 大版式渲染、4 主题配色同步、内联科研图生成与全页 `【数据溯源】` 备注装配。
- **超复杂定制页**：直接调用 `v5_pptx_core.py`（`add_kpi_callout` / `add_flow_node` / `add_flow_connector` / `add_native_bar_chart` / `add_tb` 原生 `**加粗**`、`*基因斜体*`、`^原生上标^`）与 `v5_visual_engine.draw_rich_text()`。

## 4. 沙盒安全 180-DPI 渲染移交终审
- 使用 `FONTCONFIG_FILE=/tmp/fonts.conf HOME=/tmp/lo_profile soffice --headless --convert-to pdf` + `pdftoppm -png -r 180` 导出全套 PNG 至 `output_decks/previews/`，移交 Phase 4。
