---
name: draw-swimlane-flowchart
description: Create, edit, and layout draw.io swimlane flowchart diagrams (.drawio) adhering to strict grid, geometry, spacing, and styling rules. Use this skill whenever creating, modifying, re-laying out, or reviewing draw.io swimlane flowcharts, cross-functional process diagrams, or multi-lane workflows, or whenever working with .drawio diagram XML files.
---

# draw.io Swimlane Flowchart

This skill defines the specifications, layout geometry, styling standards, and verification workflow for creating and editing `.drawio` swimlane flowchart diagrams.

## Workflow

Follow this procedure when creating or editing a diagram:

1. **Analyze actors and steps**: Identify the participants (lanes) and the sequence of actions, decisions, and outcomes. Ensure there is a **single start terminal** representing the trigger.
2. **Initialize diagram structure**: Start from [assets/template.drawio](assets/template.drawio) or ensure the XML contains Layer `0`, Default Layer `1`, and a dedicated Notes Layer.
3. **Establish pool and lane geometry**: Size lanes to accommodate their columns, flow lines, and 60px margins. Set pool width equal to the sum of lane widths (`startSize=0`, empty `value`).
4. **Place and size nodes on grid**: Place nodes aligned to the 10px grid. Apply fixed dimensions (120×60 action, 60×60 decision, 120×40 terminal). Never resize shapes to fit text; shorten the text or attach a note.
5. **Route flow connectors**: Connect nodes using orthogonal connectors on Layer `1` with explicit exit and entry coordinates. Space routing lines 60px away from node envelopes and parallel lines.
6. **Add annotations**: Place notes and straight dashed note connectors strictly on the dedicated Notes layer, 20px from their target node.
7. **Validate**: Run the validation script `python scripts/validate_drawio.py <file.drawio>` and review against the verification checklist.

---

## Units and Measuring

- **Grid**: 10px, one minor grid cell (`gridSize="10"`).
- **Block**: 4×4 grids = 40px, the square bounded by major grid lines (`gridSteps="4"`).
- **Measurement**: Measure all distances **edge-to-edge** between bounding boxes (diamonds and terminals use their full bounding box), never centre-to-centre.
- **Coordinate reference**: Measure positions in **absolute diagram coordinates**. Note that draw.io XML stores cell coordinates relative to their parent container (lane or pool), so add parent offsets when calculating absolute distances.

---

## Terminology

- **Node**: Any flow shape (action box, decision diamond, start/end terminal). Notes are *not* nodes.
- **Note**: A commentary callout shape (`shape=note`) attached to a node by a straight dashed **note connector**.
- **Flow connector**: Any solid connector between nodes carrying execution flow.
- **Row**: Nodes placed side by side at the same vertical position.
- **Column**: Nodes stacked vertically at the same horizontal position.
- **Column envelope**: Width of the widest node in a column (120px if it holds an action or terminal; 60px if only diamonds), centred on the column's centre line.
- **Row envelope**: Height of the tallest node in a row, centred on the row's centre line.

---

## Node Sizes and Grid Alignment

- **Node dimensions** are fixed (width × height):
  - **Action node**: `120 × 60px`
  - **Decision node (diamond)**: `60 × 60px`
  - **Terminal node (start/end)**: `120 × 40px`
- **Text fitting**: Never resize a node (neither larger nor smaller) to fit text. If text exceeds bounds, shorten wording, abbreviate, or move details into an attached note.
- **No substitute shapes**: Do not use circles, dots, or pills in place of standard nodes.
- **Decision label width**: Always set `labelWidth=40` (40pt) on decision diamonds so text wraps inside the diamond.
- **Grid alignment**: Every node and note edge must lie on a 10px grid line. Child coordinates within lanes must compensate for any lane offset.
- **Single start terminal**: Exactly one start terminal per diagram. Branch on context (e.g. "App running?") using a decision node rather than adding multiple start terminals.

---

## Node-to-Node Spacing

