# 血液肿瘤医学文献 → 科研级高定立体图文 PPT 工作台 v6.0（AGENTS.md）

> 严格精炼。面向血液肿瘤与临床医学文献的 **Evidence-as-Code 声明式原生可编辑 PPTX + 汇报伴随包** 工程工作台。五阶段技能规范位于 `.agents/skills/01..05`，全套可复用 Python 引擎与质检工具位于 `scripts/`。

## 1. 目录结构与 v6.0 核心工具链
- `inbox_pdfs/`：原始医学文献 PDF（支持单篇精读或多篇指南/III 期临床 `/swarm` 横向综合）
- `scripts/`：v6.0 全链路工程引擎（完整兼容 v5/v4 内核）
  - **声明式编译器**：`v6_deck_compiler.py` — 读取 `deck_spec.json` + `evidence.json`，自动完成 `{{E01.value}}` 证据变量插值、自动拼装每页 `【数据溯源】` 备注，一键编译 7 大科学版式与 4 套医学皮肤
  - **血液学统计图工厂**：`v6_med_charts.py` — 一键生成 300-DPI 主题同步 **亚组森林图**（`draw_forest_plot`）、**带风险表 KM 生存曲线**（`draw_km_curve`）、**血液学堆叠缓解率图**（`draw_response_stacked`）与 **多臂 3D 高光柱图**（`draw_grouped_3d_bars`）
  - **数值防幻觉核查器**：`v6_evidence_verifier.py` — 程序化提取幻灯内全部 `%` / `HR` / `P值` / `n=` / 科学计数法并与 `evidence.json`/`evidence.md` 交叉比对，自动拦截 `[UNGROUNDED_NUM]`
  - **3D 资产库管理器**：`v6_asset_library.py` — 索引并复用 `work/assets/library_3d/` 玻璃拟态立体医学插画（`register` / `search` / `list`）
  - **定时演讲伴随包生成器**：`v6_speaker_kit_gen.py` — 自动按页面复杂度分配 8/15/30 分钟 `MM:SS–MM:SS` 演讲稿与带证据速查表的 KOL 答辩预案
  - **底层视觉与质检内核**：`v5_pptx_core.py`（4 主题+原生流程/柱图/真上标）、`v5_visual_engine.py`（Pillow 真上下标 `draw_rich_text` + 无缝透明抠图）、`v5_pdf_fig_extract.py`（360-DPI PDF 原图无损提取）、`v5_pixel_qa.py`（混合 XML + 180-DPI 像素留白/裁切 + PPTEval 三维评分）
- `work/`：单一数据源 `evidence.json`/`evidence.md`、声明式规格 `deck_spec.json`、3D 资产库 `assets/library_3d/`、质检报告 `qa_report.md`、演讲稿 `speaker_script.md` 与答辩预案 `defense_qa.md`
- `output_decks/`：最终原生可编辑 `.pptx` 与 180-DPI 逐页渲染图 `previews/`

## 2. 五大硬验收门禁（v6.0 Verification Gates）
1. **Evidence-as-Code 与 Story Spine 门禁**：Phase 1 输出结构化 `evidence.json` + `evidence.md`；Phase 2 确定 4 选 1 医学皮肤、7 大科学版式原语与逐页字数预算（封面 ≤80 字、数据页 ≤180 字、概念页 ≤240 字，善用 `big-number-kpi` 保障 ≥35% 像素留白）。
2. **数据零幻觉双重门禁**：先通过 `v6_deck_compiler.py` 的 `{{evidence_id.field}}` 声明式绑定避免手工抄数漂移，再通过 `python3 scripts/v6_evidence_verifier.py <deck.pptx> --evidence <evidence.json>` 实现 **100% 临床数值溯源覆盖** + 独立 Fresh-Eyes 审计；每页 Speaker Notes 必含 `【数据溯源】`。
3. **100% 立体视觉 + 原生可编辑混合门禁**：全册 100% 页面均配备复用/定制无缝 3D 玻璃拟态插画、`v6_med_charts.py` 血液学专业图、360-DPI 无损 PDF 原图或原生 DrawingML 流程图/Excel 图表；严禁灰框接缝与默认阴影（`effectRef idx="0"`）。
4. **混合 XML + 180-DPI 像素级终审门禁**：必须通过 `python3 scripts/v5_pixel_qa.py <deck.pptx> <previews_dir>`（**P0 = 0**，像素留白率建议 ≥35%），叠加逐页 180-DPI 目视复核与 PPTEval 三维评分。
5. **汇报伴随包一键交付门禁（Phase 5）**：运行 `v6_speaker_kit_gen.py` 自动产出定时逐字稿与 KOL 问答防守预案，并按场景精修。

## 3. 绝不可逾越的红线
1. **严禁编造数据**：原文未报道一律明确标注“原文未报道”，绝不臆测补全或画假预测曲线。
2. **全原生可编辑**：文本、表格、流程图、标注气泡均由 `v5_pptx_core.py` / `v6_deck_compiler.py` 原生 `Heiti SC` 生成，严禁 AI 生图模型渲染中文正文，零水印。
