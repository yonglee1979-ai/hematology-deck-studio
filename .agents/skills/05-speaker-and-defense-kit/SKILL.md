---
name: 05-speaker-and-defense-kit
description: v7.0 默认全套打包交付：通过 v6_speaker_kit_gen.py 一键生成 15 分钟定时逐字演讲稿与血液科 KOL 答辩预案。
---

# Phase 5：v7.0 定时演讲稿与 KOL 答辩预案（默认全套交付）

终审通过后自动运行：
```bash
python3 scripts/v6_speaker_kit_gen.py output_decks/<Deck>.pptx \
  --evidence work/<课题>_evidence.json \
  --minutes 15 \
  --out-prefix work/<课题>
```
自动产出：
1. `work/<课题>_speaker_script.md`：按页面复杂度分配的 `MM:SS–MM:SS` 15 分钟演讲节奏表、开场与转场衔接、锚定 `【数据溯源】` 的口播要点。
2. `work/<课题>_defense_qa.md`：面向血液科专家/评审的 🔴必问 / 🟠高概率 / 🟡前沿延伸 问答防守预案与原文献证据速查表。

所有最终交付物（`.pptx`、180-DPI PNG 预览、演讲稿、答辩预案、QA 指标）均以可点击 `file://` 链接呈交用户。
