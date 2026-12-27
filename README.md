# Hematology Deck Studio v4.0

面向血液肿瘤与临床医学文献的高定科研级 **原生可编辑 PPTX** 制作工作台（Agent Skill + 可复用 Python 工程内核 + 自动化几何/溯源质检器）。

## v4.0 核心升级亮点（融合 GitHub 高星 PPT 技能最佳实践）
- **100% 全页立体视觉覆盖**：每页均配备无缝透明 3D 玻璃拟态医学插画（`seamless_alpha_matting()`，零灰框接缝）和/或 300-DPI 3D 高光渐变数据图表。
- **六大科学版式原语 + Story Spine**：吸收 `siril9/presentation-skill`、`Gabberflast/academic-pptx-skill` 与 `mblode/agent-skills` 范式，固化 `hero-3d-kpi`、`3d-split-stack`、`chart-plus-3d`、`dual-chart-rail`、`full-table-badge`、`schema-plus-callouts` 六大布局原语与结论先行单行标题（Action Titles）。
- **可复用 Python 工程内核 (`scripts/`)**：
  - `scripts/v4_pptx_core.py`：零默认阴影、原生 `Heiti SC` CJK 字体绑定、原生 `**加粗**` + `*斜体*`（基因名规范斜体）解析。
  - `scripts/v4_visual_engine.py`：无缝透明抠图、3D 高光渐变柱图、防缺字框上标清洗。
  - `scripts/v4_geometry_audit.py`：1 秒自动审计越界、默认阴影、残留 Markdown、视觉覆盖与演讲者备注溯源。
- **四重终审 + PPTEval 三维评分**：程序化 Linter + 独立 Fresh-Eyes 零幻觉医学审计 + 180-DPI 逐页视觉复核 + `PPTAgent (PPTEval)` Content/Design/Coherence 量化评估。

## 目录结构
- `AGENTS.md`：总控契约与四大硬验收门禁
- `.agents/skills/01-evidence-extract/`：Phase 1 零幻觉结构化证据提取
- `.agents/skills/02-outline-and-sample/`：Phase 2 Story Spine 大纲与 3 页风格样片
- `.agents/skills/03-visual-and-build/`：Phase 3 v4.0 全页立体视觉引擎与原生 PPTX 构建
- `.agents/skills/04-qa-anti-hallucination/`：Phase 4 四重质量门禁与 PPTEval 终审
- `scripts/`：v4.0 可复用视觉引擎、PPTX 内核与自动化几何/溯源审计脚本
