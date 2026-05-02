#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "pipeline/config.json"
VARIANTS_PATH = ROOT / "pipeline/variants.json"
GENERATED = ROOT / "assets/generated"
BLEND_OUT_DIR = ROOT / "build/blend"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def find_existing_material(candidates: list[str]):
    for name in candidates:
        mat = bpy.data.materials.get(name)
        if mat is not None:
            return mat
    return None


def set_base_color_texture(material, image_path: Path) -> None:
    material.use_nodes = True
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    bsdf = nodes.get("Principled BSDF") or nodes.new("ShaderNodeBsdfPrincipled")
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(image_path), check_existing=True)
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", required=True)
    args, _ = parser.parse_known_args()

    cfg = load_json(CONFIG_PATH)
    variants = load_json(VARIANTS_PATH)["variants"]
    variant = next(v for v in variants if v["id"] == args.variant)

    for category in ("outfit", "hair", "eyes"):
        img_path = GENERATED / category / variant[category]
        if not img_path.exists():
            raise FileNotFoundError(f"missing texture: {img_path}")
        mat = find_existing_material(cfg["material_map"][category])
        if mat is None:
            raise RuntimeError(f"material not found for {category}: {cfg['material_map'][category]}")
        set_base_color_texture(mat, img_path)
        print(f"applied {img_path.name} -> {mat.name}")

    BLEND_OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_blend = BLEND_OUT_DIR / f"{args.variant}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend))
    print(f"saved blend: {out_blend}")


if __name__ == "__main__":
    main()
