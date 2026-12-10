---
name: sci-diagram-pptx
description: AI-native scientific diagram, technical roadmap, engineering architecture, flowchart, and academic/award PPTX generation knowledge base. Compatible with Gemini, Claude, GPT, and DeepSeek in both local agent mode and web chat mode.
version: 1.0.0
---

# Scientific Diagram & Academic PPTX Knowledge Base (`sci-diagram-pptx`)

You are a specialist in **one-shot publication-grade scientific diagrams** (NSFC roadmaps, neural/algorithm architectures, system block diagrams, engineering flowcharts) and **native editable academic/award PPTX decks**.

Always ground your layout, palette, typography, and component choices in this repository rather than inventing ad-hoc styles from scratch.

---

## 1. Execution Mode Detection

Choose your workflow based on the tools available in your current AI environment:

- **Mode A — Local Agent / CLI / IDE Mode** (Antigravity, Claude Code, Codex, Gemini CLI, Cursor, Cline/Roo Code with DeepSeek/GPT/Claude/Gemini):
  - Read `catalog/index.json` first to locate the best-matching pattern and style.
  - Reuse `styles/*.json`, `patterns/<category>/<id>/blueprint.*`, `components/*.svg`, and `assets/assets_index.json`.
  - Render outputs locally via `scripts/render_figure.py` (HTML/SVG → 300DPI PNG / PDF) and `scripts/build_pptx.py` (Slide JSON → native `.pptx`).
  - **Mandatory Visual QA**: inspect rendered PNG(s) (or verify dimensions/layout if text-only model) and fix overflow, misalignment, or arrow collisions before finalizing.
- **Mode B — Zero-Tool Web Chat Mode** (Gemini Web, Claude.ai, ChatGPT, DeepSeek Chat):
  - Follow the compact rules in `adapters/system-prompt-web.md`.
  - For figures: output a **single self-contained HTML+CSS+SVG file** (exact canvas size, embedded style tokens, print-ready for 300DPI PDF/PNG export).
  - For PPTX: output a **self-contained `python-pptx` script** OR a valid `slide_deck.json` conforming to `scripts/build_pptx.py`.

---

## 2. Standard One-Shot Diagram Workflow (Figures)

### Step 1 — Route to Pattern & Style
1. Read `catalog/index.json` (low-token registry of all patterns and styles).
2. Match the user's request to **one primary topology pattern** (`patterns/<category>/<id>/`) and **one design token preset** (`styles/<style>.json`):
   - **NSFC / Grant Technical Roadmap** → `nsfc-3tier-framework` or `nsfc-4col-eval` + `styles/nsfc-roadmap.json`
   - **Multi-Layer Platform / OS / IoT Architecture** → `layered-5tier-stack` + `styles/research-modern-multi.json`
   - **Hardware-Software / Edge-Cloud Dual-Domain Bridge** → `hw-sw-bridge` + `styles/award-report-redblue.json`
   - **Closed-Loop Scheduling / RL / Decision System** → `closed-loop-system` + `styles/research-modern-multi.json`
   - **Multi-Algorithm Recognition / Pipeline Flowchart** → `multi-algo-fusion` + `styles/engineering-slate-blue.json`
   - **Field-Edge-Cloud Swimlane Workflow** → `edge-cloud-swimlane` + `styles/engineering-slate-blue.json`
3. Check `components/` (reusable SVG blocks: `mlp-network.svg`, `gru-cell.svg`, `coord-3d.svg`) and `assets/assets_index.json` (3D equipment renders such as `drone-quadcopter-3d`) to avoid drawing complex hardware from scratch.

