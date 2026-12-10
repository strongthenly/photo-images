# CLAUDE.md — Claude Code Instructions

Follow `SKILL.md` for all scientific diagram, technical roadmap, engineering architecture, flowchart, and PPTX generation tasks in this repository.

## Quick Protocol
- Discover patterns and styles via `catalog/index.json`.
- Load exact design tokens from `styles/*.json` and reusable layout blueprints from `patterns/<category>/<id>/blueprint.html` or `slide_spec.json`.
- Render figures with `python scripts/render_figure.py` and build editable decks with `python scripts/build_pptx.py`.
- Visually inspect rendered PNGs (if supported) to verify zero text overflow, clean arrow routing, and balanced whitespace before replying.
- Keep `inbox/` private and always desensitize new patterns before adding them to `patterns/`.
