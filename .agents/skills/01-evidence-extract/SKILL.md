---
name: 01-evidence-extract
description: v5.0 零幻觉结构化证据提取：输出单一数据源 evidence.md + evidence.json，支持单篇精读与多篇文献 /swarm 并行横向综合。
---

# Phase 1：v5.0 文献证据抽取（Single Source of Truth）

## 执行步骤
1. 读取 `inbox_pdfs/` 中指定的 PDF 原文（含正文、Table 1/2/3、Figure 脚注、方法学与随访截点）。
2. 若同时处理 **≥ 2 篇**文献做横向对比/指南综合，按文献拆分为独立 Worker（`/swarm`）并行抽取，最后合并为统一对照证据库，严禁交叉串数。
3. 将结果双写持久化至：
   - `work/<课题名>_evidence.md`（人类可读的完整临床证据表）
   - `work/<课题名>_evidence.json`（供 Phase 3 脚本直接读取的机器可读单一数据源，避免图表与表格数字手工抄写漂移）
4. 记录关键原图清单（如 KM 曲线、森林图、Consort 图所在页码），供 Phase 3 使用 `scripts/v5_pdf_fig_extract.py` 无损提取。

## 每条核心数据必须包含的字段
- **id**：唯一证据锚点 ID（如 `E01_OS_ITT`）
- **metric & definition**：指标与精确定义（如 ORR、CR/CRi、mPFS、mOS、≥3级 AE、MRD 阈值 `1×10⁻⁵`）
- **value & stats**：具体数值、HR、95% CI、双侧/单侧 P 值
- **population & ratio**：人群口径（ITT / FAS / Safety Set）与具体分子/分母 `n/N`
- **trial & follow_up**：试验简称、NCT 编号、中位随访时长及数据截止日期
- **source_anchor**：精确原文页码、Table / Figure 编号与原文引文号

## 铁律
- 原文未提供的数据字段明确写 `"原文未报道"`，严禁推算、插值或用先验知识补齐。
- 若原文表格存在印刷遗漏或笔误，原样如实标注 `[原文漏印/未列出]`，严禁私自修补。
