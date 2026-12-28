---
name: 01-evidence-extract
description: v7.0 零幻觉结构化证据提取：One-Shot 流程首步，输出单一数据源 evidence.json + evidence.md 与 PDF 原图清单。
---

# Phase 1：v7.0 文献证据抽取（Single Source of Truth）

## 执行步骤（One-Shot 全自动推进）
1. 读取用户上传或 `inbox_pdfs/` 中指定的医学 PDF 全文（含正文、Table 1/2/3、Figure 脚注、方法学、基金与利益冲突披露）。
2. 自动判定文献体裁与目标页数：
   - **临床研究 / RCT**：默认 **12–16 页**
   - **深度综述 / 诊疗指南**：默认 **20–24 页**
3. 将全部临床数值与统计口径双写持久化至：
   - `work/<课题名>_evidence.json`（机器可读单一数据源，供 Phase 3 构图与 Phase 4 `v6_evidence_verifier.py --strict` 校验）
   - `work/<课题名>_evidence.md`（按需同步生成的人类可读证据对照表）
4. 记录复杂原图页码（如 KM 曲线、多靶点机制全景图），交由 Phase 3 执行 **智能双轨提取**（360-DPI 无损提取 + 原生中文标注）。

## 证据锚点必填字段
`id`、`metric`、`value`、`population`、`source_anchor`（精确页码/Table/Figure 及引文号）。原文未报道项明确标注 `"原文未单列"`，严禁臆测补齐。
