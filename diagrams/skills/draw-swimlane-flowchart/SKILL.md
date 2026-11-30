---
name: draw-swimlane-flowchart
description: Create, edit, lay out and review draw.io swimlane flowcharts (.drawio) on a strict grid with fixed node sizes, 60px spacing, explicitly routed orthogonal connectors and attached notes. Use whenever creating, modifying, re-laying out or reviewing draw.io swimlane flowcharts, cross-functional process diagrams or multi-lane workflows, or editing .drawio diagram XML.
compatibility: Requires Python 3.9+ (standard library only) for the bundled scripts. draw.io desktop is optional and enables the PNG visual check.
---

# draw.io Swimlane Flowchart

Treat the diagram as a lattice: fixed-size nodes on planned rows and columns, connectors with explicit points and waypoints, and notes on their own layer. Compute every coordinate before writing XML, then validate with the script and inspect a PNG render.

## Workflow

Copy this checklist and tick it off as you go:

```
- [ ] 1. Map the spec to nodes
- [ ] 2. Plan lanes, columns and rows
- [ ] 3. Write the XML from the template
- [ ] 4. Route connectors
- [ ] 5. Add notes and the title block
- [ ] 6. Validate and fix
- [ ] 7. Export a PNG and inspect it
```

1. **Map the spec to nodes.** Before choosing coordinates, list every node: id, lane, type, short text, and outgoing connectors with labels.
   - Use exactly one start terminal for the trigger. To branch on context (for example "App running?"), use a decision, not a second start.
   - An outcome with no next step is an end terminal (green for success, red for failure). Anything followed by another step is an action.
   - Merge repeated targets (for example, three "Hand off to LinkHandler" steps) into one shared node.
   - Shorten each node's text to fit the limits below. Move detail into notes.
2. **Plan lanes, columns and rows.** Read [references/layout.md](references/layout.md). Order the lanes, then give each node a column and a row. Count the routing lines in each lane. Use the formulas to compute lane widths, row positions and the pool height.
3. **Write the XML.** Start from [assets/template.drawio](assets/template.drawio). Copy the style strings exactly from [references/styles.md](references/styles.md).
4. **Route connectors.** Read [references/connectors.md](references/connectors.md). Choose the exit and entry sides, add a waypoint at every bend, pick a loop-back pattern, set label alignment and resolve any crossings.
5. **Add notes and the title block.** Read [references/notes-and-title.md](references/notes-and-title.md). Size the title block from its content and place each note using the fallback order.
6. **Validate.** Run `python3 scripts/validate_drawio.py <file.drawio>`. Fix every error and review every warning. Re-run until it passes.
7. **Inspect a render.** Run `python3 scripts/export_png.py <file.drawio>`. It prints a PNG path; view the image. Look for clipped text, notes or labels touching lines, and routes you didn't intend. The validator only estimates text size, so the render is the final proof. If the script exits with code 3 (no draw.io CLI), tell the user the visual check was skipped.

When editing an existing diagram, run the validator first to get a baseline. Keep the lattice: move whole rows or columns, never single nodes.

## Core Numbers

Measure every distance **edge-to-edge** between bounding boxes, in **absolute** diagram coordinates. The grid is 10px; every node, note and waypoint coordinate is a multiple of 10.

| Element | Size (w × h) | Text limit at fontSize 8 |
| --- | --- | --- |
| Action | 120 × 60 | 5 lines of about 30 characters |
| Decision (`labelWidth=40`) | 60 × 60 | 3 lines of about 10 characters |
| Terminal (start/end) | 120 × 40 | 3 lines of about 30 characters |
| Note | 200 × 60, 80 or 100 | title + 4, 6 or 8 lines of about 50 characters |

Never resize a node to fit its text, larger or smaller. Shorten the text or attach a note.

| Distance | Value |
| --- | --- |
| Between nodes, and between neighbouring column envelopes | 60 |
| Vertical gap between connected nodes in a column (including terminals) | exactly 60 |
| Node to lane side edges, to the bottom of the lane header, and to the lane bottom | at least 60 |
| Routing line to the nodes it runs beside, to lane edges, and to parallel routing lines | 60 |
| Note to its node, and between stacked notes | 20 |
| Title block bottom to pool top | 20 |

## Gotchas

- **Two coordinate systems.** Nodes are stored relative to their lane, and lanes relative to the pool. Waypoints, notes and note connectors are absolute because they sit on layers. Add the pool and lane offsets before comparing positions.
- **Layer cells have no `vertex="1"` or style.** Write `<mxCell id="layer_notes" value="Notes" parent="0" />`. A layer marked as a vertex renders its name as a stray label at the origin.
- **`overflow=hidden` clips the title silently.** Size the title block with the formula in the notes-and-title reference, and check the render.
- **Without waypoints, `orthogonalEdgeStyle` picks its own route.** Any connector that isn't one straight segment needs a waypoint at every bend.
- **The first segment must leave the exit side outward** (right exit → first segment goes right), and the last segment must approach the entry side from outside. Otherwise draw.io adds a detour.
- **Label alignment follows the first segment's direction**, not the overall flow. See the table in the connectors reference.
- **The connector later in the XML draws the jump arc** at a crossing. Horizontal segments jump, so put that connector after the one it crosses.
- **Terminals are 40px high.** Keep the 60px gap to the node above and don't centre them on a 60px row unless a horizontal connector needs a straight line.
- **The preferred note spot (right side) is often blocked** by connectors. Fall back to left, then below, then above.
- **Lanes inside a pool use a stack layout.** Each lane's `x` must equal the sum of the widths before it, or draw.io moves the lanes on the next edit.
- **No containers, groups or legend boxes inside the pool.** Group by lane and move detail into notes. If you need a legend, put it in a text block outside the pool.

## Scripts

- `scripts/validate_drawio.py [--json] [--strict] FILE`: checks structure, sizes, grid, lane margins, spacing, the title block, connector points and waypoints, nodes in a connector's path, routing offsets, crossings and jumps, label alignment and collisions, note placement and overlaps, and estimated text clipping. Exit code 0 means it passed, 1 means it found rule violations (`--strict` also fails on warnings), and 2 means a usage or parse error.
- `scripts/export_png.py [-o OUT] [-s SCALE] FILE`: exports a PNG with the draw.io desktop CLI (from `$DRAWIO_CLI`, `PATH`, or the default install location) and prints its path. By default the PNG goes to the system temp directory. Exit code 3 means the CLI wasn't found and 4 means the export failed.

## Final Review

The validator can't judge these. Confirm them on the render:

- [ ] Each repeated target is a single shared node.
- [ ] The lane order keeps connectors short. Where a connector crosses an empty lane, it touches nothing there.
- [ ] Independent branches have their own columns and don't cross each other.
- [ ] Every upward connector uses one of the allowed loop-back patterns.
- [ ] All text is readable and nothing is clipped. Each note sits clear of every line and label.
