---
name: draw-swimlane-flowchart
description: Create, edit, lay out and review draw.io swimlane flowcharts (.drawio) on a strict grid with fixed node sizes, 60px spacing, orthogonal connectors and attached notes. Use whenever creating, modifying, re-laying out or reviewing draw.io swimlane flowcharts, cross-functional process diagrams or multi-lane workflows, or editing .drawio diagram XML.
compatibility: Requires Python 3.9+ (standard library only) for the bundled scripts. draw.io desktop is optional and enables the PNG visual check.
---

# draw.io Swimlane Flowchart

Apply these rules whenever creating, editing or re-laying out a `.drawio` swimlane flowchart.

## Workflow

```
- [ ] 1. Identify lanes and nodes
- [ ] 2. Lay out nodes compactly on the grid
- [ ] 3. Route flow connectors
- [ ] 4. Add notes and the title block
- [ ] 5. Validate
- [ ] 6. Render a PNG and inspect it
```

1. **Identify lanes and nodes.** Keep the lane order the spec gives. List the nodes, their lanes and their connectors, putting each node in the right lane (see [Lane assignment](#lane-assignment)). Where several paths reach the same step, such as a single hand-off, use one shared node. Shorten node text to fit and move detail into notes.
2. **Lay out nodes.** For a new diagram, start from [assets/template.drawio](assets/template.drawio). When editing, back up the file and re-read it first, because it may have been edited externally. Follow [Node-to-node spacing](#node-to-node-spacing) and [Swimlanes](#swimlanes), and keep the layout compact.
3. **Route flow connectors.** Follow [Connector routing lines](#connector-routing-lines) and [Connector labels](#connector-labels).
4. **Add notes and the title block.** Follow [Notes and the Notes layer](#notes-and-the-notes-layer) and the title block rule.
5. **Validate.** Run `python3 scripts/validate_drawio.py <file.drawio>`. Fix every error and review every warning.
6. **Render.** Run `python3 scripts/export_png.py <file.drawio>` and view the PNG path it prints. Check for clipped text, notes touching lines or labels, unintended routes and wasted space. If the script exits with code 3 (no draw.io CLI), tell the user the visual check was skipped.

For copyable XML (layers, nodes, connectors and notes), see [references/styles.md](references/styles.md).

## Units and measuring

- **Grid** = 10px, one minor grid cell (`gridSize="10"`).
- **Block** = 4×4 grids = 40px, the square bounded by major grid lines (`gridSteps="4"`).
- Measure all distances **edge-to-edge** between bounding boxes (diamonds and terminals use their full bounding box), never centre-to-centre.
- Measure positions in **absolute diagram coordinates**, whatever the parent container's origin. This is about measuring only: the XML stores each cell's coordinates relative to its parent (see Editing safeguards), so add the pool and lane offsets before comparing.

## Terminology

- **Node**: any flow shape (action box, decision diamond, start/end terminal). Notes are *not* nodes.
- **Note**: draw.io's note shape (`shape=note`), used for commentary and attached to a node by a dashed **note connector**.
- **Flow connector**: any solid connector between nodes. Note connectors are not flow connectors.
- **Connected**: joined directly by a flow connector.
- **Row**: nodes side by side at the same vertical position. **Column**: nodes stacked at the same horizontal position.
- **Column envelope**: the width of the widest node in a column (120px if it holds any action or terminal, otherwise 60px), centred on the column's centre line. **Row envelope** is the same idea vertically.

## Node sizes and grid alignment

- **Node sizes** are fixed (width × height):
  - Action node: **120 × 60px**
  - Decision node (diamond): **60 × 60px**
  - Terminal node (start/end): **120 × 40px**
- Never resize a node, whether larger or smaller, to fit text, alignment or spacing. If the text doesn't fit within the shape's bounds at the diagram's font size, **shorten the text** (abbreviate, drop detail, or move detail into a note). At font size 8, an action holds about 5 lines of 30 characters and a decision about 3 lines of 10.
- Never substitute a different shape for a node, such as a dot or circle. Don't add containers, groups or legend boxes inside the pool.
- **Decision label width:** set `labelWidth=40` (40pt) on every decision node so the text wraps inside the diamond (e.g. "Launch has URL?" wraps to two lines).
- Every node and note edge (left, right, top, bottom) must lie on a 10px grid line. If a lane or pool origin is off-grid, offset child coordinates to compensate. All other sizes are therefore multiples of 10px.

## Node-to-node spacing

- **Columns:** keep each column on a single centre line, and space neighbouring columns in the same lane exactly **1.5 blocks (60px)** apart, measured between their **column envelopes**. A diamond in a column of 120px-wide boxes therefore shows a wider node-to-node gap (for example 90px or 120px). That is expected and not a violation.
- **Vertical gaps:** a node directly below another node it is connected to sits **60px** below it, edge-to-edge. This applies to every node shape, so a 40px-high terminal is still placed 60px from its neighbour, not centred on a 60px row.
- **Unconnected neighbouring nodes:** at least **60px** apart.
- **Larger gaps are allowed only when another rule forces them.** Examples: row alignment for parallel-flow targets, a bypass connector skipping nodes, or matching a row in another column. Never leave extra space without a reason. Where the rules cannot all be met, move whole columns rather than individual nodes.
- **Keep it compact:**
  - Put a decision's side branch in the column directly beside it, on the decision's row where possible, so the connector is straight.
  - Add a column only when a node can't fit in an existing one.
  - Never reserve empty columns or lane width for branches, routing lines or notes that don't need it.
- **Cross-lane connectors:** each node keeps its own lane's 60px margin. The gap between two cross-lane nodes is not prescribed. It is 120px (60 + 60) only when both nodes sit against the shared lane boundary.

## Parallel flows

There is no fork shape. Where one node continues down more than one path (all followed), draw a separate connector from the source node to each target, leaving from the same connection point. Put a single label on one of the connectors only, and add a note on the source node stating that the flow follows all paths. Align the targets on the same top edge, and route the connectors orthogonally.

## Swimlanes

- Keep every node **1.5 blocks (60px)** from swimlane boundaries that run parallel to the flow. In a vertical lane that means the left and right edges; in a horizontal lane, the top and bottom edges.
- In a vertical lane, also keep the first node **at least 60px below the lane header** and the last node **at least 60px above the lane bottom**. These are minimums: lanes share one height, so most lanes have more space. Centre-aligned start nodes in neighbouring lanes must each still meet this minimum.
- **Lane header:** `swimlane;startSize=30;fontSize=11`, white fill, stroke `#666666`.
- Size each lane to fit its **nodes and flow-connector routing lines only**, plus the 60px margin. A single-column lane holding 120px-wide nodes is therefore 240px wide. Notes never affect lane size.
- When resizing a lane, shift the lanes after it and update the pool size. For side-by-side vertical lanes, **pool width = sum of lane widths** and **pool height = lane height** (all lanes share one height). Because the pool uses a stack layout, each lane's `x` in the pool is the sum of the widths of the lanes before it.
- **Pool:** no title bar (`startSize=0`, empty `value`). Only the lane headers carry titles.
- **Title block:** a `text;html=1` cell above the pool, left-aligned with it, with its bottom edge 20px above the pool's top. It holds an `<h1>` title, an introduction sentence ("This diagram illustrates…") and a short summary. Make it wide and tall enough for its text, because with `overflow=hidden` draw.io clips the text silently. The pool's width is usually a good width.

### Lane assignment

Put each node in the lane of the component that performs the step, as the spec describes it.

- A call into a library or SDK, and waiting for its result or callback, stay in the **calling** component's lane. For example, "Initialise SDK" and "Wait for SDK callback" belong in the app's lane, not the third-party lane, even though the SDK does the work.
- Use a third-party or external lane only for steps where control passes to that party, such as "Handled by third party".
- Never move a node to another lane to shorten a connector or fill space.

## Connector routing lines

These rules cover flow connectors that leave the main flow and run alongside it, such as bypass and loop-back arrows between nodes in the same column. They also apply to row-based flows, where the routing line runs above or below the row.

- Place the routing line **1.5 blocks (60px)** beyond the outermost edge of the nodes it runs alongside.
- Space parallel routing lines **1.5 blocks (60px)** apart.
- Measure each further parallel routing line from the previous routing line, not from the node edge.
- Keep all connectors orthogonal, with rounded corners (`rounded=1;arcSize=10`) and solid block arrowheads (`endArrow=block;endFill=1`).
- **Connector parent:** every flow connector has the default layer (`parent="1"`) as its parent, so its waypoints are absolute. Don't leave connectors parented to a lane, which happens when one is redrawn inside a lane in draw.io. Re-parent it and set its exits and entries.
- **Exits and entries:** set explicit `exitX/exitY/exitPerimeter=0` and `entryX/entryY/entryPerimeter=0` on every flow connector.
- **Waypoints:** any connector that isn't a single straight segment needs a waypoint at each bend, in absolute coordinates. Without them, `orthogonalEdgeStyle` picks its own route. The first segment must leave the exit side outward, and the last must approach the entry side from outside.
- Use a jump arc (`jumpStyle=arc`) where flow connectors must cross, and minimise crossings. draw.io draws the arc on the connector that comes **later in the XML**, so set `jumpStyle=arc` on that connector.

## Connector labels

- **Edge value:** put the label text in the connector's own `value` (for example `value="yes"`). Do not create separate `edgeLabel` child cells.
- **Anchor:** give every labelled connector `<mxGeometry relative="1" x="-1" as="geometry"><mxPoint as="offset" /></mxGeometry>`, so the label is anchored at the connector start (where it leaves the source node). Do not use `y`, offsets or path-length ratios, because they go stale when nodes move.
- **Style:** `labelBackgroundColor=none;fontSize=8;spacing=4` (no background, so labels don't show as white blocks on coloured canvases), plus the alignment for the connector's **first-segment direction** from the source:

  | Connector direction | `align` | `verticalAlign` | Label sits |
  | --- | --- | --- | --- |
  | right | `left` | `bottom` | above the line, to the right of the start |
  | down | `left` | `top` | right of the line, below the start |
  | left | `right` | `top` | below the line, to the left of the start |
  | up | `right` | `bottom` | left of the line, above the start |

- **Upward connectors:** avoid them where possible, because flows read top to bottom. Use them only for loop-backs (retry or re-entry) that cannot be drawn another way. Follow the same rule table, and apply the routing-line spacing rules above. A loop-back that leaves a node sideways and then turns up uses the alignment for its first segment (for example right), not "up".
- Unlabelled connectors don't need the label settings.

## Notes and the Notes layer

- **Layer:** every note and every note connector **must** be on a dedicated **"Notes" layer**. Never place them in a lane, the pool, or the default diagram layer. If the file has no Notes layer, create one above the default layer before adding any note. Keep its cells after the default layer's cells so they draw above all lanes and lane borders.
- **Layer cells** are plain: `<mxCell id="layer_notes" value="Notes" parent="0" />`. Never give a layer `vertex="1"`, or draw.io renders its name as a stray label.
- **Coordinates:** notes and note connectors on that layer use absolute diagram coordinates.
- **Note connectors:** dashed, no arrowheads, and **straight** (default edge style, no `edgeStyle=orthogonalEdgeStyle`, no waypoints). Flow connectors between nodes stay orthogonal with rounded corners.
- **Size:** fixed at 5 × 1.5 blocks (**200 × 60px**), which holds a title and about 4 lines of 50 characters. Never resize a note. If the text doesn't fit, shorten the wording.
- **Style:** `shape=note;size=14;fillColor=#fff2cc;strokeColor=#d6b656;align=left;verticalAlign=top;fontSize=8`. Start the text with a bold heading (for example `<b>Note</b>`, `<b>Defect (Android)</b>`). Note connectors use `strokeColor=#d6b656`.
- **Placement:** keep each note **2 grids (20px, half a block)** from the node it annotates; closer is acceptable only if space is tight. Prefer the right-hand side, vertically centred on the node. If a connector or node blocks that spot, use the left side, then below, then above. Notes attached to the same node are stacked 2 grids (20px) apart, with the stack centred on the node (vertically for side placement, horizontally for top/bottom placement) where space allows. A note may cross lane boundaries.
- **Exemptions:** notes and note connectors are excluded from node spacing, lane sizing, lane margins, routing-line spacing, and jump-arc rules.
- **No overlap:** a note must not overlap any node, connector, or connector label.

## Node styles

- **Action:** `rounded=0;fillColor=#f5f5f5;strokeColor=#666666;fontSize=8;spacing=2`.
- **Decision:** `rhombus;overflow=visible;labelWidth=40;fillColor=#f5f5f5;strokeColor=#666666;fontSize=8;spacing=2`. No `shapeInside`.
- **Terminal:** `rounded=1;arcSize=50;fontSize=8;spacing=2`, coloured by meaning:
  - **Start:** fill `#dae8fc`, stroke `#6c8ebf` (blue).
  - **Successful end:** fill `#d5e8d4`, stroke `#82b366` (green).
  - **Failure end:** fill `#f8cecc`, stroke `#b85450` (red).
- All nodes include `whiteSpace=wrap;html=1`.
- A diagram has a **single start terminal** that represents the user's or the system's trigger. Branch on context (for example "App running?") with a decision node rather than adding a second start terminal.

## Layers and file order

- Layers, bottom to top: **Default** (`id="1"`: pool, lanes, nodes, flow connectors, title block), then **Notes** (notes and note connectors). Other layers may sit above the Notes layer; leave them, and their visibility, as the author set them.
- Keep the XML in that order: all Default cells first, then the Notes layer and its cells.

## Editing safeguards

- Back up the file before editing, and re-read it first because it may have been edited externally.
- Coordinates are relative to the parent container, except on the Notes layer (absolute). Connector waypoints are relative to the connector's parent.
- After every change, verify that:
  - every connector keeps the same source and target;
  - there are no non-orthogonal segments;
  - no nodes overlap;
  - every node is exactly its fixed size (action 120 × 60, decision 60 × 60, terminal 120 × 40), text fits, and node and note edges are on the grid;
  - neighbouring column envelopes in each lane are 60px apart, and any larger gap is forced by another rule;
  - every node is at least 60px from its lane's sides, header and bottom;
  - every node is in the lane of the component that performs it;
  - pool width equals the sum of lane widths, and the pool has `startSize=0` and no title;
  - every flow connector has `parent="1"` and explicit exits and entries;
  - every labelled connector has `x="-1"`, an empty offset, `labelBackgroundColor=none`, `spacing=4`, and the alignment that matches its first-segment direction;
  - every note and note connector has the Notes layer as its parent, every note is 200 × 60 and 20px from its node, and no note overlaps a node, connector or label;
  - the layer order and visibility are unchanged.
- Then render to PNG and check it visually (workflow step 6).

## Scripts

- `scripts/validate_drawio.py [--json] [--strict] FILE` checks:
  - structure, sizes, the grid and lane margins
  - node spacing, and column gaps wider than 60px
  - the title block
  - connector points and waypoints, nodes in a connector's path, routing offsets and crossings
  - label alignment, note placement and overlaps, and estimated text clipping

  Exit code 0 means it passed, 1 means it found rule violations (`--strict` also fails on warnings), and 2 means a usage or parse error. It can't judge lane assignment, so check that yourself on the render.
- `scripts/export_png.py [-o OUT] [-s SCALE] FILE` exports a PNG with the draw.io desktop CLI (from `$DRAWIO_CLI`, `PATH`, or the default install location) and prints its path. Exit code 3 means the CLI wasn't found and 4 means the export failed.
