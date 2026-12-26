---
name: 04-qa-anti-hallucination
description: 启动独立“新鲜眼睛”子代理，执行医学数据零幻觉逐条核查 + 幻灯片视觉渲染自检。
---

# Phase 4：防幻觉与视觉双检（Fresh-Eyes QA）

## 执行方式
必须启动**独立子代理**（隔离生成阶段上下文，避免自我确认偏差），同时完成两项硬核查，输出 `work/<课题名>_qa_report.md`：

### 1. 医学数据零幻觉审查（Decision 闸门思维）
逐页抽取 PPT 中的所有数字、百分比、P 值、样本量与时间范围，对照 `work/<课题名>_evidence.md` 判定：
- `[PASS / FAIL]` 是否 100% 能在原 PDF 证据表找到对应项？
- `[PASS / FAIL]` 是否交代了定义、来源/试验名、随访时间与分子/分母口径？
- `[PASS / FAIL]` 是否有任何模型自行补充的未报道数据？
- `[PASS / FAIL]` 参考文献与脚注是否已规范放入 Speaker Notes 而非污染正文？

### 2. 视觉与版式审查（Visual QA）
逐页查看 `output_decks/previews/` 中的渲染图，检查：
- 有无文字重叠、表格撑破边界、字体过小、图例遮挡、留白失衡或图片模糊。

## 闭环修复
- 只要存在任意 `FAIL` 项，立即定位页码自动返工修复并重新渲染复检，直到 `qa_report.md` 全部 `PASS` 才交付最终 `.pptx`。
