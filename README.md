# Hematology Deck Studio v5.0

面向血液肿瘤与临床医学文献的高定科研级 **原生可编辑 PPTX + 汇报伴随包** 生产工作台（5 阶段 Agent Skills + v5.0 Python 视觉/排版/提取/像素质检引擎）。

## v5.0 六大维度全面升级
1. **留白与信息密度革命**：引入逐页字数预算与 `add_kpi_callout()` 大字 KPI 卡，像素级监控留白呼吸感（目标 ≥35%），向 NotebookLM 级视觉呼吸感看齐的同时保留 100% 医学严谨度。
2. **原生可编辑度跃升**：新增原生 Excel 柱图（`add_native_bar_chart()`）、原生 DrawingML 可编辑临床流程图（`add_flow_node()` / `add_flow_connector()`）以及 **360-DPI PDF 原图无损提取器**（`scripts/v5_pdf_fig_extract.py`），原汁原味保留 NEJM/Lancet/Blood KM 曲线与森林图并叠加原生中文标注。
3. **真排版上下标 + 四大医学皮肤**：`v5_visual_engine.py` 内置 `draw_rich_text()` 真上下标渲染（彻底根除 `⁻⁴`/`⁻⁵` 缺字豆腐块），`v5_pptx_core.py` 内置 `luminous-white` / `ash-keynote-dark` / `nejm-editorial-ivory` / `pharma-brand-custom` 四套一键切换主题及原生 `^上标^`、`*基因斜体*` 解析。
4. **混合 XML + 180-DPI 像素级质检器**：`scripts/v5_pixel_qa.py` 融合 PPTX XML 审计（越界、默认阴影、残留 Markdown、溯源备注、视觉覆盖）与 180-DPI 渲染图实时像素检测（留白率、右侧裁切接触、白页崩溃检测），自动输出 **PPTEval 三维评分**。
5. **结构化单一数据源 + 多篇 `/swarm` 综合**：支持 `evidence.json` 结构化证据契约、多文献并行对比抽取以及 `work/assets/library_3d/` 血液学 3D 资产跨项目复用。
6. **汇报伴随包（Phase 5）**：新增 `05-speaker-and-defense-kit`，一键生成 8/15/30 分钟定时演讲逐字稿与评审/KOL 尖锐问答防守预案。

## 目录结构
- `AGENTS.md`：总控契约、五大硬验收门禁与七大版式原语
- `.agents/skills/01-evidence-extract/`：Phase 1 零幻觉结构化证据提取（Markdown + `evidence.json` + 多文献 `/swarm`）
- `.agents/skills/02-outline-and-sample/`：Phase 2 Story Spine 大纲、字数预算、主题选型与 3 页风格样片
- `.agents/skills/03-visual-and-build/`：Phase 3 v5.0 多主题立体视觉、PDF 原图提取与原生 PPTX 构建
- `.agents/skills/04-qa-anti-hallucination/`：Phase 4 混合 XML + 180-DPI 像素级质检、Fresh-Eyes 审计与 PPTEval 终审
- `.agents/skills/05-speaker-and-defense-kit/`：Phase 5 定时演讲逐字稿与 KOL/评审答辩预案
- `scripts/`：v5.0 可复用工程内核（`v5_pptx_core.py`、`v5_visual_engine.py`、`v5_pdf_fig_extract.py`、`v5_pixel_qa.py`）与 v4 兼容脚本

## 快速使用（质检与原图提取）
```bash
# 1. 定位 PDF 第 4 页原图坐标（生成 0.0-1.0 网格图）
python3 scripts/v5_pdf_fig_extract.py inbox_pdfs/paper.pdf --page 4 --inspect --out work/page4_grid.png

# 2. 按坐标 360-DPI 无损提取并自动增白裁边
python3 scripts/v5_pdf_fig_extract.py inbox_pdfs/paper.pdf --page 4 --crop 0.06,0.12,0.94,0.52 --out work/assets/fig1_km.png

# 3. 混合 XML + 180-DPI 像素级质检与 PPTEval 评分
python3 scripts/v5_pixel_qa.py output_decks/YourDeck.pptx output_decks/previews/ --json-out work/qa_metrics.json
```
