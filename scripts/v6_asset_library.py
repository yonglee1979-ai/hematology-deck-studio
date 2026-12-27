#!/usr/bin/env python3
"""
Hematology Deck Studio v6.0 — Reusable 3D Medical Asset Library Manager
=======================================================================
Manages `work/assets/library_3d/` and its `manifest.json` so high-value
glassmorphic 3D hematology illustrations (transplant shield, FLT3 receptor,
MRD radar, CAR-T, bone marrow niche, mentorship ripple, etc.) are registered
once and automatically reused across future decks without regeneration latency.

Usage:
  python3 scripts/v6_asset_library.py register <src.png|jpg> --id <asset_id> --tags aml,flt3,mrd [--title "..."] [--matte]
  python3 scripts/v6_asset_library.py search <keyword1,keyword2>
  python3 scripts/v6_asset_library.py list
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
DEFAULT_LIB_DIR = os.path.join(REPO_ROOT, "work", "assets", "library_3d")

sys.path.insert(0, SCRIPT_DIR)
import v5_visual_engine as ve


def _manifest_path(lib_dir: str) -> str:
    return os.path.join(lib_dir, "manifest.json")


def load_manifest(lib_dir: str = DEFAULT_LIB_DIR) -> dict:
    mp = _manifest_path(lib_dir)
    if not os.path.exists(mp):
        return {"version": "6.0", "assets": []}
    with open(mp, "r", encoding="utf-8") as f:
        return json.load(f)


def save_manifest(data: dict, lib_dir: str = DEFAULT_LIB_DIR) -> None:
    os.makedirs(lib_dir, exist_ok=True)
    with open(_manifest_path(lib_dir), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def register_asset(
    src_path: str,
    asset_id: str,
    tags: list[str],
    title: str = "",
    matte: bool = False,
    dark_mode: bool = False,
    lib_dir: str = DEFAULT_LIB_DIR,
) -> dict:
    if not os.path.exists(src_path):
        raise FileNotFoundError(f"Source image not found: {src_path}")
    os.makedirs(lib_dir, exist_ok=True)
    dst_name = f"{asset_id}.png"
    dst_path = os.path.join(lib_dir, dst_name)

    if matte:
        size = ve.seamless_alpha_matting(src_path, dst_path, dark_mode=dark_mode)
    else:
        shutil.copy2(src_path, dst_path)
        from PIL import Image
        with Image.open(dst_path) as im:
            size = im.size

    manifest = load_manifest(lib_dir)
    manifest["assets"] = [a for a in manifest["assets"] if a["id"] != asset_id]
    entry = {
        "id": asset_id,
        "title": title or asset_id,
        "file": dst_name,
        "path": dst_path,
        "size": f"{size[0]}x{size[1]}",
        "matted": matte,
        "tags": sorted(set(t.strip().lower() for t in tags if t.strip())),
    }
    manifest["assets"].append(entry)
    save_manifest(manifest, lib_dir)
    return entry


def search_assets(query_terms: list[str], lib_dir: str = DEFAULT_LIB_DIR) -> list[dict]:
    manifest = load_manifest(lib_dir)
    terms = [t.strip().lower() for t in query_terms if t.strip()]
    scored = []
    for asset in manifest.get("assets", []):
        haystack = " ".join([asset["id"], asset.get("title", ""), " ".join(asset.get("tags", []))]).lower()
        hits = sum(1 for t in terms if t in haystack)
        if hits > 0:
            scored.append((hits, asset))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [a for _, a in scored]


def main() -> int:
    parser = argparse.ArgumentParser(description="Hematology Deck Studio v6.0 — 3D Asset Library Manager")
    parser.add_argument("--lib-dir", default=DEFAULT_LIB_DIR, help="Library directory path")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_reg = sub.add_parser("register", help="Register a 3D illustration into the shared library")
    p_reg.add_argument("src", help="Source image path")
    p_reg.add_argument("--id", required=True, help="Unique asset ID (e.g. flt3_receptor_3d)")
    p_reg.add_argument("--tags", required=True, help="Comma-separated semantic tags")
    p_reg.add_argument("--title", default="", help="Human-readable title")
    p_reg.add_argument("--matte", action="store_true", help="Apply seamless alpha matting on ingest")
    p_reg.add_argument("--dark-mode", action="store_true", help="Use dark-background matting profile")

    p_search = sub.add_parser("search", help="Search library by comma-separated keywords")
    p_search.add_argument("keywords", help="Comma-separated keywords (e.g. aml,mrd)")

    sub.add_parser("list", help="List all registered 3D assets")

    args = parser.parse_args()
    if args.cmd == "register":
        entry = register_asset(
            args.src,
            args.id,
            args.tags.split(","),
            title=args.title,
            matte=args.matte,
            dark_mode=args.dark_mode,
            lib_dir=args.lib_dir,
        )
        print(f"REGISTERED 3D ASSET: {entry['id']} ({entry['size']}) -> {entry['path']}")
    elif args.cmd == "search":
        hits = search_assets(args.keywords.split(","), lib_dir=args.lib_dir)
        print(f"FOUND {len(hits)} MATCHING 3D ASSETS:")
        for a in hits:
            print(f"  - {a['id']} [{', '.join(a['tags'])}] -> {a['path']}")
    elif args.cmd == "list":
        m = load_manifest(args.lib_dir)
        assets = m.get("assets", [])
        print(f"3D ASSET LIBRARY ({len(assets)} items in {args.lib_dir}):")
        for a in assets:
            print(f"  - {a['id']} ({a['size']}, tags={a['tags']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
