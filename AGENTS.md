# AGENTS.md — Universal Entry Point (Codex / OpenAI GPT / Multi-Agent CLI)

This repository is an AI-native **Scientific Diagram & Academic PPTX Knowledge Base** (`sci-diagram-pptx`).

## Mandatory Instructions
1. Read `SKILL.md` in the repository root before generating any diagram, architecture figure, flowchart, or `.pptx` presentation.
2. Always query `catalog/index.json` first to select a verified pattern (`patterns/`) and color/typography preset (`styles/`).
3. For publication figures: generate HTML+CSS+SVG based on the selected `blueprint.html`, then render to high-DPI PNG/PDF using:
   ```bash
   python scripts/render_figure.py <input.html> --out <output.png> --width 1600 --height 900 --scale 2
   ```
4. For academic/award PPTX decks: generate a structured slide specification JSON and compile an editable native `.pptx` using:
   ```bash
   python scripts/build_pptx.py <deck.json> --out <output.pptx>
   ```
5. Never commit un-desensitized institutional or confidential images from `inbox/` into git.
