# Hematology Deck Studio

> 面向血液肿瘤与医药学术汇报场景的 **AI Agent 文献 → 科研级 PPT 自动化工作台**（适配 Antigravity / Gemini 4 / Claude Code 等支持 `AGENTS.md` + `SKILL.md` 的现代 Agent 环境）。

## 设计理念

遵循高效 Agent 工程最佳实践：
- **极简总控规则（`AGENTS.md` < 60 行）**：只保留目录结构、硬验收门禁、模型路由与不可逾越的医学红线，防止上下文过载。
- **渐进式加载的 4 阶段 Skill**：每个阶段独立封装、按需触发，单篇精读与多篇 `/swarm` 并行提取无缝切换。
- **零幻觉医学标准**：严禁编造临床数据，核心指标强制标注**定义、来源/试验名、随访时间、分子/分母与统计口径**。
- **两步人工确认门禁**：**大纲确认 → 样片确认**，未获批准不批量生成，杜绝返工。
- **原生多模态 + 视觉自检**：原生调用 Nano Banana 定制白底医药科技风配图，生成原生可编辑 `.pptx` 后自动转图自检，彻底告别水印与排版错位。

## 流程架构

```text
inbox_pdfs/*.pdf
   │
   ▼ [Phase 1: 01-evidence-extract]  单篇精读 / 多篇 /swarm 并行抽取 → work/*_evidence.md
   │
   ▼ [Phase 2: 02-outline-and-sample] 规划大纲 (Gate 1 确认) → 2-3 页核心样片 (Gate 2 确认)
   │
   ▼ [Phase 3: 03-visual-and-build]   Nano Banana 高清白底配图 + 原生可编辑 .pptx + 演讲备注
   │
   ▼ [Phase 4: 04-qa-anti-hallucination] 独立“新鲜眼睛”子代理：数据逐条核对 + 视觉渲染自检
   │
   ▼ output_decks/*.pptx
```

## 目录结构

```text
hematology-deck-studio/
├── AGENTS.md                                      # 极简总控规则（33 行）
├── .agents/skills/
│   ├── 01-evidence-extract/SKILL.md               # Phase 1：结构化证据抽取
│   ├── 02-outline-and-sample/SKILL.md             # Phase 2：大纲规划与样片两步确认
│   ├── 03-visual-and-build/SKILL.md               # Phase 3：定制配图与原生 PPTX 生成
│   └── 04-qa-anti-hallucination/SKILL.md          # Phase 4：独立防幻觉与视觉双检
├── inbox_pdfs/                                    # 放入本地 PDF 文献（默认已 .gitignore）
├── work/                                          # 中间产物（证据表/大纲/配图/质检报告）
└── output_decks/                                  # 最终可编辑 .pptx 与逐页预览图
```

## 快速上手（零代码）

1. 在 Antigravity（或其他支持 `AGENTS.md` 的 Agent 工具）中将本仓库设为工作区。
2. 将任意血液肿瘤临床研究 PDF 放入 `inbox_pdfs/`。
3. 直接用自然语言下达指令：
   - **单篇精做**：`对 inbox_pdfs/xxx.pdf 启动血液文献 PPT 流程，目标 30 页`
   - **多篇对比**：`用 /swarm 并行提取 inbox_pdfs/ 里的几篇 III 期研究，做横向对比 PPT`

## 模型路由建议

- **大纲与临床逻辑规划**：`Gemini 4 Neon (High)`
- **证据抽取与批量生成**：`Gemini 4 Neon (Medium)` 或 `Orchestrator (Neon)`（显著节省额度）
- **机制/信息图配图**：原生 `image-generator` (Nano Banana)
- **终审质检**：独立子代理（Fresh-Eyes Review）
