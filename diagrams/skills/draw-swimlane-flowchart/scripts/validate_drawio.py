#!/usr/bin/env python3
"""Validate a draw.io swimlane flowchart against the draw-swimlane-flowchart rules.

Checks structure (layers, single start), geometry (grid, fixed sizes, lane margins,
60px spacing, title block), connector routing (explicit points, waypoints, exit/entry
direction, nodes in the path, routing-line offsets, crossings and jumps), labels
(anchor, alignment, collisions), notes (layer, size, 20px gap, overlaps) and
estimated text clipping.

Exact rule violations are errors. Heuristics (text fit, label collisions) and
"should" rules are warnings. Always confirm the result visually with a PNG export.

Exit codes: 0 = passed, 1 = rule violations found, 2 = usage, file or XML error.
"""

from __future__ import annotations

import argparse
import base64
import json
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Optional

GRID = 10
GAP = 60
NOTE_GAP = 20
TITLE_GAP = 20
EPS = 0.5
NODE_SIZES = {"action": (120, 60), "decision": (60, 60), "terminal": (120, 40)}
NOTE_WIDTH = 200
NOTE_HEIGHTS = (60, 80, 100)
DECISION_MAX_LINES = 3

# Label alignment by direction of the first segment leaving the source.
LABEL_ALIGN = {
    "right": ("left", "bottom"),
    "down": ("left", "top"),
    "left": ("right", "top"),
    "up": ("right", "bottom"),
}
OUTWARD = {"left": "left", "right": "right", "top": "up", "bottom": "down"}
INWARD = {"left": "right", "right": "left", "top": "down", "bottom": "up"}

# Text metrics calibrated against draw.io desktop PNG exports (Helvetica).
CHAR_FACTOR = 0.45  # average glyph advance / font size
BOLD_FACTOR = 0.5
LINE_FACTOR = 1.2
HEADINGS = {"h1": (2.0, 0.67), "h2": (1.5, 0.83), "h3": (1.17, 1.0)}
FIRST_HEADING_EXTRA = 5


Point = tuple[float, float]


# --------------------------------------------------------------------------- model


@dataclass(frozen=True)
class Rect:
    x: float
    y: float
    w: float
    h: float

    @property
    def r(self) -> float:
        return self.x + self.w

    @property
    def b(self) -> float:
        return self.y + self.h

    @property
    def cx(self) -> float:
        return self.x + self.w / 2

    def gaps(self, o: "Rect") -> tuple[float, float]:
        """Edge-to-edge separation on each axis (negative = overlapping projections)."""
        return max(o.x - self.r, self.x - o.r), max(o.y - self.b, self.y - o.b)

    def overlaps(self, o: "Rect") -> bool:
        dx, dy = self.gaps(o)
        return dx < -EPS and dy < -EPS

    def hit_by(self, p: Point, q: Point) -> bool:
        """True if the axis-aligned segment p-q passes through this rectangle's interior."""
        if p[0] == q[0]:
            y1, y2 = sorted((p[1], q[1]))
            return self.x + EPS < p[0] < self.r - EPS and min(y2, self.b) - max(y1, self.y) > EPS
        if p[1] == q[1]:
            x1, x2 = sorted((p[0], q[0]))
            return self.y + EPS < p[1] < self.b - EPS and min(x2, self.r) - max(x1, self.x) > EPS
        return False

    def fmt(self) -> str:
        return f"({fmt(self.x)},{fmt(self.y)} {fmt(self.w)}x{fmt(self.h)})"


@dataclass
class Cell:
    id: str
    parent: Optional[str]
    value: str
    raw_style: str
    style: dict
    vertex: bool
    edge: bool
    source: Optional[str]
    target: Optional[str]
    geom: Optional[ET.Element]
    order: int
    kind: str = ""
    rect: Optional[Rect] = None
    lane: Optional[str] = None


@dataclass
class Route:
    edge: Cell
    points: list
    exit_side: Optional[str]
    entry_side: Optional[str]
    has_waypoints: bool

    @property
    def segments(self) -> list:
        return list(zip(self.points, self.points[1:]))


@dataclass
class Report:
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    prefix: str = ""

    def error(self, code: str, cell: Optional[str], msg: str) -> None:
        self.errors.append({"code": code, "cell": cell, "message": self.prefix + msg})

    def warn(self, code: str, cell: Optional[str], msg: str) -> None:
        self.warnings.append({"code": code, "cell": cell, "message": self.prefix + msg})


def fmt(v: float) -> str:
    return str(int(v)) if float(v).is_integer() else f"{v:.1f}"


def parse_style(style: str) -> dict:
    out = {}
    for item in (style or "").split(";"):
        item = item.strip()
        if not item:
            continue
        if "=" in item:
            k, v = item.split("=", 1)
            out[k.strip()] = v.strip()
        else:
            out[item] = "true"
    return out


