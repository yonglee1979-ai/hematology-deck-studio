# 血液肿瘤医学文献 → 科研级高定立体图文 PPT 工作台 v4.0（AGENTS.md）

> 严格精炼。吸收 GitHub 高星技能（`siril9/presentation-skill`、`Gabberflast/academic-pptx-skill`、`icip-cas/PPTAgent`、`mblode/agent-skills`、`hugohe3/ppt-master`、`anthropics/skills/pptx`）最佳实践并融合血液学医学零幻觉铁律。各阶段细节拆在 `.agents/skills/`，可复用 Python 内核与自动化质检器位于 `scripts/`。

## 1. 目录结构
- `inbox_pdfs/`：原始医学文献 PDF（血液恶性肿瘤、III 期临床、指南共识等）
- `scripts/`：v4.0 可复用工程内核
  - `v4_pptx_core.py`：零阴影原生 DrawingML 卡片/表格、`Heiti SC` CJK 绑定、原生 `**加粗**` 与 `*斜体*`（基因符号如 *NPM1*、*FLT3-ITD*）解析
  - `v4_visual_engine.py`：四角采样无缝透明抠图（`seamless_alpha_matting`）、3D 高光渐变柱图（`draw_3d_bar`）、防缺字框上标清洗（`sanitize_chart_text`）
  - `v4_geometry_audit.py`：自动化几何越界 / 默认阴影 / 残留 Markdown / 100% 立体配图覆盖 / 演讲者备注溯源门禁 Linter
- `work/`：中间产物（权威证据表 `evidence.md`、大纲 `outline.md`、3D 插画与图表 `assets/`、终审报告 `qa_report.md`）
- `output_decks/`：最终原生可编辑 `.pptx` 与 180-DPI 逐页渲染图 `previews/`

## 2. 四大硬验收门禁（Verification Gates）
1. **叙事脊梁与两步确认门禁（Story Spine + Action Titles）**：先确认完整 `x` 页大纲（明确叙事主线、结论先行单行标题、6 大科学版式原语、证据锚点、立体配图/图表规划与讲解要点），再确认 3 页风格样片，通过后再全量生成。
2. **数据真实性与全溯源门禁**：`qa_report.md` 中“编造数据/样本量漂移/口径缺失”必须为 **0 项**；所有数据交代**定义、来源、时间范围、分子/分母或统计口径**；原文未报道或漏印项明确标注，严禁臆补；每页 Speaker Notes 必须含 `【数据溯源】`（尾页含 `【总参考文献与数据溯源】`）。
3. **100% 全页立体视觉与无缝 3D 美学门禁**：**全册 100% 页面均须配备立体 3D 图像或 3D 立体数据视觉辅助（零纯文字页）**；纯白微肌理母版 + XML 清零默认阴影（`effectRef idx="0"`）+ 无缝透明 3D 玻璃拟态无字插画（**零灰框接缝**）+ 300-DPI 3D 高光渐变图表 + 精准中文复刻原文献核心图（如 Fig. 1 路径图、森林图、KM 曲线）。
4. **程序化审计 + 180-DPI 视觉与 PPTEval 三维终审门禁**：先过 `python3 scripts/v4_geometry_audit.py <deck.pptx>`（0 P0 / 0 P1），再逐页目视复核 180-DPI 渲染图确保汉字锐利无缺字框/无重叠，最后按 **PPTEval 三维（Content / Design / Coherence）** 输出终审报告。

## 3. v4.0 六大科学版式原语（Scientific Layout Primitives）
| 版式原语 | 适用页型 | 立体视觉配置 |
|---|---|---|
| `hero-3d-kpi` | 封面页 | 右侧大型无缝 3D 主题雕塑 + 左侧 3 项核心 KPI 胶囊条 |
| `3d-split-stack` | 机制/痛点/战略/综述页 | 左或右 42% 无缝 3D 玻璃拟态插画 + 对侧 3–4 张轻盈无框卡片 |
| `chart-plus-3d` | 核心临床试验数据页 | 左侧 300-DPI 3D 高光渐变图表/森林图 + 右上 3D 主题插画 + 右下临床洞察卡 |
| `dual-chart-rail` | 复合终点/多队列对比页 | 双联 300-DPI 立体渐变图表 + 右侧紧凑 3D 雕塑与要点栏 |
| `full-table-badge` | 完整 Table 1/2 汇总页 | 全宽原生可编辑医学表格 + 右上角悬浮 3D 主题微徽章 |
| `schema-plus-callouts` | 临床诊疗路径/Fig. 1 页 | 高清中文立体化复刻临床路径图 + 右侧 3D 路标雕塑与探索分支标注 |

## 4. 绝不可逾越的红线
1. **严禁编造数据**：原文未报道一律明确标注“原文未报道”，绝不臆测补全或画假预测曲线。
2. **全原生可编辑**：文本、表格、标题、洞察条均由 `scripts/v4_pptx_core.py` 原生 `Heiti SC` 生成，严禁 AI 生图模型渲染中文正文，零水印。
