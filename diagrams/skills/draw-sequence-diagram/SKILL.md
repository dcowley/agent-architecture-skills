---
name: draw-sequence-diagram
description: Create, edit, re-layout and review UML sequence diagrams as draw.io (.drawio) XML on a strict 10px grid, with lifelines, activation boxes, sync/async/reply messages, self-messages, alt/opt frames, notes and phase banners. Use whenever creating, modifying, re-laying out or reviewing a draw.io sequence diagram, interaction diagram or startup/callback flow, or when editing sequence diagram XML.
compatibility: Optional draw.io desktop CLI for the PNG render check (scripts/export_png.py, Python 3.9+ standard library only).
---

# Draw sequence diagram

Rules for authoring UML sequence diagrams in native draw.io XML: structure, geometry and notation.

## Workflow

1. List participants and order them (see Participants). Define phases, messages, conditions and notes.
2. Lay out from the top down, computing every y from the rules below. Copy snippets from [references/styles.md](references/styles.md).
3. Run the Verification checklist.
4. Render with `python3 scripts/export_png.py diagram.drawio -o <fresh path>.png` and inspect it. Use a new output file name on every render, because a reused name can show a stale image. If the CLI is missing, say the visual check was not performed.

## Units and terminology

- Grid 10px (`gridSteps=4`, so a major line every 40px, called a **block**). A **grid** means 10px.
- Font Helvetica 12pt. Stroke width 1pt.
- Page view off: `mxGraphModel` has `page="0"` (see the document snippet in references).
- **Lifeline centre**: the x coordinate of the dashed vertical line, which is the header's `x` + 80. Place centres on major grid lines.
- **Activation box**: the thin rectangle on a lifeline while it executes.
- **Connector point**: where a message touches an activation box or lifeline.
- **Frame**: a combined fragment (`alt`, `opt`). **Operand**: one region of a frame. **Guard**: the bracketed condition at the top of an operand. **Operand divider**: the dashed line between operands.
- **Banner**: a full-width bar naming a phase.
- **Note**: a floating annotation (no connector).

## Participants

- Header 160×60 at y=10, `size=60`, `lifelineDashed=1`, `lifelineMirror=0` (no footer).
- The first shape below the headers (banner, frame, note or message) starts 20px below them, at y=90. For a message, the label above the line counts as part of the shape, so the first message line is at y=110.
- Order left to right by first interaction: external trigger first, then the entry code, then collaborating components.
- Default centre spacing 320px (a 4-block gap between 160px headers). Increase in whole blocks when notes or long labels need room.
- Label an external trigger that only initiates the flow with a stereotype (`«external»`). It has no activation boxes, and messages attach to its lifeline. A remote system that receives calls and responds is a normal participant, without the stereotype, and has activation boxes.
- All lifelines share the same height. Each lifeline ends exactly 2 grids below the lowest shape in the diagram (activation box, note, frame, banner or message), whichever lifeline that shape is on: height = lowest bottom + 20 − header `y`.

## Activation boxes

- Width 10px. First box x = centre − 5. A nested box on the same lifeline is x + 5 from its parent.
- **Top**: exactly at the y of the first incoming connector.
- **Bottom**: 2 grids below the last shape it contains or spans: connector, nested box, frame or beside-note. Same rule for return messages. A box with a single connector is 20px high.
- The extent follows behaviour. Do not extend a box across an asynchronous wait: it ends 2 grids below the message that starts the wait, and the async return starts a new box on the receiving lifeline.
- A box that starts before a frame and continues after it spans every operand and ends 2 grids below the frame. This applies only to boxes that start before the frame.
- **Summary note on a callee box**: a fire-and-forget call has no return message. Give the callee box an 80px height and a one-line note centred on it (note top 20px below the message) that summarises what the box does. Detailed callee logic belongs in a separate flowchart, not in the sequence diagram.
- A box whose execution finishes inside one operand ends inside that operand.
- Every message connects to an activation shape where one exists, otherwise to the lifeline.

## Messages

| Kind | Line | Arrowhead |
| --- | --- | --- |
| Synchronous call | solid | filled (`block`) |
| Asynchronous call or signal | solid | open |
| Reply | dashed | open |

