# Connector Routing

Every flow connector is orthogonal, sits on layer `1` (`parent="1"`), and has explicit exit and entry points plus a waypoint at every bend. Waypoints use absolute coordinates.

## Exit and Entry Points

- Use side midpoints only: top `0.5,0`, right `1,0.5`, bottom `0.5,1`, left `0,0.5`. Always set `exitPerimeter=0` and `entryPerimeter=0`.
- **Forward flow** leaves through the bottom and enters through the top.
- **Same row:** leave through the side facing the target and enter through the opposite side. Draw a straight line.
- **Decisions:** the main outcome continues down from the bottom. The other outcome leaves from the side facing its target. Two outgoing connectors never share an exit point, except for parallel flows.
- **Several connectors into one node:** each connector enters through the side that faces its source.

  | Source position | Entry side |
  | --- | --- |
  | Directly above | top |
  | Above and to the left | left |
  | Above and to the right | right |
  | Same row | nearer side |
  | Below (loop-back) | a side; see Loop-backs |

  Use one connector per side, so each needs at most one bend. If more connectors arrive than there are free sides, let the extra ones converge on an existing entry point with a shared final segment. Never use two different points on the same side.

## Waypoints

A waypoint is required at every bend. Only a single straight segment needs no waypoints. Consecutive points (exit, waypoints, entry) must share x or y. The first segment leaves the exit side outward, and the last segment approaches the entry side from outside.

| Shape | Typical use | Waypoints |
| --- | --- | --- |
| Straight | same column or same row | none |
| L (one bend) | bottom exit into a side, or side exit into the top | `(exit.x, entry.y)` or `(entry.x, exit.y)` |
| U (two bends) | bypass or loop-back on a routing line at `X` | `(X, exit.y)`, `(X, entry.y)` |
| Z (two bends) | bottom exit into the top of another column | `(exit.x, Y)`, `(entry.x, Y)`, where `Y` is the middle of the row gap |

Prefer an L into the side that faces the source over a Z.

## Routing Lines (Bypasses)

A routing line is a segment that runs beside a column, such as a bypass or a side loop-back.

- Keep it 60px from the outermost edge of the nodes it runs beside, 60px from lane edges, and 60px from parallel routing lines.
- Each vertical routing line adds 60 to the lane width (see [layout.md](layout.md)). A single line between a column and the lane edge therefore sits halfway across a 120px margin.
- Example: a left-to-left bypass at x = 1120, with the lane edge at 1060 and the node's left edge at 1180, uses waypoints `(1120, exit.y)` and `(1120, entry.y)`.

## Loop-backs

Avoid upward connectors. Use them only for real retries or loop-backs, with one of these two patterns:

1. **Up the centre line.** Leave the source's top, go straight up its centre line, then make one bend into the side of the target that faces it. Use this when the target is in another column and the vertical line passes no node.
2. **Side loop.** Leave the side of the source, go out to a routing line, travel up it, then come back into the same side of the target. Use this when the target is in the same column, or when pattern 1 would pass through a node. Pick the side that has free space, away from other columns.

A loop-back always enters through a side, never the top (which is reserved for forward flow) or the bottom.

## Crossing Lanes

Connectors between lanes are horizontal. They are straight when both nodes sit on the same row. A connector may pass through an intermediate lane only on a row where it touches nothing in that lane.

## Crossings and Line Jumps

- Remove crossings first by reordering columns, lanes or entry sides.
- If a crossing is unavoidable, the **horizontal** segment jumps. draw.io draws the arc on the connector that comes **later in the XML**. So set `jumpStyle=arc` on the connector whose horizontal segment crosses, and place it after the connector it crosses.
- Don't add `jumpStyle` to connectors that don't need it.

## Labels

- Put the label text in the connector's `value` (for example `value="yes"`). Don't use separate `edgeLabel` cells.
- Anchor the label at the start of the connector:

  ```xml
  <mxGeometry relative="1" x="-1" as="geometry">
    <mxPoint as="offset" />
  </mxGeometry>
  ```

- Add `labelBackgroundColor=none;fontSize=8;spacing=4;` plus the alignment for the direction of the **first segment**:

  | First segment | `align` | `verticalAlign` | Label sits |
  | --- | --- | --- | --- |
  | Right | `left` | `bottom` | above the line, right of the start |
  | Down | `left` | `top` | right of the line, below the start |
  | Left | `right` | `top` | below the line, left of the start |
  | Up | `right` | `bottom` | left of the line, above the start |

- Label every connector that leaves a decision.

For complete connector XML, see [styles.md](styles.md).
