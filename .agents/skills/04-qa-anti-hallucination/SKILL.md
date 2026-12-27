---
name: 04-qa-anti-hallucination
description: v5.0 四重闭环终审：混合 XML + 180-DPI 像素级质检器（v5_pixel_qa.py）+ 独立 Fresh-Eyes 零幻觉医学审计 + 逐页目视复核 + PPTEval 三维量化评分。
---

# Phase 4：v5.0 混合 XML + 像素级终审门禁

## 1. 混合 XML + 180-DPI 像素级自动化质检（必跑）
渲染 180-DPI PNG 后立即运行：
```bash
python3 scripts/v5_pixel_qa.py output_decks/<YourDeck>.pptx output_decks/previews/ --json-out work/<课题>_qa_metrics.json
```
强制要求 **VERDICT: PASS（P0 = 0）**，并核查全部 P1 警告：
- **XML 几何与字形层**：越界（`>13.333"×7.5"`）、默认阴影（`effectRef != 0`）、残留未解析 Markdown（`**`/`*gene*`）、缺失 `【数据溯源】` 备注、纯文字无图页、单页超字数上限（`>650` 字）。
- **180-DPI 像素层**：白页/渲染崩溃检测（`≥98.5%` 纯背景）、视觉留白率统计（单页 `<22%` 触发拥挤告警，全册建议均值 `≥35%`）、右侧 4px 边缘文字裁切风险检测。
- **自动化 PPTEval 三维初评**：自动输出 `Content / Design / Coherence / Overall`（5.0 分制）。

## 2. 独立 Fresh-Eyes 医学数据与零幻觉审计（必启只读子代理）
对照 `work/<课题>_evidence.md` / `evidence.json` 逐页核查：
- 样本量、中位值、HR、95% CI、P 值、分子/分母与试验亚组全篇 100% 守恒；
- 原文未报道或漏印项如实披露，绝不编造；利益冲突与资助声明完整准确。

## 3. 180-DPI 逐页目视复核
按批读取全部 `output_decks/previews/slide-*.png`：
- 核查汉字笔画清晰锐利、真上下标渲染优雅（零 tofu 豆腐块）、无英文单词异常拆行；
- 核查 3D 插画无缝悬浮无灰框、360-DPI 提取的 PDF 原图清晰锐利、原生流程图连接精准无重叠；
- 发现任何 P0/P1 缺陷立即定点修复、重建、重渲并重跑 `v5_pixel_qa.py` 直至 PASS。

## 4. 终审报告持久化（写入 `work/<课题>_qa_report.md`）
整合 `v5_pixel_qa.py` 指标、Fresh-Eyes 审计结论与人工目视复核意见，输出完整 **PPTEval 三维评分**（Content / Design / Coherence），终审通过后交付 `.pptx`（并按需推进 Phase 5 汇报伴随包）。
