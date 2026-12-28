---
name: 04-qa-anti-hallucination
description: v7.0 双门禁终审：确定性数值防幻觉核查（v6_evidence_verifier.py --strict 100% Grounded）+ 180-DPI 混合像素质检（v5_pixel_qa.py P0=0/P1=0）+ 关键页目视复核。
---

# Phase 4：v7.0 数值防幻觉 + 180-DPI 像素级终审

## 1. 确定性数值防幻觉门禁（必跑，100% Grounded）
```bash
python3 scripts/v6_evidence_verifier.py output_decks/<Deck>.pptx --evidence work/<课题>_evidence.json --strict
```
要求 **100.0% Grounded（PASS）**。正文中避免出现游离口语百分比（如“100% 有效”若原文写“全部达 CR/CRi”则忠实还原原文表述）。

## 2. 混合 XML + 180-DPI 像素级质检门禁（必跑）
```bash
python3 scripts/v5_pixel_qa.py output_decks/<Deck>.pptx output_decks/previews/ --json-out work/<课题>_qa_metrics.json
```
要求 **VERDICT: PASS（P0 = 0，P1 = 0，PPTEval 5.0/5.0）**，确认零默认阴影、零残留 Markdown、零越界裁切、全页含 `【数据溯源】` 备注。

## 3. 180-DPI 目视抽检与即时闭环修复
读取封面、章节页、分子图、仪表盘、表格页与末页 PNG 目视核查字形清晰度、上标排版、留白均衡与图形对齐；发现任何瑕疵立即回修重渲，直至全册无瑕后放行进入 Phase 5。