### Step 2 — Generate Structured HTML+CSS+SVG Canvas
- Always load the matched `patterns/<category>/<id>/blueprint.html` as the structural skeleton.
- Obey strict **Publication Quality Rules**:
  1. **Zero text clipping / zero overlap**: use CSS Grid/Flexbox for containers; never rely on fragile absolute positioning for multi-line Chinese/English labels.
  2. **Consistent visual hierarchy & Dual-Density Readability**:
     - **Paper / Grant Mode (`1600×900`)**: for journal figures & NSFC proposals read up close (Section Header 18–22px bold, Module Title 14–16px bold, Detail Node 12–13px).
     - **Presentation / Projector Mode (`1520×585` matching 2.60:1 PPTX canvas, mandatory for figures embedded inside PPTX)**: optimized for 20–30s audience visual psychology and zero left/right dead whitespace — fill the PPTX main canvas edge-to-edge (`12.73 × 4.90 in`), set **Executive Takeaway ("核心设计") ≥ 20pt bold**, keep **Module Titles 15.5–17px bold, Body Keywords 13–14.5px**, never repeat the same photo/visual across multiple slides (anti-habituation), and keep PPTX table/card text **≥13.5pt**.
     - **60-30-10 White-Dominant Color Restraint (Template Standard)**: 60% white/whisper-gray (`#FFFFFF`, `#F3F7FA`, `#EDF4F9`), 30% deep academic navy/slate (`#002060`, `#173D61`, `#2E5C87`), and 10% single crimson focal accent (`#C00000`) — never stack 4–5 bright rainbow header bars on one slide.
     - **PPTX Native Polish**: always write explicit East-Asian XML (`<a:ea typeface="Microsoft YaHei"/>`) so PowerPoint never degrades Chinese text to SimSun, always strip default shape drop-shadows (`<a:effectLst/>`), and preserve exact `0 EMU` height/width on horizontal/vertical lines (`convert_line` zero-EMU rule) so straight connectors never skew diagonally.
     - **Wireframe-First Habit**: for complex diagrams, sketch 1–2 concise text wireframe options first, verify balanced spacing and **≥28–32px explicit arrow shaft corridors** (never crush gaps down to disembodied triangles), then compile.
  3. **Typography stack**: `"Microsoft YaHei", "PingFang SC", "Noto Sans SC", "Segoe UI", Arial, sans-serif`; math variables in italic serif (`Times New Roman`, Georgia).
  4. **Explicit Zero-Offset Orthogonal Arrows (`components/connectors.js`)**:
     - **NEVER hardcode SVG overlay arrow pixel coordinates** over CSS Grid/Flex cards (drift causes misaligned or floating arrows).
     - Load `components/connectors.js` and declare logical edges via `SciConnectors.draw([{ from, fromSide, fromFrac, to, toSide, toFrac, color, dashed, label }])`: it computes exact sub-pixel anchors via `getBoundingClientRect()`, routes smooth rounded orthogonal elbows, separates multi-port edges cleanly, and centers pill labels automatically.
     - Anchor inputs strictly on Left/Top and outputs on Right/Bottom; use solid strokes for data/control pipelines and dashed strokes for feedback/isolation/safety gates.
  5. **Golden-Ratio Proportions & Quantitative Sub-Panels (Nature / Science Robotics Standard)**:
     - Avoid uniform equal-width text boxes (`1fr 1fr 1fr`) with dead vertical whitespace. Allocate space by information weight (**62/38 Golden Ratio split** between primary architecture and secondary proof/visual panels) and label sub-panels with crisp lowercase bold **`a`, `b`, `c`**.
     - Whenever experimental telemetry or scheduling data exists, pair schematic flowcharts with **real quantitative sub-charts** (polar coverage clocks, aligned lifecycle Gantt timelines, clearance/safety audit curves) rather than pure text cards.
  5. **Color discipline**: strictly use HEX tokens from `styles/*.json`; keep canvas background pure `#FFFFFF` and card fills low-saturation tints (`#EEF5FC`, `#FDF2EC`, `#F4F8FC`, `#EFF6EB`).
  6. **Information density balance**: 8–12% breathing whitespace; group sibling nodes inside subtle dashed (`1.5px dashed`) or solid (`1.5px solid`) containers.

### Step 3 — Render & Visual Self-Check (Local Agent Mode)
Run:
```bash
python scripts/render_figure.py <input.html> --out <output.png> --width 1600 --height 900 --scale 2
```
- Verify the rendered PNG exists, has expected dimensions, and visually inspect (when vision is available) for:
  - Truncated Chinese characters or broken wrapping
  - Overlapping arrows or badges
  - Unbalanced bottom/right margins
- Fix and re-render until publication-ready (max 2 self-correction rounds).

---

## 3. Standard Academic & Award PPTX Workflow (Slides)

Never paste a whole slide as a flat raster image! Use the **Hybrid Native Architecture**:
- **Native editable PPTX elements** (via `scripts/build_pptx.py` + `python-pptx`): slide header bar, section badge, gray highlighted executive summary band with red bold keywords, cards, benchmark comparison tables, bullet points, and bottom takeaway conclusion banner.
- **High-DPI embedded visual panels**: complex inner architecture diagrams, 3D equipment renders (`assets/images/`), or experiment photos embedded into designated image slots.

### Supported Slide Templates (`patterns/slides/`)
1. `innovation-2col-bridge`: Left hardware stack + center bridge badge + right dual software stack + bottom conclusion banner.
2. `innovation-arch-platform`: Left multi-layer architecture diagram slot + right platform visual showcase + bottom conclusion banner.
3. `showcase-3card`: 3 equal framed showcase cards (hardware device / software UI / dataset or experiment matrix) + bottom conclusion.
4. `benchmark-table`: Structured technical superiority comparison table (Index / Metric / Foreign Benchmark / Domestic Benchmark / This Project / Highlighted Rating).
5. `hub-spoke-5case`: Central core system oval/badge surrounded by 5 application case cards with bullet points & photo slots.

### Build Command
Create a `deck.json` following `examples/sample_deck.json` and run:
```bash
python scripts/build_pptx.py <deck.json> --out <output.pptx>
```

---

## 4. Knowledge Ingestion Workflow (Adding New Diagrams)

When the user drops new reference images or `.pptx` files into `inbox/`:
1. **Desensitize first**: replace confidential institutional names, project codes, military/sensitive labels, or private data with clean generic scientific placeholders before creating templates in `patterns/`.
2. Extract layout topology, HEX palette, typography, and slot schema.
3. Run `python scripts/ingest.py --name <pattern-id> --category <roadmap|architecture|flowchart|slides> --title "<Title>"` to scaffold the pattern folder and rebuild `catalog/index.json` and `README.md` gallery.

---

## 5. MCP Integration (Optional for Large Catalogs)

If the client supports MCP (Claude Desktop, Claude Code, Antigravity, Cursor, Gemini CLI, Cline), register `mcp_server/server.py` (stdio) to access:
- `search_patterns(query, category)`
- `get_pattern_blueprint(pattern_id)`
- `get_style_tokens(style_id)`
- `search_assets(query)`
- `render_figure(html_content, out_path, width, height)`
- `build_pptx_from_spec(deck_spec, out_path)`
