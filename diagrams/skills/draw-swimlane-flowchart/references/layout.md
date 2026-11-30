# Layout: Lanes, Columns and Rows

Plan the whole lattice before you write any XML. When every node sits on a planned column and row, the spacing rules hold automatically. All coordinates below are relative to the lane, which is how draw.io stores child cells.

## Lanes

- **Order.** If the spec fixes the lane order, keep it. Otherwise, put the actor that triggers the flow on the left and order the other lanes by when they first appear. Then swap lanes where that shortens long cross-lane connectors.
- **Crossing an intermediate lane** is acceptable only when the connector is a straight horizontal line, on a row where it touches no node, label or note in that lane.
- **Width.** Lanes are sized by their nodes and routing lines only. Notes don't count.

  ```
  lane width = 60 + Σ column envelopes + 60 × (columns − 1) + 60 × (vertical routing lines in the lane) + 60
  ```

  For example, one action column is 240 wide, two action columns are 420, and one column with a bypass line on one side is 300.
- **Header.** Use `startSize=30`. The first row starts at least 60px below the header, so its top is at y = 90 in lane coordinates.
- **Pool.** Use `startSize=0` and an empty value. The pool width is the sum of the lane widths. Every lane has the same height as the pool. Each lane's `x` in the pool is the sum of the widths of the lanes before it.

## Columns

- **Envelope.** A column envelope is 120 wide if the column holds any action or terminal, and 60 if it holds only decisions. Every node in a column is centred on the column's centre line: `node x = envelope left + (envelope − node width) / 2`. So a diamond in a 120 envelope sits 30px in from the envelope's left edge.
- **Position.**

  ```
  envelope left = 60 + Σ (previous envelopes + 60) + 60 × (vertical routing lines to its left)
  ```

  With only action columns and no routing lines, the column pitch is 180 (x = 60, 240, 420, …).
- **Allocation.**
  - Put the main (happy) path in one column of its lane.
  - Give each independent branch (for example, cold start and warm start) its own columns. Order the columns so the branches don't cross each other or the main path. A branch that leaves a decision to the right goes in a column to the right.
  - When a decision's side exit leads to a node in the next column, put that node on the decision's row so the connector is a straight line.
  - Where branches converge, use one shared node. Place it so that each incoming connector needs at most one bend.

## Rows

Rows are shared across all lanes, so connectors between lanes stay straight.

- The first row's top is at 90.
- A row is 60 high if it holds any action or decision, and 40 high if it holds only terminals.
- `next row top = row top + row height + 60`. Add another 60 for each horizontal routing line that runs between the two rows.
- The row pitch is therefore 120 for 60px rows and 100 for rows that hold only terminals.
- Put 60px nodes at the row top. In a 60px row, the 60px edge gap takes priority over centring a terminal:

  | Terminal in a 60px row | Top |
  | --- | --- |
  | Connected horizontally (enters or leaves through a side) | row top + 10 (centred, so the line is straight) |
  | Entered from above | row top (keeps the 60px gap above) |
  | Start terminal leaving downward | row top + 20 (keeps the 60px gap below) |

- `lane height = last row top + last row height + 60`. Add another 60 for each horizontal routing line below the last row.
- Only use a larger gap when alignment or routing needs it. In that case, move the whole row or column; never nudge a single node.

## Absolute Placement

- The title block sits at the pool's x and is as wide as the pool. Its bottom edge is 20px above the pool top (see [notes-and-title.md](notes-and-title.md)).
- `pool y = title y + title height + 20`.
- To get an absolute position, add up the offsets: `pool x + lane x + node x` and `pool y + node y`.

## Worked Example (assets/template.drawio)

- **Lanes:** Client / User has one column and is 240 wide. System / Backend has two columns and is 60 + 120 + 60 + 120 + 60 = 420 wide. The pool is 660 wide.
- **Rows:**

  | Row | Top | Contents |
  | --- | --- | --- |
  | 0 | 90 | start terminal only, so the row is 40 high |
  | 1 | 190 | Submit request and Validate request (straight cross-lane connector) |
  | 2 | 310 | Valid? decision at x = 90 (centred in a 120 envelope), with the rejected terminal at top 320 (centred, so the "no" line is straight) |
  | 3 | 430 | Request processed terminal only |

- **Height:** the lane height is 430 + 40 + 60 = 530.
- **Title and pool:** the title is at y = 40 with height 130, so the pool is at y = 190.

## Parallel Flows

There is no fork bar. When the flow splits unconditionally:

- Draw a separate connector to each target, all leaving from the same exit point.
- Label one connector only.
- Attach a note to the source that says the flow follows all paths.
- Align the targets on the same row.
