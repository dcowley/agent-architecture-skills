# Diagrams

System architecture diagramming and visual modeling skills for AI agents.

## Skills

- [`draw-swimlane-flowchart`](skills/draw-swimlane-flowchart/SKILL.md): Create, edit, and layout draw.io swimlane flowchart diagrams (`.drawio`) adhering to strict grid, geometry, spacing, and styling rules.

- [`draw-sequence-diagram`](skills/draw-sequence-diagram/SKILL.md): Create, edit, and layout draw.io UML sequence diagrams (`.drawio`) with lifelines, activations, messages, `alt`/`opt` frames, notes and phase banners on a strict grid.

## Requirements

- **Python 3.9+**: Standard library only; used by the bundled validation and export scripts.
- **draw.io desktop** *(optional)*: Used by `scripts/export_png.py` to render a PNG for the visual check. Set `DRAWIO_CLI` if the executable isn't on `PATH` or in the default install location.

## Skill Structure

Each diagram skill follows the [Agent Skills](https://agentskills.io/specification) layout and loads detail progressively:

* `SKILL.md`: Workflow, core sizes and spacing, gotchas, and script usage.
* `references/styles.md`: Copyable style strings and XML snippets for layers, nodes, connectors and notes.
* `assets/`: Validated diagram templates (e.g. `template.drawio`).
* `scripts/`: Self-contained scripts (`validate_drawio.py`, `export_png.py`).