def num(value: Optional[str], default: float = 0.0) -> float:
    try:
        return float(value) if value is not None else default
    except ValueError:
        return default


def direction(p: Point, q: Point) -> Optional[str]:
    if p[0] == q[0] and p[1] != q[1]:
        return "down" if q[1] > p[1] else "up"
    if p[1] == q[1] and p[0] != q[0]:
        return "right" if q[0] > p[0] else "left"
    return None


def side_of(fx: float, fy: float) -> Optional[str]:
    if fx == 0 and fy == 0.5:
        return "left"
    if fx == 1 and fy == 0.5:
        return "right"
    if fy == 0 and fx == 0.5:
        return "top"
    if fy == 1 and fx == 0.5:
        return "bottom"
    return None


# --------------------------------------------------------------------------- text estimation


class _Blocks(HTMLParser):
    BLOCK = {"h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "div"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocks: list = []
        self.tag = ""
        self.buf: list = []

    def _flush(self) -> None:
        text = "".join(self.buf)
        if text.strip():
            self.blocks.append((self.tag, text))
        self.buf = []

    def handle_starttag(self, tag, attrs):
        if tag in self.BLOCK:
            self._flush()
            self.tag = tag
        elif tag == "br":
            self.buf.append("\n")

    def handle_endtag(self, tag):
        if tag in self.BLOCK:
            self._flush()
            self.tag = ""

    def handle_data(self, data):
        self.buf.append(data)


def text_blocks(value: str, is_html: bool) -> list:
    if not is_html:
        return [("", value)] if value.strip() else []
    parser = _Blocks()
    parser.feed(value)
    parser.close()
    parser._flush()
    return parser.blocks


def wrapped_lines(text: str, width: float, char_w: float) -> int:
    lines = 0
    for hard in text.split("\n"):
        words = hard.split()
        if not words:
            lines += 1
            continue
        lines += 1
        cur = 0.0
        for word in words:
            wl = len(word) * char_w
            if cur == 0:
                cur = wl
            elif cur + char_w + wl <= width:
                cur += char_w + wl
            else:
                lines += 1
                cur = wl
            while cur > width:
                lines += 1
                cur -= width
    return lines


def text_line_count(value: str, width: float, font: float, is_html: bool) -> int:
    return sum(wrapped_lines(t, width, font * CHAR_FACTOR) for _, t in text_blocks(value, is_html))


def text_block_height(value: str, width: float, font: float, is_html: bool) -> float:
    """Estimated rendered height of a text cell (headings and paragraphs with collapsed margins)."""
    y = 2.0
    prev_margin = None
    for tag, text in text_blocks(value, is_html):
        if tag in HEADINGS:
            scale, m = HEADINGS[tag]
            size, factor = font * scale, BOLD_FACTOR
            margin = size * m
            extra = FIRST_HEADING_EXTRA if prev_margin is None else 0
        else:
            size, factor = font, CHAR_FACTOR
            margin = font if tag == "p" else 0
            extra = 0
        y += (margin if prev_margin is None else max(prev_margin, margin)) + extra
        y += wrapped_lines(text, width - 4, size * factor) * size * LINE_FACTOR
        prev_margin = margin
    return y + 3


# --------------------------------------------------------------------------- loading


def load_models(path: Path) -> list:
    root = ET.parse(path).getroot()
    if root.tag == "mxGraphModel":
        return [("", root)]
    models = []
    for diagram in root.iter("diagram"):
        name = diagram.get("name", diagram.get("id", ""))
        model = diagram.find("mxGraphModel")
        if model is None and (diagram.text or "").strip():
            raw = zlib.decompress(base64.b64decode(diagram.text.strip()), -15).decode("utf-8")
            model = ET.fromstring(urllib.parse.unquote(raw))
        if model is not None:
            models.append((name, model))
    return models


def read_cells(model: ET.Element) -> list:
    container = model.find("root")
    if container is None:
        return []
    cells = []
    for i, el in enumerate(container):
        if el.tag == "mxCell":
            mx, cid, value = el, el.get("id"), el.get("value", "")
        elif el.tag in ("object", "UserObject"):
            mx, cid, value = el.find("mxCell"), el.get("id"), el.get("label", "")
            if mx is None:
                continue
        else:
            continue
        style = mx.get("style", "")
        cells.append(
            Cell(
                id=cid or f"<anonymous #{i}>",
                parent=mx.get("parent"),
                value=value or "",
                raw_style=style,
                style=parse_style(style),
                vertex=mx.get("vertex") == "1",
                edge=mx.get("edge") == "1",
                source=mx.get("source"),
                target=mx.get("target"),
                geom=mx.find("mxGeometry"),
                order=i,
            )
        )
    return cells


# --------------------------------------------------------------------------- validation


def validate_model(cells: list, model: ET.Element, rep: Report) -> None:
    by_id = {c.id: c for c in cells}
    layers = [c for c in cells if c.parent == "0"]
    layer_ids = {c.id for c in layers} | {"0"}

    if model.get("gridSize", "10") != "10":
        rep.warn("grid-size", None, f"gridSize is '{model.get('gridSize')}'; use 10.")

    # ---- layers
    notes_layer = next(
        (c for c in layers if c.id == "layer_notes" or "notes" in (c.value or "").lower()), None
    )
    for layer in layers:
        if layer.vertex or layer.style:
            rep.warn(
                "layer-vertex", layer.id,
                f"Layer '{layer.id}' has vertex=\"1\" or a style. Layers must be plain "
                f"<mxCell id=\"...\" value=\"...\" parent=\"0\" />; otherwise draw.io renders the value as a stray label.",
            )
    if notes_layer is None:
        rep.error("notes-layer", None, "No Notes layer (id='layer_notes', parent='0') found.")
    elif "1" in by_id and notes_layer.order < by_id["1"].order:
        rep.error("notes-layer", notes_layer.id, "Notes layer must come after layer '1' in the XML so notes render on top.")

    # ---- classify
    for c in cells:
        s = c.style
        if c.id in layer_ids:
            c.kind = "layer"
        elif c.edge:
            on_notes = notes_layer is not None and c.parent == notes_layer.id
            c.kind = "note_edge" if on_notes or s.get("dashed") == "1" or s.get("strokeColor") == "#d6b656" else "flow"
        elif not c.vertex:
            c.kind = "other"
        elif "swimlane" in s:
            c.kind = "pool" if s.get("startSize") == "0" or s.get("childLayout") == "stackLayout" else "lane"
        elif s.get("shape") == "note":
            c.kind = "note"
        elif "text" in s:
            c.kind = "text"
        elif "rhombus" in s:
            c.kind = "decision"
        elif s.get("arcSize") == "50" or (s.get("rounded") == "1" and s.get("fillColor") in ("#dae8fc", "#d5e8d4", "#f8cecc")):
            c.kind = "terminal"
        elif s.get("rounded", "0") == "0" and s.get("fillColor") == "#f5f5f5":
            c.kind = "action"
        else:
            c.kind = "unknown"

    # ---- absolute geometry
    pools = [c for c in cells if c.kind == "pool"]
    lane_x_override: dict = {}
    for pool in pools:
        if pool.style.get("childLayout") == "stackLayout" and pool.style.get("horizontalStack", "1") != "0":
            x = 0.0
            for lane in (c for c in cells if c.parent == pool.id and c.kind == "lane"):
                gx = num(lane.geom.get("x")) if lane.geom is not None else 0
                if abs(gx - x) > EPS:
                    rep.warn("lane-x", lane.id, f"Lane x={fmt(gx)} but the pool's stack layout places it at x={fmt(x)}.")
                lane_x_override[lane.id] = x
                x += num(lane.geom.get("width")) if lane.geom is not None else 0

    origins: dict = {}

    def origin(cid: Optional[str]) -> Point:
        if cid is None or cid in layer_ids or cid not in by_id:
            return (0.0, 0.0)
        if cid not in origins:
            c = by_id[cid]
            px, py = origin(c.parent)
            gx = lane_x_override.get(cid, num(c.geom.get("x")) if c.geom is not None else 0)
            gy = num(c.geom.get("y")) if c.geom is not None else 0
            origins[cid] = (px + gx, py + gy)
        return origins[cid]

    for c in cells:
        if c.vertex and c.kind != "layer" and c.geom is not None:
            ox, oy = origin(c.parent)
            gx = lane_x_override.get(c.id, num(c.geom.get("x")))
            c.rect = Rect(ox + gx, oy + num(c.geom.get("y")), num(c.geom.get("width")), num(c.geom.get("height")))

    lanes = [c for c in cells if c.kind == "lane" and c.rect]
    nodes = [c for c in cells if c.kind in ("action", "decision", "terminal", "unknown") and c.rect]
    notes = [c for c in cells if c.kind == "note" and c.rect]
    texts = [c for c in cells if c.kind == "text" and c.rect]
    flows = [c for c in cells if c.kind == "flow"]
    note_edges = [c for c in cells if c.kind == "note_edge"]

    def lane_of(c: Cell) -> Optional[Cell]:
        p = by_id.get(c.parent or "")
        while p is not None:
            if p.kind == "lane":
                return p
            p = by_id.get(p.parent or "")
        return next((l for l in lanes if l.rect.x <= c.rect.cx <= l.rect.r and l.rect.y <= c.rect.y <= l.rect.b), None)

    for n in nodes:
        lane = lane_of(n)
        n.lane = lane.id if lane else None

    # ---- grid alignment
    for c in cells:
        if c.vertex and c.geom is not None and c.kind not in ("layer", "text"):
            for attr in ("x", "y", "width", "height"):
                v = c.geom.get(attr)
                if v is not None and num(v) % GRID:
                    rep.warn("grid", c.id, f"{attr}={v} is not on the 10px grid.")

    # ---- node sizes, styles and text fit
    starts = []
    for n in nodes:
        r = n.rect
        if n.kind == "unknown":
            rep.error(
                "unknown-shape", n.id,
                f"Unrecognised vertex {r.fmt()}. Use an action, decision, terminal, note or text block style. "
                "Containers, groups and legend boxes are not allowed: group by lane, move details into notes, "
                "and put a legend in a text block outside the pool.",
            )
            continue
        ew, eh = NODE_SIZES[n.kind]
        if (r.w, r.h) != (ew, eh):
            hint = (
                " If this is a container or legend box, remove it: group by lane, move details into notes,"
                " and put a legend in a text block outside the pool."
                if r.w > 2 * ew or r.h > 2 * eh else ""
            )
            rep.error("node-size", n.id, f"{n.kind.capitalize()} must be {ew}x{eh} (found {fmt(r.w)}x{fmt(r.h)}).{hint}")
        if n.kind == "decision" and n.style.get("labelWidth") != "40":
            rep.error("decision-label-width", n.id, "Decision must set labelWidth=40 so text wraps inside the diamond.")
        if n.kind == "terminal" and n.style.get("fillColor") == "#dae8fc":
            starts.append(n)

        font = num(n.style.get("fontSize"), 12)
        is_html = n.style.get("html") == "1"
        if n.kind == "decision":
            lines = text_line_count(n.value, num(n.style.get("labelWidth"), 40), font, is_html)
            if lines > DECISION_MAX_LINES:
                rep.warn("text-fit", n.id, f"Decision text wraps to ~{lines} lines (max {DECISION_MAX_LINES}). Shorten it; move detail into a note.")
        else:
            lines = text_line_count(n.value, r.w - 4, font, is_html)
            cap = int((r.h - 4) // (font * LINE_FACTOR))
            if lines > cap:
                rep.warn("text-fit", n.id, f"Text wraps to ~{lines} lines but the node fits {cap}. Shorten it or move detail into a note; never resize the node.")

    if len(starts) != 1:
        rep.error("single-start", None, f"Exactly one start terminal (fillColor=#dae8fc) is required; found {len(starts)}.")

    # ---- pool, lanes and margins
    for pool in pools:
        if pool.value:
            rep.error("pool", pool.id, f"Pool must have an empty value (found '{pool.value}').")
        if pool.style.get("startSize") != "0":
            rep.error("pool", pool.id, "Pool must set startSize=0.")
        children = [l for l in lanes if l.parent == pool.id]
        if pool.rect and children:
            total = sum(l.rect.w for l in children)
            if abs(total - pool.rect.w) > EPS:
                rep.error("pool", pool.id, f"Pool width {fmt(pool.rect.w)} must equal the sum of lane widths ({fmt(total)}).")
            for l in children:
                if abs(l.rect.h - pool.rect.h) > EPS:
                    rep.error("pool", l.id, f"Lane height {fmt(l.rect.h)} must equal pool height {fmt(pool.rect.h)}.")

    lane_by_id = {l.id: l for l in lanes}
    for n in nodes:
        lane = lane_by_id.get(n.lane or "")
        if lane is None:
            rep.error("lane-margin", n.id, "Node is not inside a lane.")
            continue
        header = num(lane.style.get("startSize"), 30)
        r, lr = n.rect, lane.rect
        checks = [
            ("left edge", r.x - lr.x, GAP),
            ("right edge", lr.r - r.r, GAP),
            ("lane header", r.y - (lr.y + header), GAP),
            ("lane bottom", lr.b - r.b, GAP),
        ]
        for what, d, need in checks:
            if d < need - EPS:
                rep.error("lane-margin", n.id, f"Node is {fmt(d)}px from the {what} of lane '{lane.id}'; minimum is {need}px.")

    # ---- node spacing
    for i, a in enumerate(nodes):
        for b in nodes[i + 1:]:
            dx, dy = a.rect.gaps(b.rect)
            gap = max(dx, dy)
            if gap < GAP - EPS:
                rep.error("node-spacing", a.id, f"Nodes '{a.id}' and '{b.id}' are {fmt(gap)}px apart edge-to-edge; minimum is {GAP}px.")
            if a.lane == b.lane and dx < -EPS and abs(a.rect.cx - b.rect.cx) > EPS:
                rep.warn("column-drift", a.id, f"Nodes '{a.id}' and '{b.id}' share a column but their centre lines differ ({fmt(a.rect.cx)} vs {fmt(b.rect.cx)}).")

    # ---- title block and text blocks
    pool_rect = pools[0].rect if pools and pools[0].rect else None
    title = next((t for t in texts if "<h1" in t.value.lower() or "title" in t.id.lower()), None)
    if title is None:
        rep.warn("title", None, "No title block (text;html=1 cell with an <h1>) found above the pool.")
    elif pool_rect is not None:
        tr = title.rect
        if abs(tr.x - pool_rect.x) > EPS or abs(tr.w - pool_rect.w) > EPS:
            rep.warn("title", title.id, f"Title block should match the pool's x and width (x={fmt(pool_rect.x)}, width={fmt(pool_rect.w)}); found x={fmt(tr.x)}, width={fmt(tr.w)}.")
        if abs((pool_rect.y - tr.b) - TITLE_GAP) > EPS:
            rep.warn("title", title.id, f"Title block bottom should be {TITLE_GAP}px above the pool top; gap is {fmt(pool_rect.y - tr.b)}px.")
    for t in texts:
        need = text_block_height(t.value, t.rect.w, num(t.style.get("fontSize"), 12), t.style.get("html") == "1")
        if need > t.rect.h + EPS:
            clip = "is clipped (overflow=hidden)" if t.style.get("overflow") == "hidden" else "overflows its box"
            rep.warn("text-clip", t.id, f"Text needs ~{fmt(round(need))}px height but the block is {fmt(t.rect.h)}px, so it likely {clip}. Increase the height (grid-aligned) or shorten the text.")

    # ---- connector routes
    node_by_id = {n.id: n for n in nodes}
    routes: list = []
    for e in flows:
        s = e.style
        if e.parent != "1":
            rep.error("connector-parent", e.id, f"Flow connector parent='{e.parent}' must be '1' so waypoints are absolute.")
        src, tgt = node_by_id.get(e.source or ""), node_by_id.get(e.target or "")
        if src is None or tgt is None:
            rep.error("connector-ends", e.id, "Flow connector must have a source and target node.")
            continue
        missing = [k for k in ("exitX", "exitY", "entryX", "entryY") if k not in s]
        if missing:
            rep.error("connection-points", e.id, f"Missing {', '.join(missing)}; set explicit exit and entry points.")
            continue
        if s.get("exitPerimeter") != "0" or s.get("entryPerimeter") != "0":
            rep.warn("connection-points", e.id, "Set exitPerimeter=0 and entryPerimeter=0.")
        if s.get("edgeStyle") != "orthogonalEdgeStyle":
            rep.error("connector-style", e.id, "Flow connectors must use edgeStyle=orthogonalEdgeStyle.")

        fx, fy, tx, ty = (num(s.get(k)) for k in ("exitX", "exitY", "entryX", "entryY"))
        exit_side, entry_side = side_of(fx, fy), side_of(tx, ty)
        if exit_side is None or entry_side is None:
            rep.warn("connection-points", e.id, "Exit and entry points should be side midpoints (0.5,0 / 1,0.5 / 0.5,1 / 0,0.5).")
        sr, tr_ = src.rect, tgt.rect
        start = (sr.x + fx * sr.w + num(s.get("exitDx")), sr.y + fy * sr.h + num(s.get("exitDy")))
        end = (tr_.x + tx * tr_.w + num(s.get("entryDx")), tr_.y + ty * tr_.h + num(s.get("entryDy")))
        ox, oy = origin(e.parent)
        waypoints = []
        if e.geom is not None:
            arr = e.geom.find("Array[@as='points']")
            if arr is not None:
                waypoints = [(ox + num(p.get("x")), oy + num(p.get("y"))) for p in arr.findall("mxPoint")]
        for p in waypoints:
            if p[0] % GRID or p[1] % GRID:
                rep.warn("grid", e.id, f"Waypoint ({fmt(p[0])},{fmt(p[1])}) is not on the 10px grid.")
        pts = [start]
        for p in waypoints + [end]:
            if p != pts[-1]:
                pts.append(p)
        route = Route(e, pts, exit_side, entry_side, bool(waypoints))
        bad = [(p, q) for p, q in route.segments if direction(p, q) is None]
        if bad:
            if not waypoints:
                rep.error("waypoints", e.id, f"Exit ({fmt(start[0])},{fmt(start[1])}) and entry ({fmt(end[0])},{fmt(end[1])}) are not aligned. Add a waypoint at every bend; without them draw.io picks its own route.")
            else:
                p, q = bad[0]
                rep.error("waypoints", e.id, f"Segment ({fmt(p[0])},{fmt(p[1])})->({fmt(q[0])},{fmt(q[1])}) is diagonal. Consecutive points must share x or y; add a waypoint at the bend.")
            continue
        first, last = direction(*route.segments[0]), direction(*route.segments[-1])
        if exit_side and first != OUTWARD[exit_side]:
            rep.error("exit-direction", e.id, f"Leaves the {exit_side} side but the first segment goes {first}. draw.io adds a detour; route outward from the exit side.")
        if entry_side and last != INWARD[entry_side]:
            rep.error("entry-direction", e.id, f"Enters the {entry_side} side but the last segment goes {last}. Approach the entry side from outside the node.")
        routes.append(route)

    # ---- connectors through nodes
    for rt in routes:
        for p, q in rt.segments:
            for n in nodes:
                if n.rect.hit_by(p, q):
                    rep.error("connector-through-node", rt.edge.id, f"Segment ({fmt(p[0])},{fmt(p[1])})->({fmt(q[0])},{fmt(q[1])}) passes through node '{n.id}'.")

    # ---- routing-line offsets (interior segments of bypasses and loop-backs)
    interior = [(rt, p, q) for rt in routes for p, q in rt.segments[1:-1]]
    for rt, p, q in interior:
        if p[0] != q[0]:
            continue
        x, (y1, y2) = p[0], sorted((p[1], q[1]))
        for n in nodes:
            r = n.rect
            if min(y2, r.b) - max(y1, r.y) <= EPS:
                continue
            d = r.x - x if x <= r.x else x - r.r if x >= r.r else None
            if d is not None and d < GAP - EPS:
                rep.warn("routing-offset", rt.edge.id, f"Routing line at x={fmt(x)} runs {fmt(d)}px beside node '{n.id}'; keep routing lines {GAP}px from nodes.")
        for l in lanes:
            if l.rect.x < x < l.rect.r:
                d = min(x - l.rect.x, l.rect.r - x)
                if d < GAP - EPS:
                    rep.warn("routing-offset", rt.edge.id, f"Routing line at x={fmt(x)} is {fmt(d)}px from the edge of lane '{l.id}'; keep {GAP}px (widen the lane by {GAP}px per routing line).")
    for i, (ra, a1, a2) in enumerate(interior):
        for rb, b1, b2 in interior[i + 1:]:
            if ra.edge is rb.edge:
                continue
            da, db = direction(a1, a2), direction(b1, b2)
            if (da in ("up", "down")) != (db in ("up", "down")):
                continue
            ax = 0 if da in ("up", "down") else 1
            d = abs(a1[ax] - b1[ax])
            lo, hi = sorted((a1[1 - ax], a2[1 - ax])), sorted((b1[1 - ax], b2[1 - ax]))
            if min(lo[1], hi[1]) - max(lo[0], hi[0]) > EPS and EPS < d < GAP - EPS:
                rep.warn("routing-parallel", ra.edge.id, f"Parallel routing lines of '{ra.edge.id}' and '{rb.edge.id}' are {fmt(d)}px apart; keep {GAP}px.")

    # ---- crossings and line jumps (the connector later in the XML draws the jump)
    for i, ra in enumerate(routes):
        for rb in routes[i + 1:]:
            if ra.edge.source == rb.edge.source and ra.edge.style.get("exitX") == rb.edge.style.get("exitX") and ra.edge.style.get("exitY") == rb.edge.style.get("exitY"):
                continue
            for a1, a2 in ra.segments:
                for b1, b2 in rb.segments:
                    pair = ((a1, a2, ra), (b1, b2, rb))
                    h = next((s for s in pair if s[0][1] == s[1][1]), None)
                    v = next((s for s in pair if s[0][0] == s[1][0]), None)
                    if h is None or v is None:
                        continue
                    hx = sorted((h[0][0], h[1][0]))
                    vy = sorted((v[0][1], v[1][1]))
                    x, y = v[0][0], h[0][1]
                    if not (hx[0] + EPS < x < hx[1] - EPS and vy[0] + EPS < y < vy[1] - EPS):
                        continue
                    later = max((h, v), key=lambda s: s[2].edge.order)
                    at = f"({fmt(x)},{fmt(y)})"
                    if later[2].edge.style.get("jumpStyle", "none") == "none":
                        rep.warn("crossing", h[2].edge.id, f"Crosses '{v[2].edge.id}' at {at} without a jump. Set jumpStyle=arc on '{h[2].edge.id}' (horizontal segment) and place it after '{v[2].edge.id}' in the XML.")
                    elif later is v:
                        rep.warn("crossing", v[2].edge.id, f"The jump at {at} is drawn on the vertical segment of '{v[2].edge.id}'. Horizontal lines jump: move '{h[2].edge.id}' after '{v[2].edge.id}' in the XML and give it jumpStyle=arc.")

    # ---- labels
    labels: list = []
    for rt in routes:
        e = rt.edge
        text = e.value.strip()
        if not text:
            continue
        s = e.style
        x_attr = e.geom.get("x") if e.geom is not None else None
        if x_attr != "-1":
            rep.error("label-anchor", e.id, f"Labelled connector must anchor at its start with mxGeometry x=\"-1\" (found {x_attr!r}).")
        if s.get("labelBackgroundColor") != "none":
            rep.error("label-style", e.id, "Labelled connector must set labelBackgroundColor=none.")
        if s.get("fontSize") != "8":
            rep.warn("label-style", e.id, "Connector labels use fontSize=8.")
        first = direction(*rt.segments[0])
        want = LABEL_ALIGN.get(first or "")
        have = (s.get("align", "center"), s.get("verticalAlign", "middle"))
        if want and have != want:
            rep.error("label-align", e.id, f"First segment goes {first}; set align={want[0]};verticalAlign={want[1]} (found align={have[0]};verticalAlign={have[1]}).")
        font = num(s.get("fontSize"), 11)
        sp = num(s.get("spacing"), 2)
        w = len(text) * font * CHAR_FACTOR
        h = font * LINE_FACTOR
        ax, ay = rt.points[0]
        align, valign = want or have
        lx = ax + sp if align == "left" else ax - sp - w if align == "right" else ax - w / 2
        ly = ay - sp - h if valign == "bottom" else ay + sp if valign == "top" else ay - h / 2
        labels.append((e, Rect(lx, ly, w, h)))
    for i, (e, lr) in enumerate(labels):
        for n in nodes:
            if lr.overlaps(n.rect):
                rep.warn("label-collision", e.id, f"Label '{e.value}' likely overlaps node '{n.id}'.")
        for e2, lr2 in labels[i + 1:]:
            if lr.overlaps(lr2):
                rep.warn("label-collision", e.id, f"Label '{e.value}' likely overlaps the label of '{e2.id}'.")

    # ---- entry sides: one connector per side while another side is free
    used: dict = {}
    incoming: dict = {}
    for rt in routes:
        used.setdefault(rt.edge.source, set()).add(rt.exit_side)
        used.setdefault(rt.edge.target, set()).add(rt.entry_side)
        incoming.setdefault((rt.edge.target, rt.entry_side), []).append(rt.edge.id)
    for (tid, side), ids in incoming.items():
        free = sorted({"top", "left", "right"} - used.get(tid, set()))
        if side and len(ids) > 1 and free:
            rep.warn("entry-side", tid, f"Connectors {', '.join(ids)} share the {side} entry while the {' and '.join(free)} side{'s are' if len(free) > 1 else ' is'} free. Enter each from the side facing its source.")

    # ---- decisions and terminals
    out_count: dict = {}
    in_count: dict = {}
    for e in flows:
        out_count[e.source] = out_count.get(e.source, 0) + 1
        in_count[e.target] = in_count.get(e.target, 0) + 1
        src = node_by_id.get(e.source or "")
        if src is not None and src.kind == "decision" and not e.value.strip():
            rep.warn("decision-labels", e.id, f"Connector leaving decision '{src.id}' needs a label (e.g. yes/no).")
    for n in nodes:
        if n.kind == "decision" and out_count.get(n.id, 0) < 2:
            rep.warn("decision-exits", n.id, "Decision should have at least two outgoing connectors.")
        if n.kind == "terminal":
            if n in starts and in_count.get(n.id, 0):
                rep.warn("terminal-flow", n.id, "Start terminal should have no incoming connectors.")
            if n not in starts and out_count.get(n.id, 0):
                rep.warn("terminal-flow", n.id, "End terminal should have no outgoing connectors; use an action instead.")

    # ---- notes
    note_ids = {n.id for n in notes}
    attached: dict = {}
    for ne in note_edges:
        if notes_layer is not None and ne.parent != notes_layer.id:
            rep.error("note-layer", ne.id, f"Note connector must be parented to the Notes layer '{notes_layer.id}'.")
        s = ne.style
        if s.get("dashed") != "1" or s.get("endArrow") != "none" or "edgeStyle" in s:
            rep.error("note-connector", ne.id, "Note connectors are straight (no edgeStyle), dashed=1 and endArrow=none.")
        if ne.geom is not None and ne.geom.find("Array[@as='points']") is not None:
            rep.error("note-connector", ne.id, "Note connectors must not have waypoints.")
        ends = {ne.source, ne.target}
        note_end = next((x for x in ends if x in note_ids), None)
        node_end = next((x for x in ends if x in node_by_id), None)
        if note_end is None or node_end is None:
            rep.error("note-connector", ne.id, "Note connector must link one note to one node.")
            continue
        attached.setdefault(note_end, set()).add(node_end)

    def adjacent(a: Rect, b: Rect) -> Optional[float]:
        """Gap if a sits beside b on one side (projections overlap on the other axis); None if diagonal or overlapping."""
        dx, dy = a.gaps(b)
        if dx >= -EPS and dy < -EPS:
            return dx
        if dy >= -EPS and dx < -EPS:
            return dy
        return None

    for note in notes:
        r = note.rect
        if notes_layer is not None and note.parent != notes_layer.id:
            rep.error("note-layer", note.id, f"Note must be parented to the Notes layer '{notes_layer.id}'.")
        if r.w != NOTE_WIDTH or r.h not in NOTE_HEIGHTS:
            rep.error("note-size", note.id, f"Note must be 200x60, 200x80 or 200x100 (found {fmt(r.w)}x{fmt(r.h)}).")
        lines = text_line_count(note.value, r.w - 6, num(note.style.get("fontSize"), 12), note.style.get("html") == "1")
        cap = int((r.h - 12) // (num(note.style.get("fontSize"), 12) * LINE_FACTOR))
        if lines > cap:
            bigger = next((h for h in NOTE_HEIGHTS if h > r.h), None)
            fix = f"use 200x{bigger}" if bigger else "split it into stacked notes"
            rep.warn("text-fit", note.id, f"Note text wraps to ~{lines} lines but fits {cap}; {fix} or shorten it.")

        targets = attached.get(note.id, set())
        if not targets:
            rep.warn("note-connector", note.id, "Note has no note connector to a node.")
        for tid in targets:
            node = node_by_id[tid]
            gap = adjacent(r, node.rect)
            siblings = [o for o in notes if o is not note and tid in attached.get(o.id, set())]
            stacked = any(adjacent(r, o.rect) == NOTE_GAP for o in siblings)
            if gap is None and not stacked:
                rep.warn("note-placement", note.id, f"Note is diagonal to '{tid}'. Place it beside one side (right, left, below, then above), sliding along that side if needed.")
            elif gap is not None and abs(gap - NOTE_GAP) > EPS and not stacked:
                rep.warn("note-placement", note.id, f"Note is {fmt(gap)}px from '{tid}'; the nearest edge-to-edge gap must be {NOTE_GAP}px.")

        for n in nodes:
            if r.overlaps(n.rect):
                rep.error("note-overlap", note.id, f"Note overlaps node '{n.id}'.")
        for o in notes:
            if o is not note and o.order > note.order and r.overlaps(o.rect):
                rep.error("note-overlap", note.id, f"Note overlaps note '{o.id}'.")
        for t in texts:
            if r.overlaps(t.rect):
                rep.error("note-overlap", note.id, f"Note overlaps text block '{t.id}'.")
        for rt in routes:
            if any(r.hit_by(p, q) for p, q in rt.segments):
                rep.error("note-overlap", note.id, f"Note overlaps connector '{rt.edge.id}'. Try the next side (right, left, below, above) or slide the note along the side.")
        for e, lr in labels:
            if r.overlaps(lr):
                rep.warn("note-overlap", note.id, f"Note likely overlaps the label of '{e.id}'.")


def validate(path: Path) -> Report:
    rep = Report()
    models = load_models(path)
    if not models:
        rep.error("structure", None, "No <mxGraphModel> found.")
    for name, model in models:
        rep.prefix = f"[{name}] " if len(models) > 1 else ""
        cells = read_cells(model)
        if not cells:
            rep.error("structure", None, "Missing <root> cells inside <mxGraphModel>.")
            continue
        validate_model(cells, model, rep)
    return rep


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate a draw.io swimlane flowchart against the draw-swimlane-flowchart rules.",
        epilog="Exit codes: 0 passed, 1 rule violations, 2 usage/file/XML error.\n"
        "Example: python3 scripts/validate_drawio.py --json diagram.drawio",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("file", type=Path, help="path to the .drawio file")
    parser.add_argument("--json", action="store_true", help="print findings as JSON on stdout")
    parser.add_argument("--strict", action="store_true", help="treat warnings as failures")
    args = parser.parse_args()

    if not args.file.is_file():
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        return 2
    try:
        rep = validate(args.file)
    except (ET.ParseError, ValueError, zlib.error) as exc:
        print(f"Error: cannot parse {args.file}: {exc}", file=sys.stderr)
        return 2

    failed = bool(rep.errors) or (args.strict and bool(rep.warnings))
    if args.json:
        print(json.dumps({"file": str(args.file), "passed": not failed, "errors": rep.errors, "warnings": rep.warnings}, indent=2))
    else:
        for title, items in (("WARNINGS", rep.warnings), ("ERRORS", rep.errors)):
            if items:
                print(f"[{title}] ({len(items)})")
                for f in items:
                    cell = f" {f['cell']}:" if f["cell"] else ""
                    print(f"  - {f['code']}{cell} {f['message']}")
        print("Validation FAILED." if failed else "Validation PASSED.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
