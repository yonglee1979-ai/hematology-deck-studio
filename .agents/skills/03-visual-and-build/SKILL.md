---
name: 03-visual-and-build
description: v7.0 Nature-Reviews 混合图形摘要构建引擎：集成 v7_editorial_kit.py、300-DPI 定制分子/仪表盘信息图、360-DPI 原文献图智能双轨与 100% 原生可编辑排版。
---

# Phase 3：v7.0 Graphical-Abstract 混合构建引擎

## 1. 视觉规范（Nature Reviews × Apple Keynote）
- **画布体系**：常规内容页使用柔雾浅底 `#F4F6FA`（`MIST_BG`）+ 300-DPI 环境投影白卡（`draw_soft_card`）；封面、章节分隔页、重点聚焦卡与底部核心结论条采用深编辑藏青 `#0B1F3A`（`NAVY_DEEP`）。
- **双轨视觉策略**：
  - **原图无损轨**：复杂原文献 Fig 经 `v5_pdf_fig_extract.py` 以 360 DPI 提取，置于柔和阴影白卡内并叠加原生中文要点批注。
  - **图形摘要重绘轨**：分子机制（脂质双层 + 受体模块）、里程碑试验对比（`draw_ring_gauge` 环形仪表盘）、免疫平衡天平、水平进度条、象限对比全部使用 `v7_editorial_kit.py` 以 300 DPI 定制绘制。
  - **3D 资产复用轨**：优先复用 `work/assets/library_3d/` 玻璃拟态透明 3D 医学插画；深色封面图优先直接生成 `#0B1F3A` 深底原生 3D 艺术并经 `composite_dark_cover_art()` 平滑融合。

## 2. 100% 原生可编辑关键元素
- 页眉标签、结论先行主标题、页码徽章、底部深色核心结论条（`add_takeaway_strip`）、原生医学表格（`add_styled_table`，支持 `^sup^` 真上标与 `*italic*` 基因斜体）及每页 `【数据溯源】` Speaker Notes 全部以原生 `Heiti SC` 写入 PPTX。

## 3. 沙盒安全 180-DPI 导出
```bash
FONTCONFIG_FILE=/tmp/fonts.conf HOME=/tmp/lo_profile soffice --headless --convert-to pdf output_decks/<Deck>.pptx --outdir output_decks/
pdftoppm -png -r 180 output_decks/<Deck>.pdf output_decks/previews/slide
```
