#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "pipeline/config.json"


def run_step(name: str, cmd: list[str], dry_run: bool = False, required: bool = True) -> None:
    print(f"\n=== STEP: {name} ===")
    print("[CMD]", " ".join(cmd))
    if dry_run:
        print("[DRY-RUN] skipped")
        return
    try:
        subprocess.run(cmd, check=True)
        print(f"[DONE] {name}")
    except subprocess.CalledProcessError as e:
        print(f"[FAILED] {name} (exit={e.returncode})")
        if required:
            raise


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", default="v001")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-env-check", action="store_true")
    args = parser.parse_args()

    cfg = load_json(CONFIG_PATH)
    blender = cfg.get("blender_executable", "blender")
    base_blend = str((ROOT / cfg["blender_base_blend"]).resolve())

    if not args.skip_env_check:
        run_step("check_env", ["python", str(ROOT / "pipeline/scripts/check_env.py")], args.dry_run)

    run_step("texture_generation", ["python", str(ROOT / "pipeline/scripts/01_generate_textures.py")], args.dry_run)
    run_step(
        "apply_in_blender",
        [blender, "-b", base_blend, "--python", str(ROOT / "pipeline/scripts/02_apply_in_blender.py"), "--", "--variant", args.variant],
        args.dry_run,
    )
    run_step(
        "export_vrm",
        [
            blender,
            "-b",
            str((ROOT / f"build/blend/{args.variant}.blend").resolve()),
            "--python",
            str(ROOT / "pipeline/scripts/03_export_vrm.py"),
            "--",
            "--variant",
            args.variant,
        ],
        args.dry_run,
    )

    print("\nPipeline finished.")


if __name__ == "__main__":
    main()