- **Columns**: Keep nodes in each column centred on a single centre line. Space neighbouring columns in the same lane exactly **1.5 blocks (60px)** apart between their **column envelopes**.
- **Vertical gaps**: Connected nodes stacked vertically must be spaced **60px** apart edge-to-edge (including 40px-high terminals).
- **Unconnected neighbouring nodes**: Maintain at least **60px** edge-to-edge separation.
- **Larger gaps**: Permitted only when required by parallel-flow alignment, bypass routing, or cross-column row alignment. Move entire columns rather than drifting individual nodes.
- **Cross-lane connectors**: Each node retains its lane's 60px margin. The gap between nodes across lanes is 120px (60 + 60) when both sit against the shared boundary.

---

## Parallel Flows

When a flow splits unconditionally into multiple parallel paths:
- There is no fork bar shape. Draw separate orthogonal connectors from the source node to each target, leaving from the same exit connection point.
- Place a single label on one connector only.
- Add an attached note to the source node explaining that flow follows all paths.
- Align target nodes on the same top edge.

---

## Swimlanes and Pools

- **Lane margins**: Keep nodes at least **1.5 blocks (60px)** from lane boundaries running parallel to the flow (left/right edges in vertical lanes).
- **Lane headers and bottoms**: Keep the first node at least **60px below the lane header** (`y >= 90` if header is 30px) and the last node at least **60px above the lane bottom**.
- **Lane header style**: `swimlane;startSize=30;fontSize=11`, fill `#ffffff`, stroke `#666666`.
- **Lane sizing**: Size lanes to fit nodes and flow-connector routing lines only, plus 60px margins. Notes do not affect lane sizing. A single-column lane with 120px nodes is 240px wide.
- **Pool specification**:
  - `startSize=0`, empty `value` (no pool title bar; only lane headers have titles).
  - Pool width = sum of all lane widths.
  - Pool height = lane height (all lanes share the same height).
- **Title block**: Place a `text;html=1` cell above the pool, left-aligned with the pool, with its bottom edge **20px above the pool top**. Contains `<h1>` title, an introduction sentence ("This diagram illustrates..."), and a concise summary.

---

## Connector Routing Lines

Applies to connectors running alongside flows (bypasses, loop-backs, cross-lane lines):

- **Routing line offset**: Place lines **1.5 blocks (60px)** beyond the outermost edge of the nodes they run alongside.
- **Parallel routing lines**: Space adjacent parallel lines **1.5 blocks (60px)** apart, measured line-to-line.
- **Corner and arrow styles**: Orthogonal routing, rounded corners (`rounded=1;arcSize=10`), and solid block arrowheads (`endArrow=block;endFill=1`).
- **Connector parent**: Every flow connector must have `parent="1"` (the default layer) so waypoints are absolute.
- **Connection points**: Set explicit `exitX`, `exitY`, `exitPerimeter=0` and `entryX`, `entryY`, `entryPerimeter=0` on every connector.
- **Line jumps**: Use arc jumps (`jumpStyle=arc`) when flow lines must cross. Minimise crossings.
- **Upward connectors**: Avoid upward flow connectors. Use them only for unavoidable loop-backs or retries.

---

## Connector Labels

- **Value**: Place label text directly in the connector's `value` attribute (e.g. `value="yes"`). Do not use separate `edgeLabel` child cells.
- **Anchor**: Anchor every labelled connector at its start using:
  ```xml
  <mxGeometry relative="1" x="-1" as="geometry">
    <mxPoint as="offset" />
  </mxGeometry>
  ```
- **Label style**: Set `labelBackgroundColor=none;fontSize=8;spacing=4` plus directional alignment based on the **first segment leaving the source**:

| First Segment Direction | `align` | `verticalAlign` | Label Position |
| ----------------------- | ------- | --------------- | -------------- |
| **Right**               | `left`  | `bottom`        | Above line, right of start |
| **Down**                | `left`  | `top`           | Right of line, below start |
| **Left**                | `right` | `top`           | Below line, left of start |
| **Up**                  | `right` | `bottom`        | Left of line, above start |

---

