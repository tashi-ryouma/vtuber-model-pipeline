#!/usr/bin/env python3
"""Generate outfit/hair/eyes textures using OpenAI Images API.
Fallback-safe: uses JSON config/prompts with only stdlib dependencies.
"""
from __future__ import annotations

import base64
import json
import os
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "pipeline/config.json"
PROMPTS_PATH = ROOT / "assets/prompts/texture_prompts.json"
VARIANTS_PATH = ROOT / "pipeline/variants.json"
OUT_ROOT = ROOT / "assets/generated"


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def pick_value(variant: dict[str, Any], section: dict[str, Any], key: str) -> str:
    if key in variant:
        return variant[key]
    opts = section.get(f"{key}_options", ["default"])
    return opts[0]


def build_prompt(category: str, variant: dict[str, Any], prompts: dict[str, Any]) -> str:
    g = prompts["global"]
    sec = prompts[category]
    values = {
        "quality_tags": g["quality_tags"],
        "style": pick_value(variant, sec, "style"),
        "palette": pick_value(variant, sec, "palette"),
        "ornament": pick_value(variant, sec, "ornament"),
        "character_type": variant.get("character_type", "female_vtuber"),
        "concept": variant.get("concept", "stream-ready anime vtuber")
    }
    txt = sec["template"].format(**values)
    notes = variant.get("notes", "")
    return f"{txt} Art direction notes: {notes} Negative prompt: {g['negative']}"


def call_openai_images(prompt: str, cfg: dict[str, Any]) -> bytes:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set")

    body = {
        "model": cfg["openai"].get("model", "gpt-image-1"),
        "prompt": prompt,
        "size": cfg["openai"].get("size", "1024x1024"),
        "background": cfg["openai"].get("background", "transparent"),
        "output_format": cfg["openai"].get("output_format", "png"),
        "quality": cfg["openai"].get("quality", "high")
    }
    req = urllib.request.Request(
        "https://api.openai.com/v1/images/generations",
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        },
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    b64 = payload["data"][0].get("b64_json")
    if not b64:
        raise RuntimeError(f"Unexpected image response: {payload}")
    return base64.b64decode(b64)


def write_texture(path: Path, data: bytes) -> None:
    ensure_parent(path)
    path.write_bytes(data)


def main() -> None:
    cfg = load_json(CONFIG_PATH)
    prompts = load_json(PROMPTS_PATH)
    variants = load_json(VARIANTS_PATH)["variants"]

    for variant in variants:
        vid = variant["id"]
        for category in ("outfit", "hair", "eyes"):
            prompt = build_prompt(category, variant, prompts)
            out_name = variant.get(category, f"{category}_{vid}.png")
            out = OUT_ROOT / category / out_name
            print(f"[generate] variant={vid} category={category}")
            img_bytes = call_openai_images(prompt, cfg)
            write_texture(out, img_bytes)
            print(f"[ok] {out}")


if __name__ == "__main__":
    main()
