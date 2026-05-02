#!/usr/bin/env python3
"""Export current Blender scene as VRM.

Usage:
  blender -b build/blend/v001.blend --python pipeline/scripts/03_export_vrm.py -- --variant v001
"""
from __future__ import annotations

import argparse
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[2]
VRM_OUT_DIR = ROOT / "build/vrm"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", required=True)
    args, _ = parser.parse_known_args()

    VRM_OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = VRM_OUT_DIR / f"{args.variant}.vrm"

    # Requires VRM Add-on for Blender
    bpy.ops.export_scene.vrm(filepath=str(out))
    print(f"exported vrm: {out}")


if __name__ == "__main__":
    main()
