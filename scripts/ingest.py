#!/usr/bin/env python3
"""
Knowledge Ingestion Helper (`ingest.py`)

Scaffolds a new desensitized pattern under `patterns/<category>/<name>/`, optionally
extracts dominant HEX colors from a reference image in `inbox/`, and refreshes `catalog/index.json`.
"""

import argparse
from pathlib import Path

from build_gallery import build_catalog


def extract_palette(img_path: Path, n_colors: int = 6) -> list[str]:
    try:
        from PIL import Image
    except ImportError:
        return []
    with Image.open(img_path) as im:
        small = im.convert("RGB").resize((120, 120))
        quant = small.quantize(colors=n_colors).convert("RGB")
        counts = sorted(quant.getcolors(maxcolors=256) or [], reverse=True)
        return [f"#{r:02X}{g:02X}{b:02X}" for _, (r, g, b) in counts[:n_colors]]


def main() -> int:
    parser = argparse.ArgumentParser(description="Scaffold a new scientific diagram or slide pattern.")
    parser.add_argument("--name", required=True, help="Pattern ID (kebab-case, e.g., transformer-encoder-arch).")
    parser.add_argument("--category", required=True, choices=["roadmap", "architecture", "flowchart", "slides"])
    parser.add_argument("--title", required=True, help="Human-readable pattern title.")
    parser.add_argument("--topology", default="custom-grid", help="Topology identifier.")
    parser.add_argument("--style", default="engineering-slate-blue", help="Default style ID from styles/.")
    parser.add_argument("--ref-image", default="", help="Optional reference image in inbox/ to sample HEX colors.")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    pdir = repo_root / "patterns" / args.category / args.name
    pdir.mkdir(parents=True, exist_ok=True)

    palette_comment = ""
    if args.ref_image:
        ref_path = Path(args.ref_image)
        if ref_path.is_file():
            colors = extract_palette(ref_path)
            if colors:
                palette_comment = f"# Sampled dominant colors from reference: {', '.join(colors)}\n"

    meta_text = (
        f"{palette_comment}"
        f"id: {args.name}\n"
        f"category: {args.category}\n"
        f"title: {args.title}\n"
        f"topology: {args.topology}\n"
        f"style: {args.style}\n"
        f"canvas: {{ width: 1600, height: 900 }}\n"
        f"best_for:\n"
        f"  - Describe primary scientific use case here\n"
    )
    (pdir / "meta.yaml").write_text(meta_text, encoding="utf-8")

    if args.category == "slides":
        spec = (
            '{\n'
            '  "template": "innovation-2col-bridge",\n'
            f'  "section_title": "1. {args.title}",\n'
            '  "slide_title": "Replace with core academic headline"\n'
            '}\n'
        )
        (pdir / "slide_spec.json").write_text(spec, encoding="utf-8")
    else:
        html = (
            "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head><meta charset=\"UTF-8\"/>\n"
            f"<title>{args.title}</title>\n"
            "<style>body{width:1600px;height:900px;margin:0;padding:24px;box-sizing:border-box;"
            "font-family:'Microsoft YaHei',sans-serif;background:#fff;}</style></head>\n"
            f"<body><h1>{args.title}</h1><!-- Fill parameterized layout skeleton --></body>\n</html>\n"
        )
        (pdir / "blueprint.html").write_text(html, encoding="utf-8")

    build_catalog(repo_root)
    print(f"Scaffolded pattern at {pdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
