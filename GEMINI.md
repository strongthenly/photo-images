# GEMINI.md — Gemini CLI & Antigravity Instructions

Follow `SKILL.md` for all scientific diagram, roadmap, architecture, flowchart, and academic PPTX generation requests.

## Quick Protocol
- Read `catalog/index.json` first to match user intent to a concrete pattern in `patterns/` and style in `styles/`.
- Prefer reusing `components/*.svg` and `assets/assets_index.json` over drawing complex neural modules or 3D equipment from scratch.
- Render HTML/SVG figures via `python scripts/render_figure.py` and compile native editable presentations via `python scripts/build_pptx.py`.
- Perform a Visual QA check on the rendered preview image and iterate once if any text wraps awkwardly or overlaps.