- All edges use `edgeStyle=sequenceEdgeStyle`. Between different lifelines `rounded=0`; self-messages `rounded=1`.
- Horizontal, with source and target at the same y. y is a multiple of 10 and at least 40px from the neighbouring message.
- A callback after an async wait is a new async call, not a reply.
- Label above the line, centred, no background, `verticalAlign=bottom`. Self-message labels sit to the right. Label with operation and key arguments, not prose.
- **Self-message**: `source` is the parent activation box, `target` is the nested box. The loop leaves the parent's right edge and arrives at the nested box's right edge 30px lower. The nested box is 20px high, starts at the arrival, and is centred on the parent's right edge.

## Notes

- Style `shape=note;size=20;backgroundOutline=1;whiteSpace=wrap;html=1;align=left;spacing=10;fontSize=12;strokeWidth=1`. Floating, no connectors.
- Width at most 280px, or 220px when centred on a lifeline. Height 40, 60 or 80px for 1, 2 or 3 lines.
- Note about a message: top 2 grids below the message, left edge 2 grids right of the lifeline or deepest activation box (also 2 grids clear of any box to its right).
- Note inside an operand: top 1 grid below the guard label when it is the first shape (note-only operand, or a note placed before the first message).
- Lifeline-centred note: 2 grids below the previous shape, or 4 grids below a frame or banner.
- A note must not hide a message, label or activation box.

## Phase banners

- 40px high, spanning from 2 grids left of the first lifeline centre to 2 grids right of the last.
- 4 grids of space above and below, except a banner placed first, which follows the first-shape rule (see Participants).

## Frames (`alt` and `opt`)

- `alt` for mutually exclusive alternatives (operands separated by dividers, the last guarded `[else]` or an explicit condition). `opt` for a single conditional behaviour, including error paths.
- Frame starts 4 grids below the preceding shape. Whatever follows starts 4 grids below the frame bottom.
- Horizontal extent: 2 grids beyond the outermost lifeline centres touched by messages inside.
- Guards are left-aligned at the top of their operand. The guard cell is 20px (2 grids) high, starts 60px (6 grids) from the frame's left edge, and ends at the frame's right edge (width = frame width − 60). Do not set `spacingLeft`.
- Operand top: the first message is 80px below the operand top, or 100px when a note precedes it. A note that comes first is 30px below the operand top (1 grid below the 20px guard).
- Operand bottom is the lowest of: 20px below a note, 20px below the last activation box ending inside the operand, 30px below the last message. Ignore boxes that span the whole frame.
- Frame edges and dividers are multiples of 10.
- XML: `umlFrame` cell under parent `1`. Guards and dividers are children with frame-relative geometry. A divider's width equals the frame width. See references.
- Loop, `ref` and message numbering are not covered. Ask the user before using them.

## Verification checklist

- [ ] XML parses and all ids are unique.
- [ ] `mxGraphModel` has `page="0"`.
- [ ] Lifeline centres on major grid lines, at the intended spacing.
- [ ] All lifelines have the same height and end 2 grids below the lowest shape.
- [ ] Every message y is a multiple of 10 and at least 40px from the next.
- [ ] Line and arrow style match the message kind.
- [ ] Activation top equals the first connector y. Bottom is 2 grids below the last contained or spanned shape.
- [ ] Connectors have `source`/`target` set to activation boxes where they exist.
- [ ] Self-messages follow the parent-to-nested rule.
- [ ] Frame spacing, extent, guard and operand rules hold.
- [ ] No note hides content.
- [ ] The first shape starts at y=90, or the first message line at y=110, so nothing overlaps the headers.
- [ ] Banners are aligned and spaced.
- [ ] Font and stroke width are as specified.
- [ ] A fresh render looks right.

## Editing technique

To insert or remove vertical space at y0:

1. Move every shape, edge point and note at or below y0 by the delta.
2. Grow or shrink shapes that span y0: lifelines, activation boxes, frames. Do not resize notes.
3. If y0 is inside a frame, shift the guards and dividers below y0 too. Otherwise frame children move only with their frame.
4. After moving lifelines horizontally, recompute edge endpoints and refit all activation boxes.
5. Re-run the checklist.
