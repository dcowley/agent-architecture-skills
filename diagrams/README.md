# Diagrams

System architecture diagramming and visual modeling skills for AI agents.

## Skills

- [`draw-swimlane-flowchart`](skills/draw-swimlane-flowchart/SKILL.md): Create, edit, and layout draw.io swimlane flowchart diagrams (`.drawio`) adhering to strict grid, geometry, spacing, and styling rules.

## Requirements

- **Python 3.9+**: Standard library only; used by bundled diagram validation scripts.
- **draw.io** *(optional)*: Desktop app or CLI tool for headless image export and rendering:
  ```bash
  draw.io -x -f png -o output.png diagram.drawio
  ```

## Skill Structure

Each diagram skill is organized following progressive disclosure:

* `SKILL.md`: Core instructions, geometry constraints, styling rules, and layout workflows.
* `assets/`: Validated diagram templates (e.g. `template.drawio`).
* `scripts/`: Self-contained verification scripts (e.g. `validate_drawio.py`).
