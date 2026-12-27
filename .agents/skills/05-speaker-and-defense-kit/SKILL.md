---
name: 05-speaker-and-defense-kit
description: v6.0 汇报伴随包一键生成与精修：通过 v6_speaker_kit_gen.py 自动生成 8/15/30 分钟精准配时演讲稿与 KOL/评审答辩预案，并结合临床语境精修。
---

# Phase 5：v6.0 汇报伴随包（Timed Speaker Script + KOL Defense Kit）

## 1. 一键生成精准配时骨架与证据速查表
终审通过后立即运行：
```bash
python3 scripts/v6_speaker_kit_gen.py output_decks/<YourDeck>.pptx \
  --evidence work/<课题>_evidence.json \
  --minutes 15 \
  --out-prefix work/<课题>
```
自动按页面信息复杂度分配精确 `MM:SS–MM:SS` 时间段（支持 `8` / `15` / `30` 分钟三档），产出：
- `work/<课题>_speaker_script.md`：逐页节奏总览表 + 开场衔接 + 锚定 `【数据溯源】` 的口播骨架 + 翻页/手势提示
- `work/<课题>_defense_qa.md`：分级（🔴必问 / 🟠高概率 / 🟡前沿延伸）问答防守矩阵 + 现场速查 `evidence.json` 锚点表

## 2. 学术语境精修（按目标听众微调）
- 在自动生成的骨架基础上，结合具体文献的局限性（如非盲法、对照组代差、中国人群占比、随访成熟度）补充针对性的 30 秒高情商防守话术。
- **零幻觉铁律**：对于原文献未报道的亚组或长期结局，统一采用学术诚实话术并明确证据边界，严禁临场臆测。