## Notes and Notes Layer

- **Dedicated layer**: All notes and note connectors **must** reside on a dedicated **Notes** layer (`id="layer_notes"`, `parent="0"`). This layer must appear after Layer `1` in the XML so notes render above lanes and borders.
- **Coordinates**: Notes and note connectors use absolute diagram coordinates.
- **Note shape & size**: Fixed size `200 × 60px`. Never resize notes.
- **Note style**: `shape=note;size=14;fillColor=#fff2cc;strokeColor=#d6b656;align=left;verticalAlign=top;fontSize=8`. Prefix content with bold title (e.g. `<b>Note</b>`, `<b>Validation Rule</b>`).
- **Note connectors**: Straight (no waypoints, no `edgeStyle`), dashed (`dashed=1`), no arrowheads (`endArrow=none`), stroke `#d6b656`.
- **Placement**: Position note **20px (2 grids)** from the node it annotates, preferably to the right and vertically centred. Stack multiple notes on the same node 20px apart. Notes may cross lane boundaries.
- **Exemptions**: Notes do not influence lane dimensions, pool dimensions, or node spacing. Notes must never overlap any node, connector, or label.

---

## Node Styles Quick Reference

| Element | Style String | Dimensions |
| ------- | ------------ | ---------- |
| **Action** | `rounded=0;fillColor=#f5f5f5;strokeColor=#666666;fontSize=8;spacing=2;whiteSpace=wrap;html=1;` | 120 × 60px |
| **Decision** | `rhombus;overflow=visible;labelWidth=40;fillColor=#f5f5f5;strokeColor=#666666;fontSize=8;spacing=2;whiteSpace=wrap;html=1;` | 60 × 60px |
| **Start Terminal** | `rounded=1;arcSize=50;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=8;spacing=2;whiteSpace=wrap;html=1;` | 120 × 40px |
| **End (Success)** | `rounded=1;arcSize=50;fillColor=#d5e8d4;strokeColor=#82b366;fontSize=8;spacing=2;whiteSpace=wrap;html=1;` | 120 × 40px |
| **End (Failure)** | `rounded=1;arcSize=50;fillColor=#f8cecc;strokeColor=#b85450;fontSize=8;spacing=2;whiteSpace=wrap;html=1;` | 120 × 40px |
| **Note** | `shape=note;size=14;fillColor=#fff2cc;strokeColor=#d6b656;align=left;verticalAlign=top;fontSize=8;whiteSpace=wrap;html=1;` | 200 × 60px |
| **Lane Header** | `swimlane;startSize=30;fontSize=11;strokeColor=#666666;fillColor=#ffffff;html=1;whiteSpace=wrap;` | variable × height |
| **Pool** | `swimlane;html=1;childLayout=stackLayout;resizeParent=1;resizeParentMax=0;startSize=0;horizontal=0;horizontalStack=1;strokeColor=#666666;fillColor=none;` | sum(lanes) × height |

---

## Verification and Safeguards

Always run the bundled validator before finalizing:

```bash
python scripts/validate_drawio.py <path-to-diagram.drawio>
```

### Self-Check Checklist

- [ ] Single start terminal exists.
- [ ] Every node matches exact fixed dimensions (120×60, 60×60, 120×40).
- [ ] Decision diamonds include `labelWidth=40`.
- [ ] Every vertex is snapped to the 10px grid.
- [ ] Column envelopes in each lane are spaced 60px apart; vertical gaps between connected nodes are 60px.
- [ ] Nodes are at least 60px from lane boundaries and header.
- [ ] Pool has `startSize=0`, empty `value`, and width matching the sum of lane widths.
- [ ] All flow connectors have `parent="1"` with explicit exit and entry coordinates.
- [ ] All connector labels have `x="-1"`, empty offset, `labelBackgroundColor=none`, and direction-matching alignment.
- [ ] All notes and note connectors are parented to the Notes layer.
- [ ] Notes are 200×60px, 20px from their target node, with dashed straight connectors.
- [ ] No nodes, labels, or notes overlap.
