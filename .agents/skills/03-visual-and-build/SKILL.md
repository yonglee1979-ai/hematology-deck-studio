---
name: 03-visual-and-build
description: v5.0 多主题全页立体视觉与原生混合构建引擎：集成 v5_pptx_core.py、v5_visual_engine.py（真上下标）、v5_pdf_fig_extract.py（360-DPI PDF 原图提取）与 3D 资产库复用。
---

# Phase 3：v5.0 立体视觉引擎与原生 PPTX 构建

## 1. 3D 玻璃拟态资产库复用 + 定制生成（`scripts/v5_visual_engine.py`）
- 优先检索 `work/assets/library_3d/` 复用同主题高质量血液学 3D 玻璃拟态资产；缺失主题时并发调用 `image-generator` 补齐（每册 6–10 张，风格统一）。
- **出图铁律**：纯白棚拍背景（暗场主题亦可用纯白底出图后经 `seamless_alpha_matting(..., dark_mode=True)` 扣出透明悬浮），四周留白，严禁任何文字/数字/色号/水印（`ZERO text, ZERO letters, ZERO numbers, ZERO watermarks`）。
- **无缝透明抠图**：统一调用 `v5_visual_engine.seamless_alpha_matting()`，根除灰框接缝。

## 2. 360-DPI PDF 原图无损提取（`scripts/v5_pdf_fig_extract.py`）
- 对于原文献高价值 **Kaplan-Meier 生存曲线、森林图、CONSORT 图或原始 Fig. 1**：
  1. 运行 `python3 scripts/v5_pdf_fig_extract.py <paper.pdf> --page N --inspect --out work/pageN_grid.png` 读取 0.0–1.0 坐标网格；
  2. 运行 `python3 scripts/v5_pdf_fig_extract.py <paper.pdf> --page N --crop x0,y0,x1,y1 --out work/assets/fig_km.png` 以 360 DPI 无损提取并自动背景增白/裁边；
  3. 嵌入 PPT 后使用 `v5_pptx_core.py` 在原图旁叠加**原生可编辑中文矢量标注与 KPI 洞察卡**，兼顾原图绝对保真与中文一键编辑。

## 3. 真排版上下标图表 + 原生混合可编辑组件
- **Pillow 300-DPI 3D 图表**：所有含科学计数法/上标/下标的文本（如 `5×10⁻⁵`、`10^−4`、`CO_2`、`m^2`）必须调用 `v5_visual_engine.draw_rich_text()` 渲染**真上下标**（缩小字号 + 精准基线抬升/下沉），彻底杜绝缺字 tofu 框与丑陋 ASCII `10^-5`。
- **原生 Excel 可编辑柱图**：标准组间对比柱图优先调用 `v5_pptx_core.add_native_bar_chart()`，让用户可在 PowerPoint 内直接双击修改数据。
- **原生可编辑临床流程图**：诊疗路径/分层决策树优先调用 `v5_pptx_core.add_flow_node()` 与 `add_flow_connector()` 生成原生 DrawingML 节点与连接箭头。

## 4. 复用 `scripts/v5_pptx_core.py` 构建全原生 PPTX
- 调用 `get_theme(theme_name)` 一键切换 4 套医学皮肤（`luminous-white` / `ash-keynote-dark` / `nejm-editorial-ivory` / `pharma-brand-custom`）。
- 全部文本框统一调用 `add_tb()`，原生支持 `**加粗**`、`*基因斜体*`（如 *NPM1*、*FLT3-ITD*）及 `^原生上标^`（如 `10^-5^` 自动转为 PowerPoint 原生 `baseline="30000"` 上标）。
- 全部关键指标页善用 `add_kpi_callout()` 构建大字 KPI 卡，严控字数预算与留白呼吸感。
- 全部形状默认清零投影（`effectRef idx="0"`），100% 页面均含非背景立体视觉/图表/原图/流程图，每页 `add_notes()` 必须写入 `【数据溯源】`。

## 5. 沙盒安全 180-DPI 渲染移交终审
- 使用 `FONTCONFIG_FILE=/tmp/fonts.conf HOME=/tmp/lo_profile soffice --headless --convert-to pdf` + `pdftoppm -png -r 180` 导出全套 PNG 至 `output_decks/previews/`，移交 Phase 4。
