/**
 * Zero-Offset DOM Auto-Connector SVG Engine (`connectors.js`)
 * Part of `sci-diagram-pptx` (photo-images)
 *
 * Computes exact sub-pixel anchor points from live DOM `getBoundingClientRect()`
 * and draws crisp orthogonal rounded-elbow or straight SVG connectors with
 * exact-tangent arrowheads and auto-centered floating pill labels.
 */
(function (global) {
  const NS = "http://www.w3.org/2000/svg";

  function ensureSvg(svgId) {
    let svg = document.getElementById(svgId);
    if (!svg) {
      svg = document.createElementNS(NS, "svg");
      svg.id = svgId;
      svg.style.position = "absolute";
      svg.style.inset = "0";
      svg.style.width = "100%";
      svg.style.height = "100%";
      svg.style.pointerEvents = "none";
      svg.style.zIndex = "20";
      document.body.appendChild(svg);
    }
    const w = document.body.clientWidth;
    const h = document.body.clientHeight;
    svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
    svg.innerHTML = "";
    const defs = document.createElementNS(NS, "defs");
    svg.appendChild(defs);
    return { svg, defs };
  }

  function getMarker(defs, color) {
    const id = "arr_" + color.replace(/[^a-zA-Z0-9]/g, "");
    if (!defs.querySelector("#" + id)) {
      const m = document.createElementNS(NS, "marker");
      m.setAttribute("id", id);
      m.setAttribute("viewBox", "0 0 10 10");
      m.setAttribute("refX", "8.4");
      m.setAttribute("refY", "5");
      m.setAttribute("markerWidth", "5.6");
      m.setAttribute("markerHeight", "5.6");
      m.setAttribute("orient", "auto");
      const p = document.createElementNS(NS, "path");
      p.setAttribute("d", "M 0.8 1.5 L 9.0 5 L 0.8 8.5 L 2.4 5 Z");
      p.setAttribute("fill", color);
      m.appendChild(p);
      defs.appendChild(m);
    }
    return `url(#${id})`;
  }

  function anchorPoint(el, side, frac = 0.5, gap = 0) {
    const r = el.getBoundingClientRect();
    const br = document.body.getBoundingClientRect();
    const left = r.left - br.left;
    const top = r.top - br.top;
    const w = r.width;
    const h = r.height;
    switch (side) {
      case "right":  return { x: left + w + gap, y: top + h * frac };
      case "left":   return { x: left - gap,     y: top + h * frac };
      case "bottom": return { x: left + w * frac, y: top + h + gap };
      case "top":    return { x: left + w * frac, y: top - gap };
      default:       return { x: left + w / 2,    y: top + h / 2 };
    }
  }

  function buildRoundedPolyline(pts, radius = 8) {
    if (pts.length < 2) return "";
    // Remove duplicate consecutive points
    const clean = [pts[0]];
    for (let i = 1; i < pts.length; i++) {
      const prev = clean[clean.length - 1];
      if (Math.hypot(pts[i].x - prev.x, pts[i].y - prev.y) > 0.8) clean.push(pts[i]);
    }
    if (clean.length === 2) {
      return `M ${clean[0].x.toFixed(1)} ${clean[0].y.toFixed(1)} L ${clean[1].x.toFixed(1)} ${clean[1].y.toFixed(1)}`;
    }
    let d = `M ${clean[0].x.toFixed(1)} ${clean[0].y.toFixed(1)}`;
    for (let i = 1; i < clean.length - 1; i++) {
      const p0 = clean[i - 1], p1 = clean[i], p2 = clean[i + 1];
      const v1x = p0.x - p1.x, v1y = p0.y - p1.y;
      const v2x = p2.x - p1.x, v2y = p2.y - p1.y;
      const d1 = Math.hypot(v1x, v1y), d2 = Math.hypot(v2x, v2y);
      const r = Math.min(radius, d1 * 0.45, d2 * 0.45);
      const a = { x: p1.x + (v1x / d1) * r, y: p1.y + (v1y / d1) * r };
      const b = { x: p1.x + (v2x / d2) * r, y: p1.y + (v2y / d2) * r };
      d += ` L ${a.x.toFixed(1)} ${a.y.toFixed(1)} Q ${p1.x.toFixed(1)} ${p1.y.toFixed(1)} ${b.x.toFixed(1)} ${b.y.toFixed(1)}`;
    }
    const last = clean[clean.length - 1];
    d += ` L ${last.x.toFixed(1)} ${last.y.toFixed(1)}`;
    return d;
  }

  function routePoints(p1, s1, p2, s2, opts = {}) {
    const mode = opts.mode || "ortho";
    if (mode === "straight") return [p1, p2];

    const stub = opts.stub ?? 16;
    const isH1 = (s1 === "left" || s1 === "right");
    const isH2 = (s2 === "left" || s2 === "right");

    // Horizontal to Horizontal
    if (isH1 && isH2) {
      if (Math.abs(p1.y - p2.y) < 1.5) return [p1, p2];
      const midX = opts.midX !== undefined ? opts.midX : p1.x + (p2.x - p1.x) * (opts.split ?? 0.5);
      return [p1, { x: midX, y: p1.y }, { x: midX, y: p2.y }, p2];
    }
    // Vertical to Vertical
    if (!isH1 && !isH2) {
      if (Math.abs(p1.x - p2.x) < 1.5) return [p1, p2];
      const midY = opts.midY !== undefined ? opts.midY : p1.y + (p2.y - p1.y) * (opts.split ?? 0.5);
      return [p1, { x: p1.x, y: midY }, { x: p2.x, y: midY }, p2];
    }
    // Horizontal to Vertical (single clean L-bend)
    if (isH1 && !isH2) {
      if (opts.viaX !== undefined) {
        return [p1, { x: opts.viaX, y: p1.y }, { x: opts.viaX, y: p2.y - (s2 === "top" ? stub : -stub) }, { x: p2.x, y: p2.y - (s2 === "top" ? stub : -stub) }, p2];
      }
      return [p1, { x: p2.x, y: p1.y }, p2];
    }
    // Vertical to Horizontal (single clean L-bend)
    return [p1, { x: p1.x, y: p2.y }, p2];
  }

  function drawConnections(specs, svgId = "auto-conn-svg") {
    const { svg, defs } = ensureSvg(svgId);
    for (const c of specs) {
      const fromEl = document.getElementById(c.from);
      const toEl = document.getElementById(c.to);
      if (!fromEl || !toEl) continue;

      const color = c.color || "#2C4D75";
      const width = c.width || 2.4;
      const p1 = anchorPoint(fromEl, c.fromSide, c.fromFrac ?? 0.5, c.startGap ?? 0);
      const p2 = anchorPoint(toEl, c.toSide, c.toFrac ?? 0.5, c.endGap ?? 3);

      const pts = c.waypoints
        ? [p1, ...c.waypoints, p2]
        : routePoints(p1, c.fromSide, p2, c.toSide, c);
      const d = buildRoundedPolyline(pts, c.radius ?? 8);

      const path = document.createElementNS(NS, "path");
      path.setAttribute("d", d);
      path.setAttribute("fill", "none");
      path.setAttribute("stroke", color);
      path.setAttribute("stroke-width", String(width));
      path.setAttribute("stroke-linecap", "round");
      path.setAttribute("stroke-linejoin", "round");
      if (c.dashed) path.setAttribute("stroke-dasharray", c.dashed === true ? "6 4" : c.dashed);
      if (c.arrow !== false) path.setAttribute("marker-end", getMarker(defs, color));
      svg.appendChild(path);

      // Optional floating pill label
      if (c.label) {
        let lx, ly;
        if (c.labelAt) {
          lx = c.labelAt.x; ly = c.labelAt.y;
        } else {
          // Pick longest segment midpoint
          let bestLen = -1;
          lx = (p1.x + p2.x) / 2; ly = (p1.y + p2.y) / 2;
          for (let i = 0; i < pts.length - 1; i++) {
            const segLen = Math.hypot(pts[i + 1].x - pts[i].x, pts[i + 1].y - pts[i].y);
            if (segLen > bestLen) {
              bestLen = segLen;
              lx = (pts[i].x + pts[i + 1].x) / 2;
              ly = (pts[i].y + pts[i + 1].y) / 2;
            }
          }
          if (c.labelOffset) { lx += c.labelOffset.x || 0; ly += c.labelOffset.y || 0; }
        }
        const g = document.createElementNS(NS, "g");
        const txt = document.createElementNS(NS, "text");
        txt.setAttribute("x", lx.toFixed(1));
        txt.setAttribute("y", (ly + 4.5).toFixed(1));
        txt.setAttribute("text-anchor", "middle");
        txt.setAttribute("font-family", '"Microsoft YaHei", "Segoe UI", sans-serif');
        txt.setAttribute("font-size", String(c.labelSize || 12.5));
        txt.setAttribute("font-weight", "800");
        txt.setAttribute("fill", c.labelColor || color);
        txt.textContent = c.label;
        svg.appendChild(txt);
        const bb = txt.getBBox();
        svg.removeChild(txt);

        const padX = 8, padY = 3;
        const rect = document.createElementNS(NS, "rect");
        rect.setAttribute("x", (bb.x - padX).toFixed(1));
        rect.setAttribute("y", (bb.y - padY).toFixed(1));
        rect.setAttribute("width", (bb.width + padX * 2).toFixed(1));
        rect.setAttribute("height", (bb.height + padY * 2).toFixed(1));
        rect.setAttribute("rx", "9");
        rect.setAttribute("fill", c.labelBg || "#FFFFFF");
        rect.setAttribute("stroke", color);
        rect.setAttribute("stroke-width", "1.3");
        g.appendChild(rect);
        g.appendChild(txt);
        svg.appendChild(g);
      }
    }
  }

  global.SciConnectors = { draw: drawConnections };
})(window);
