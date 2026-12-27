---
name: 04-qa-anti-hallucination
description: v4.0 四重闭环终审：程序化几何/阴影/溯源 Linter + 独立 Fresh-Eyes 医学零幻觉审计 + 180-DPI 逐页目视检查 + PPTEval 三维量化评分。
---

# Phase 4：v4.0 四重质量门禁与 PPTEval 终审

## 1. 程序化几何、字形与溯源预检（<1 秒自动拦截）
在渲染前或渲染同步运行：
```bash
python3 scripts/v4_geometry_audit.py output_decks/<YourDeck>.pptx
```
强制要求 **P0 = 0、P1 = 0（VERDICT: PASS）**，自动拦截：
- 演讲者备注缺失 `【数据溯源】` / `【总参考文献与数据溯源】`
- 任何形状超出 `13.333" × 7.5"` 幻灯片边界
- 任何 AutoShape 残留 PPT 默认阴影（`effectRef != 0`）
- 任何未解析的 Markdown 符号（`**` 或 `*gene*`）
- 任何页面缺失非背景立体视觉资产（保障 100% 视觉覆盖）

## 2. 独立 Fresh-Eyes 医学数据与零幻觉审计（必启只读子代理）
对照 `work/<课题>_evidence.md` 逐页核查：
- 样本量、中位值、HR、95% CI、P 值、分子/分母与国家/中心名单全篇 100% 守恒；
- 原文未报道或原文印刷遗漏项如实披露，绝不编造；利益冲突与资助声明完整准确。

## 3. 180-DPI 逐页目视复核
按批读取全部 `output_decks/previews/slide-*.png`：
- 核查汉字笔画清晰锐利、无缺字 tofu 框、无单字折行碰撞、无英文词拆行；
- 核查全部 3D 插画无缝悬浮无灰框、无文字与图表/边框重叠；
- 发现任何视觉瑕疵立即修复、重建并定点重渲复核。

## 4. PPTEval 三维量化评分（写入 `work/<课题>_qa_report.md`）
参照 `PPTAgent (PPTEval)` 评估框架，在最终质检报告中给出三维评估：
- **Content（医学严谨与可溯源，/10）**：零幻觉、统计口径完整、全页 Speaker Notes 溯源
- **Design（立体视觉与版式美学，/10）**：100% 立体图像覆盖、零灰框、零阴影、汉字锐利、留白协调
- **Coherence（学术叙事连贯性，/10）**：Story Spine 清晰、Action Titles 递进有力、图表与结论一一呼应
