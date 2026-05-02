#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "pipeline/config.json"
VARIANTS = ROOT / "pipeline/variants.json"
PROMPTS = ROOT / "assets/prompts/texture_prompts.json"


def ok(msg: str) -> None:
    print(f"[OK] {msg}")


def ng(msg: str) -> None:
    print(f"[NG] {msg}")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    fail = 0

    for p in (CONFIG, VARIANTS, PROMPTS):
        if p.exists():
            ok(f"exists: {p}")
        else:
            ng(f"missing: {p}")
            fail += 1

    if not CONFIG.exists():
        return 1

    cfg = read_json(CONFIG)
    blender_cmd = cfg.get("blender_executable", "blender")
    base_vrm = ROOT / cfg.get("base_vrm", "assets/base/avatar_base.vrm")
    base_blend = ROOT / cfg.get("blender_base_blend", "build/blend/base.blend")

    if os.environ.get("OPENAI_API_KEY"):
        ok("OPENAI_API_KEY is set")
    else:
        ng("OPENAI_API_KEY is not set")
        fail += 1

    if shutil.which(blender_cmd):
        ok(f"blender executable found: {blender_cmd}")
    else:
        ng(f"blender executable not found in PATH: {blender_cmd}")
        fail += 1

    if base_vrm.exists():
        ok(f"base VRM exists: {base_vrm}")
    else:
        ng(f"base VRM missing: {base_vrm}")
        fail += 1

    if base_blend.exists():
        ok(f"base blend exists: {base_blend}")
    else:
        ng(f"base blend missing: {base_blend}")
        fail += 1

    for d in (ROOT / "assets/generated/outfit", ROOT / "assets/generated/hair", ROOT / "assets/generated/eyes", ROOT / "build/blend", ROOT / "build/vrm"):
        d.mkdir(parents=True, exist_ok=True)
        ok(f"output dir ready: {d}")

    print("\nRESULT:", "PASS" if fail == 0 else f"FAIL ({fail} issues)")
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
