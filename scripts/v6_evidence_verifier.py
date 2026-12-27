#!/usr/bin/env python3
"""
Hematology Deck Studio v6.0 — Deterministic Anti-Hallucination Numeric Verifier
===============================================================================
Extracts clinical numeric tokens (percentages, Hazard Ratios, P-values, sample
sizes n=..., decimals) from every slide in a .pptx and cross-checks them against
ground-truth `evidence.json` and/or `evidence.md`.

Any clinical figure appearing on a slide that is NOT present in the evidence
corpus is flagged as `[UNGROUNDED_NUM]` for immediate Fresh-Eyes review.

Usage:
  python3 scripts/v6_evidence_verifier.py <deck.pptx> --evidence <evidence.json|evidence.md> [--strict]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pptx import Presentation

# Clinical numeric patterns worth verifying (ignores trivial slide numbers 01/24 or years 2020-2030)
CLINICAL_NUM_PATTERNS = [
    ("PCT", re.compile(r"\b\d+(?:\.\d+)?%")),
    ("HR_OR", re.compile(r"\b(?:HR|OR|RR)\s*[=:]?\s*(\d+\.\d+)", re.IGNORECASE)),
    ("P_VAL", re.compile(r"\bP\s*[=<>≤≥]\s*(0?\.\d+)", re.IGNORECASE)),
    ("SAMPLE", re.compile(r"\b[nN]\s*=\s*(\d{2,5})\b")),
    ("SCI", re.compile(r"10\^?-?[3-6]")),
]


def load_evidence_corpus(paths: list[str]) -> str:
    chunks = []
    for p in paths:
        if not p or not os.path.exists(p):
            continue
        with open(p, "r", encoding="utf-8") as f:
            if p.endswith(".json"):
                data = json.load(f)
                chunks.append(json.dumps(data, ensure_ascii=False))
            else:
                chunks.append(f.read())
    return "\n".join(chunks)


def extract_slide_text(slide) -> str:
    texts = []
    for sh in slide.shapes:
        if sh.has_text_frame:
            texts.append(sh.text_frame.text)
        elif sh.has_table:
            for row in sh.table.rows:
                for cell in row.cells:
                    texts.append(cell.text)
    return "\n".join(texts)


def normalize_token(tok: str) -> str:
    s = re.sub(r"\s+", "", tok)
    for k, v in (
        ("≤", "<="), ("≥", ">="), ("^", ""), ("⁻", "-"),
        ("⁰", "0"), ("¹", "1"), ("²", "2"), ("³", "3"),
        ("⁴", "4"), ("⁵", "5"), ("⁶", "6"), ("⁷", "7"), ("⁸", "8"), ("⁹", "9"),
    ):
        s = s.replace(k, v)
    return s


def verify_deck(pptx_path: str, evidence_paths: list[str]) -> dict:
    corpus = load_evidence_corpus(evidence_paths)
    corpus_norm = normalize_token(corpus)
    prs = Presentation(pptx_path)

    total_checked = 0
    grounded = 0
    ungrounded_items = []

    for idx, slide in enumerate(prs.slides, 1):
        txt = extract_slide_text(slide)
        seen_on_slide = set()
        for kind, pat in CLINICAL_NUM_PATTERNS:
            for m in pat.finditer(txt):
                raw = m.group(0).strip()
                core = m.group(1) if m.lastindex else raw
                key = (kind, raw)
                if key in seen_on_slide:
                    continue
                seen_on_slide.add(key)
                total_checked += 1

                # Check if either the full token or the core numeric value exists in evidence corpus
                norm_raw = normalize_token(raw)
                norm_core = normalize_token(core)
                if (norm_raw in corpus_norm) or (norm_core in corpus_norm):
                    grounded += 1
                else:
                    ungrounded_items.append(
                        {"slide": idx, "kind": kind, "token": raw, "core": core}
                    )

    rate = round(100.0 * grounded / max(1, total_checked), 1)
    return {
        "deck": os.path.basename(pptx_path),
        "slides": len(prs.slides),
        "evidence_sources": [os.path.basename(p) for p in evidence_paths if p],
        "total_clinical_numbers": total_checked,
        "grounded_count": grounded,
        "ungrounded_count": len(ungrounded_items),
        "grounding_rate_pct": rate,
        "verdict": "PASS" if len(ungrounded_items) == 0 else "REVIEW_REQUIRED",
        "ungrounded": ungrounded_items,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Hematology Deck Studio v6.0 — Anti-Hallucination Numeric Cross-Verifier"
    )
    parser.add_argument("pptx", help="Path to .pptx deck")
    parser.add_argument(
        "--evidence",
        action="append",
        required=True,
        help="Path to evidence.json or evidence.md (can be passed multiple times)",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if any ungrounded clinical number is detected",
    )
    parser.add_argument("--json-out", default=None, help="Optional JSON report path")
    args = parser.parse_args()

    res = verify_deck(args.pptx, args.evidence)
    print(f"=== Hematology Deck Studio v6.0 Evidence Numeric Verifier: {res['deck']} ===")
    print(
        f"Slides: {res['slides']} | Clinical Numbers Checked: {res['total_clinical_numbers']} | "
        f"Grounded: {res['grounded_count']} ({res['grounding_rate_pct']}%) | "
        f"Ungrounded: {res['ungrounded_count']}"
    )
    print(f"Verdict: {res['verdict']}")
    if res["ungrounded"]:
        print("\n--- [UNGROUNDED_NUM] Flagged for Fresh-Eyes Audit ---")
        for item in res["ungrounded"]:
            print(f"  S{item['slide']:02d} [{item['kind']}] '{item['token']}' not found in evidence corpus")

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)

    if args.strict and res["ungrounded_count"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
