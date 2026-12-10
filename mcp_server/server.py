#!/usr/bin/env python3
"""
Model-Agnostic MCP Server (stdio JSON-RPC 2.0) for `sci-diagram-pptx`

Zero external MCP SDK dependency — runs on standard Python 3.10+ across
Claude Desktop, Claude Code, Antigravity, Cursor, Gemini CLI, and Cline (DeepSeek/GPT).
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SERVER_INFO = {"name": "sci-diagram-pptx", "version": "1.0.0"}

TOOLS = [
    {
        "name": "search_patterns",
        "description": "Search scientific diagram and PPTX slide patterns by keyword or category (roadmap, architecture, flowchart, slides).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Keywords in Chinese or English (e.g., '国自然', '五层架构', '对标表', 'swimlane')."},
                "category": {"type": "string", "enum": ["roadmap", "architecture", "flowchart", "slides"]},
            },
        },
    },
    {
        "name": "get_pattern_blueprint",
        "description": "Return the full meta.yaml and reusable blueprint (HTML or slide_spec.json) for a specific pattern ID.",
        "inputSchema": {
            "type": "object",
            "properties": {"pattern_id": {"type": "string"}},
            "required": ["pattern_id"],
        },
    },
    {
        "name": "get_style_tokens",
        "description": "Return exact HEX color palette and typography tokens for a style ID (nsfc-roadmap, award-report-redblue, engineering-slate-blue, research-modern-multi).",
        "inputSchema": {
            "type": "object",
            "properties": {"style_id": {"type": "string"}},
            "required": ["style_id"],
        },
    },
    {
        "name": "search_assets",
        "description": "Search available 3D hardware PNG assets and reusable SVG scientific components (MLP, GRU, 3D coordinate transform).",
        "inputSchema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
        },
    },
    {
        "name": "render_figure",
        "description": "Render an HTML/CSS/SVG diagram string to a high-DPI PNG or vector PDF on disk.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "html_content": {"type": "string"},
                "out_path": {"type": "string"},
                "width": {"type": "integer", "default": 1600},
                "height": {"type": "integer", "default": 900},
                "scale": {"type": "number", "default": 2.0},
            },
            "required": ["html_content", "out_path"],
        },
    },
    {
        "name": "build_pptx",
        "description": "Compile a Slide Deck JSON object into a native editable 16:9 .pptx presentation.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "deck_spec": {"type": "object"},
                "out_path": {"type": "string"},
            },
            "required": ["deck_spec", "out_path"],
        },
    },
]


def load_index() -> dict:
    return json.loads((REPO_ROOT / "catalog" / "index.json").read_text(encoding="utf-8"))


def handle_tool(name: str, args: dict) -> str:
    idx = load_index()

    if name == "search_patterns":
        q = (args.get("query") or "").lower().strip()
        cat = args.get("category")
        matches = []
        for p in idx["patterns"]:
            if cat and p["category"] != cat:
                continue
            hay = " ".join([p["id"], p["title"], p["topology"], p["style"], " ".join(p.get("best_for", []))]).lower()
            if not q or all(tok in hay for tok in q.split()):
                matches.append(p)
        return json.dumps(matches or idx["patterns"], ensure_ascii=False, indent=2)

    if name == "get_pattern_blueprint":
        pid = args["pattern_id"]
        for p in idx["patterns"]:
            if p["id"] == pid:
                bp_path = REPO_ROOT / p["blueprint"]
                meta_path = REPO_ROOT / p["meta_path"]
                return json.dumps(
                    {
                        "pattern": p,
                        "meta_yaml": meta_path.read_text(encoding="utf-8"),
                        "blueprint_content": bp_path.read_text(encoding="utf-8"),
                    },
                    ensure_ascii=False,
                    indent=2,
                )
        raise ValueError(f"Pattern not found: {pid}")

    if name == "get_style_tokens":
        sid = args["style_id"]
        sp = REPO_ROOT / "styles" / f"{sid}.json"
        if not sp.is_file():
            raise ValueError(f"Style not found: {sid}")
        return sp.read_text(encoding="utf-8")

    if name == "search_assets":
        q = (args.get("query") or "").lower().strip()
        res = {"assets": [], "svg_components": []}
        for bucket in ("assets", "svg_components"):
            for item in idx.get(bucket, []):
                hay = " ".join([item["id"], item["description"], " ".join(item.get("tags", []))]).lower()
                if not q or q in hay:
                    res[bucket].append(item)
        return json.dumps(res, ensure_ascii=False, indent=2)

    if name == "render_figure":
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
            f.write(args["html_content"])
            tmp_html = Path(f.name)
        try:
            cmd = [
                sys.executable,
                str(REPO_ROOT / "scripts" / "render_figure.py"),
                str(tmp_html),
                "--out",
                args["out_path"],
                "--width",
                str(args.get("width", 1600)),
                "--height",
                str(args.get("height", 900)),
                "--scale",
                str(args.get("scale", 2.0)),
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return proc.stdout.strip()
        finally:
            tmp_html.unlink(missing_ok=True)

    if name == "build_pptx":
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(args["deck_spec"], f, ensure_ascii=False)
            tmp_json = Path(f.name)
        try:
            cmd = [
                sys.executable,
                str(REPO_ROOT / "scripts" / "build_pptx.py"),
                str(tmp_json),
                "--out",
                args["out_path"],
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return proc.stdout.strip()
        finally:
            tmp_json.unlink(missing_ok=True)

    raise ValueError(f"Unknown tool: {name}")


def send(obj: dict):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue

        req_id = req.get("id")
        method = req.get("method")

        if method == "initialize":
            send({
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "serverInfo": SERVER_INFO,
                    "capabilities": {"tools": {}},
                },
            })
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            send({"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            params = req.get("params", {})
            try:
                text = handle_tool(params.get("name", ""), params.get("arguments", {}))
                send({
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"content": [{"type": "text", "text": text}]},
                })
            except Exception as exc:
                send({
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"isError": True, "content": [{"type": "text", "text": str(exc)}]},
                })
        elif req_id is not None:
            send({"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}})


if __name__ == "__main__":
    main()
