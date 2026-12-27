---
name: 04-qa-anti-hallucination
description: v6.0 五重闭环终审：确定性数值防幻觉核查（v6_evidence_verifier.py）+ 混合 XML/180-DPI 像素质检（v5_pixel_qa.py）+ 独立 Fresh-Eyes 审计 + 逐页目视复核 + PPTEval 三维评分。
---

# Phase 4：v6.0 数值防幻觉 + 混合 XML/像素级终审门禁

## 1. 确定性数值防幻觉交叉核查（v6.0 新增必跑）
```bash
python3 scripts/v6_evidence_verifier.py output_decks/<YourDeck>.pptx --evidence work/<课题>_evidence.json --strict
```
自动扫描幻灯片内所有 `%`、`HR/OR`、`P 值`、`n=` 与科学计数法并与 `evidence.json`/`evidence.md` 比对，任何未命中源证据的数字立即标红为 `[UNGROUNDED_NUM]`，要求 **100% 溯源覆盖（PASS）**。

## 2. 混合 XML + 180-DPI 像素级自动化质检（必跑）
```bash
python3 scripts/v5_pixel_qa.py output_decks/<YourDeck>.pptx output_decks/previews/ --json-out work/<课题>_qa_metrics.json
```
强制要求 **VERDICT: PASS（P0 = 0）**，核查 XML 几何/阴影/残留 Markdown/溯源备注/视觉覆盖，以及 180-DPI 像素留白率（建议均值 ≥35%）、白页检测与边缘裁切风险，并输出自动化 **PPTEval 三维评分**。

## 3. 独立 Fresh-Eyes 医学数据与逻辑审计（必启只读子代理）
对照 `work/<课题>_evidence.md` / `evidence.json` 复核统计口径、分子分母语境、原文局限性及利益冲突披露，确保语义级零幻觉。

## 4. 180-DPI 逐页目视复核与终审报告持久化
按批读取全部 `output_decks/previews/slide-*.png` 检查字形锐度、真上下标、森林图/KM 曲线清晰度与 3D 零灰框效果；汇总全部指标写入 `work/<课题>_qa_report.md` 后放行交付并进入 Phase 5。
