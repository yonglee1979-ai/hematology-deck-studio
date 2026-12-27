---
name: 03-visual-and-build
description: v4.0 全页立体视觉工程引擎：复用 scripts/v4_visual_engine.py 与 v4_pptx_core.py，实现 100% 立体 3D 配图、零灰框无缝透明抠图、3D 高光渐变图表与基因斜体原生 PPTX 构建。
---

# Phase 3：v4.0 全页立体视觉引擎与原生 PPTX 构建

## 1. 定制 3D 玻璃拟态医学插画 + 无缝透明抠图（`scripts/v4_visual_engine.py`）
- 并发调用 `image-generator` 为全册各核心模块定制 **6–10 张**风格统一的 3D 玻璃拟态立体插画（如干细胞移植护盾、跨膜受体二聚化、骨髓微环境、激酶分子锁钥、三药协同漩涡、GVL 免疫环、超敏 MRD 光学雷达、精准罗盘、阶梯拱门）。
- **出图铁律**：纯白棚拍背景（`#FFFFFF`）、四周留白、立体感强、明亮科研青 + 深海蓝 + 活力暖橙；严禁出现色号/像素/文字，必须声明 `ZERO text, ZERO letters, ZERO numbers, ZERO watermarks`。
- **无缝透明抠图**：统一调用 `scripts/v4_visual_engine.py` 中的 `seamless_alpha_matting()`（四角采样亮度 + 低饱和近白平滑透明 + 24px 边缘羽化 + 自动紧致裁切），彻底根除贴图灰框接缝。

## 2. 300-DPI 3D 高光渐变科研图表与原图高保真中文复刻
- 调用 `draw_3d_bar()` 与 3D 发光仪表环绘制疗效对比柱图、森林图、患病率谱图、KM 曲线及原文 Fig. 1 整合诊疗路径图。
- **防缺字框铁律**：Pillow 图表中的极小众 Unicode 上标（如 `⁻⁴`、`⁻⁵`）统一经 `sanitize_chart_text()` 转为清晰 `1x10^-4` / `5x10^-5`，杜绝 macOS 字体渲染 tofu 豆腐块。

## 3. 复用 `scripts/v4_pptx_core.py` 构建全原生可编辑 PPTX
- 全部形状统一调用 `kill_all_shadow()` 清零默认投影（`effectRef idx="0"`）。
- 全部文本框统一调用 `add_tb()`，原生支持 `**加粗**` 与 `*斜体*`（自动规范渲染 *NPM1*、*FLT3-ITD*、*DNMT3A* 等基因名斜体，绝不残留字面 `*`）。
- **100% 立体覆盖**：确保全册每一页均嵌入至少 1 项无缝 3D 插画和/或 300-DPI 3D 立体数据图表；全宽 Table 1/2 页在右上角搭配悬浮 3D 主题微徽章。
- **全页数据溯源**：每页调用 `add_notes()` 写入 `【数据溯源】`（尾页 `【总参考文献与数据溯源】`），完整记录页码、Table/Figure 编号与统计口径。

## 4. 沙盒安全 180-DPI 渲染移交终审
- 使用 `FONTCONFIG_FILE=/tmp/fonts.conf HOME=/tmp/lo_profile soffice --headless --convert-to pdf` + `pdftoppm -png -r 180` 导出全部高清 PNG 至 `output_decks/previews/`，交由 Phase 4 四重终审。
