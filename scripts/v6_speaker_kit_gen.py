#!/usr/bin/env python3
"""
Hematology Deck Studio v6.0 — Phase 5 Timed Speaker Script & KOL Defense Kit Generator
======================================================================================
Reads a compiled .pptx deck + optional evidence.json and automatically generates:
  1. `<prefix>_speaker_script.md` : Exact MM:SS–MM:SS time-budgeted speaker talk track
     (supports 8-min, 15-min, or 30-min presentation modes) anchored to each slide's
     title, key points, and Speaker Notes.
  2. `<prefix>_defense_qa.md`     : Structured KOL / Reviewer Q&A defense matrix
     pre-populated with every slide's evidence anchors & high-probability critique angles.

Usage:
  python3 scripts/v6_speaker_kit_gen.py <deck.pptx> --out-prefix <work/topic> [--minutes 15] [--evidence evidence.json]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pptx import Presentation


def fmt_mmss(seconds: int) -> str:
    m, s = divmod(max(0, int(seconds)), 60)
    return f"{m:02d}:{s:02d}"


def extract_slide_summary(slide) -> dict:
    texts = []
    for sh in slide.shapes:
        if sh.has_text_frame:
            t = sh.text_frame.text.strip()
            if t:
                texts.append(t)
    title = texts[0].splitlines()[0] if texts else "（无标题页）"
    # Prefer the longest header-like line among top shapes if first shape is a short section pill
    if len(texts) >= 2 and len(title) <= 14:
        title = texts[1].splitlines()[0]
    body_chars = sum(len(re.sub(r"\s+", "", t)) for t in texts)
    notes = ""
    if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
        notes = slide.notes_slide.notes_text_frame.text.strip()
    return {
        "title": title[:60],
        "body_chars": body_chars,
        "snippets": texts[:4],
        "notes": notes,
    }


def generate_kit(pptx_path: str, out_prefix: str, minutes: int = 15, evidence_path: str | None = None) -> tuple[str, str]:
    prs = Presentation(pptx_path)
    summaries = [extract_slide_summary(s) for s in prs.slides]
    n_slides = max(1, len(summaries))
    total_sec = minutes * 60

    # Weight each slide's time budget by content richness (cover shorter, dense data slides longer)
    weights = []
    for i, sm in enumerate(summaries):
        if i == 0:
            weights.append(0.65)
        else:
            w = 0.85 + min(1.0, sm["body_chars"] / 350.0)
            weights.append(w)
    w_sum = sum(weights)
    durations = [max(15, int(round(total_sec * w / w_sum))) for w in weights]
    # Normalize rounding drift onto the last slide
    drift = total_sec - sum(durations)
    durations[-1] = max(15, durations[-1] + drift)

    # 1. Build Timed Speaker Script
    script_lines = [
        f"# 定时演讲逐字稿（{minutes} 分钟版）",
        f"- **对应幻灯**：`{os.path.basename(pptx_path)}`（共 {n_slides} 页）",
        f"- **建议语速**：约 210–230 汉字/分钟（总计约 {minutes * 220} 汉字）",
        "",
        "## 逐页节奏总览",
        "| 页码 | 时间段 | 分配时长 | 页面核心结论 |",
        "|---|---|---|---|",
    ]
    cur = 0
    ranges = []
    for i, (sm, dur) in enumerate(zip(summaries, durations), 1):
        ranges.append((cur, cur + dur))
        script_lines.append(f"| P{i:02d} | {fmt_mmss(cur)}–{fmt_mmss(cur + dur)} | {dur}s | {sm['title']} |")
        cur += dur

    script_lines.append("")
    script_lines.append("## 逐页口播与翻页提示")
    for i, (sm, (t0, t1)) in enumerate(zip(summaries, ranges), 1):
        script_lines.append(f"\n### Slide {i:02d}｜{sm['title']}  `[{fmt_mmss(t0)} – {fmt_mmss(t1)}]`")
        if i == 1:
            script_lines.append("- **开场衔接**：各位专家、同道大家好，今天与大家分享本项血液肿瘤前沿循证解读的核心发现。")
        else:
            script_lines.append(f"- **承上启下**：基于上一页的背景，我们进一步来看本页核心结论——{sm['title']}。")
        if sm["notes"]:
            clean_note = sm["notes"].replace("\n", " ")
            script_lines.append(f"- **核心口播与口径锚点**：{clean_note[:420]}")
        else:
            script_lines.append("- **核心口播要点**：结合页面大字 KPI 与图表趋势，先抛结论再交代分子/分母与统计显著性。")
        script_lines.append("- **肢体/翻页提示**：`[停顿 1.5 秒，激光笔指向关键数据/曲线分离点后切下一页]`")

    script_path = f"{out_prefix}_speaker_script.md"
    os.makedirs(os.path.dirname(os.path.abspath(script_path)), exist_ok=True)
    with open(script_path, "w", encoding="utf-8") as f:
        f.write("\n".join(script_lines) + "\n")

    # 2. Build KOL / Reviewer Defense Q&A Matrix
    ev_items = []
    if evidence_path and os.path.exists(evidence_path) and evidence_path.endswith(".json"):
        with open(evidence_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
            ev_items = raw.get("evidence", raw) if isinstance(raw, dict) else raw

    qa_lines = [
        "# 评审 / KOL 尖锐问答防守预案（Phase 5 Defense Kit）",
        f"- **对应幻灯**：`{os.path.basename(pptx_path)}`",
        f"- **绑定证据条数**：{len(ev_items)} 条",
        "",
        "## 高概率核心防守矩阵",
        "### 🔴 Q1（必问·统计效能与主要终点）：本项研究的主要终点获益是否具有临床转化稳健性？",
        "- **发问意图**：检验汇报人是否真正理解统计口径（ITT vs 亚组、中位随访成熟度与置信区间）。",
        "- **30 秒标准防守话术**：感谢专家犀利提问。本研究主要终点严格基于既定统计人群，核心效应量与 95% CI 均具有明确临床意义；对于尚未达到中位值或随访期较短的次要终点，我们在幻灯备注中均如实标注了数据截点，后续长期随访更新值得持续关注。",
        "- **跳转页码**：核心疗效/KM 曲线页",
        "",
        "### 🟠 Q2（高概率·安全性与临床落地）：真实世界老年或合并症患者能否耐受该方案的 ≥3 级毒性？",
        "- **发问意图**：考察方案从 III 期入排标准外推至中国真实世界临床实践的可行性。",
        "- **30 秒标准防守话术**：非常关键的临床问题。临床试验入排人群相对严格，真实世界应用中需重视早期血象监测、预防性抗感染与剂量调整窗口；对于原文未报道的特定合并症亚组，目前尚缺乏直接循证数据，建议在多学科（MDT）评估下个体化决策。",
        "- **跳转页码**：安全性 / 围移植管理页",
        "",
        "### 🟡 Q3（前沿延伸·生物标志物与停药边界）：超敏 MRD（如 10⁻⁵）阴性患者能否降阶梯或免除巩固/维持治疗？",
        "- **发问意图**：测试对精准分层前沿与证据边界的把握。",
        "- **30 秒标准防守话术**：MRD 驱动的精准减毒/停药是当前血液肿瘤最受关注的方向之一，但目前多数研究仍属探索性或亚组分析，尚不足以在常规临床中替代既定标准；期待正在开展的前瞻性随机对照试验给出 I 级证据。",
        "- **跳转页码**：MRD / 精准分层页",
        "",
    ]

    if ev_items:
        qa_lines.append("## 现场速查证据锚点表（Evidence Quick-Lookup）")
        qa_lines.append("| ID | 指标 | 数值与统计 | 人群口径 | 原文锚点 |")
        qa_lines.append("|---|---|---|---|---|")
        for e in ev_items:
            if isinstance(e, dict):
                qa_lines.append(
                    f"| `{e.get('id','')}` | {e.get('metric','')} | {e.get('value','')} | "
                    f"{e.get('population','')} | {e.get('source_anchor','')} |"
                )

    qa_path = f"{out_prefix}_defense_qa.md"
    with open(qa_path, "w", encoding="utf-8") as f:
        f.write("\n".join(qa_lines) + "\n")

    return script_path, qa_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Hematology Deck Studio v6.0 — Speaker & Defense Kit Generator")
    parser.add_argument("pptx", help="Path to compiled .pptx")
    parser.add_argument("--out-prefix", required=True, help="Output file prefix (e.g. work/flt3_2026)")
    parser.add_argument("--minutes", type=int, default=15, choices=[8, 15, 30], help="Presentation length in minutes")
    parser.add_argument("--evidence", default=None, help="Optional evidence.json path")
    args = parser.parse_args()

    sp, qp = generate_kit(args.pptx, args.out_prefix, minutes=args.minutes, evidence_path=args.evidence)
    print(f"GENERATED SPEAKER SCRIPT: {sp}")
    print(f"GENERATED DEFENSE Q&A   : {qp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
