# Notes and the Title Block

## Notes Layer

- All notes and note connectors live on a dedicated layer declared after layer `1`, so notes render above lanes and connectors:

  ```xml
  <mxCell id="layer_notes" value="Notes" parent="0" />
  ```

  A layer is a plain cell. Don't give it `vertex="1"` or a style, or draw.io renders "Notes" as a stray label.
- Notes and note connectors use `parent="layer_notes"` and absolute coordinates.
- Notes don't affect the size of lanes or the pool, or the spacing between nodes.

## Note Size and Content

- Width is always 200. Choose the smallest height that fits the text:

  | Size | Capacity at fontSize 8 |
  | --- | --- |
  | 200 × 60 | bold title + 4 lines (about 200 characters) |
  | 200 × 80 | bold title + 6 lines (about 300 characters) |
  | 200 × 100 | bold title + 8 lines (about 400 characters) |

- Start the content with a bold title, such as `<b>Note</b>` or `<b>Validation Rule</b>`, followed by `<br>`.
- When details differ by platform or variant, use one note for each (for example `<b>Android</b>` and `<b>iOS</b>`), stacked on the same node. Don't cram them into one note.

## Note Placement

- **Gap.** The nearest edge-to-edge distance between the note and its node is exactly 20px.
- **Beside, never diagonal.** The note sits beside one side of the node, and its span overlaps the node's span along that side.
- **Fallback order.** Try right, then left, then below, then above. Use the first position where the note touches no node, connector, label, title block or other note.
- **Sliding.** To clear an obstacle, you may slide the note along the chosen side while keeping the 20px gap. The note connector stays one straight line, even if that line becomes slanted.
- Notes may cross lane boundaries and may extend outside the pool.
- **Stacking.** Place extra notes for the same node 20px apart along the same side, each with its own note connector.

Example: an action sits at x 520–640, y 820–880. Another connector comes down at x = 760 and turns into the action's right side at y = 850, so a right-hand note centred on the action would sit on that line. Slide the note down to x = 660, y = 860. It stays 20px from the action, it still overlaps the action's span, and the connector clears it.

## Note Connectors

Note connectors are straight, with no `edgeStyle` and no waypoints. Each one links one note and one node:

```xml
<mxCell id="note_conn_submit" parent="layer_notes" source="submit" target="note_submit" edge="1"
  style="endArrow=none;dashed=1;strokeColor=#d6b656;">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
```

## Title Block

- Use a `text;html=1` cell on layer `1`. Its x and width match the pool, and its bottom edge is 20px above the pool top.
- **Content:** an `<h1>` title, an introduction paragraph ("This diagram illustrates…"), and a short summary paragraph. Keep the introduction and the summary to 2 lines or fewer each.
- **Height:** the block uses `overflow=hidden`, so text that doesn't fit is cut off silently. Compute the height and round it up to a multiple of 10:

  ```
  height = 80 + 15 × L + 12 × (P − 1)
  L = total paragraph lines (about width / 5.4 characters per line at the default 12px font)
  P = number of paragraphs
  ```

  For example, a 660-wide block with two one-line paragraphs needs 80 + 30 + 12 = 122, which rounds up to 130.
- Then place the pool at `title y + height + 20`.
- If the diagram needs a legend, use another `text;html=1` block outside the pool. Don't use a box with a node style.
