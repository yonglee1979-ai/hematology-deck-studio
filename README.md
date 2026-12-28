# Hematology Deck Studio v7.0

面向血液肿瘤与临床医学文献的 **One-Shot PDF → Nature Reviews Graphical-Abstract 科研级 PPTX + 汇报伴随包** 工程工作台。

## v7.0 视觉与工作流代际跃升
1. **v7.0 Nature-Reviews 混合视觉内核 (`scripts/v7_editorial_kit.py`)**：
   - **深编辑藏青 `#0B1F3A` + 柔雾浅底 `#F4F6FA` + 环境投影白卡**，彻底告别纯白刺眼线框与重复三框布局。
   - 内置 **300-DPI 环形进度仪表盘 (`draw_ring_gauge`)**、**分子跨膜示意图**、**免疫天平**、**深色章节过渡页 (`add_dark_chapter_slide`)** 与 **带真上标 (`10⁶`) 的原生医学表格 (`add_styled_table`)**。
   - **深色原生 3D 封面融合 (`composite_dark_cover_art`)**：封面 3D 生物发光艺术直接在深藏青底色生成并左缘渐变融合，杜绝白底抠图灰边。
2. **One-Shot 全自动交付协议**：用户发送医学 PDF 即可一步到位交付全套资产：
   - 原生可编辑 `.pptx`（RCT 12–16 页 / 综述指南 20–24 页，每 4–6 页穿插深色章节分隔页）
   - 180-DPI 全页高清预览 PNG (`output_decks/previews/`)
   - 15 分钟 `MM:SS` 定时逐字演讲稿 + KOL 答辩防守预案 (`work/*_speaker_script.md`, `*_defense_qa.md`)
   - 100% 确定性数值防幻觉核查 (`v6_evidence_verifier.py --strict`) + 180-DPI 像素质检报告 (`v5_pixel_qa.py`, P0=0, P1=0)
3. **PDF 原图智能双轨**：复杂原文献 Fig 经 `v5_pdf_fig_extract.py` 360-DPI 无损提取并叠加原生中文批注；核心注册试验与机制演化采用 v7.0 图形摘要重绘。

## 快速 CLI 工作流
```bash
# 1. 确定性数值防幻觉交叉核查（要求 100% Grounded PASS）
python3 scripts/v6_evidence_verifier.py output_decks/MyDeck_v7.pptx --evidence work/evidence.json --strict

# 2. 沙盒安全 180-DPI 渲染
FONTCONFIG_FILE=/tmp/fonts.conf HOME=/tmp/lo_profile soffice --headless --convert-to pdf output_decks/MyDeck_v7.pptx --outdir output_decks/
pdftoppm -png -r 180 output_decks/MyDeck_v7.pdf output_decks/previews/slide

# 3. 混合 XML + 180-DPI 像素级质检与 PPTEval 三维评分（要求 P0=0, P1=0）
python3 scripts/v5_pixel_qa.py output_decks/MyDeck_v7.pptx output_decks/previews/

# 4. 一键生成 15 分钟定时演讲稿与 KOL 答辩预案
python3 scripts/v6_speaker_kit_gen.py output_decks/MyDeck_v7.pptx --evidence work/evidence.json --minutes 15 --out-prefix work/MyDeck_v7
```
