#!/usr/bin/env python3
"""Validation script for draw.io swimlane flowchart diagrams.

Checks compliance with draw-swimlane-flowchart rules:
- 10px grid alignment
- Fixed node sizes (action 120x60, decision 60x60 with labelWidth=40, terminal 120x40, note 200x60)
- Pool and lane geometry (pool width = sum of lane widths, startSize=0, empty value)
- Connector configuration (parent="1", explicit exits/entries, label anchor x="-1")
- Dedicated Notes layer and parenting of notes/note connectors
"""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def parse_style(style_str: str) -> dict[str, str]:
    """Parse draw.io semicolon-delimited style string into a dictionary."""
    styles = {}
    if not style_str:
        return styles
    for item in style_str.split(";"):
        item = item.strip()
        if not item:
            continue
        if "=" in item:
            k, v = item.split("=", 1)
            styles[k.strip()] = v.strip()
        else:
            styles[item] = "true"
    return styles


def validate_drawio(file_path: Path) -> tuple[list[str], list[str]]:
    """Validate a .drawio XML file against the layout specification.

    Returns:
        (errors, warnings) lists of message strings.
    """
    errors = []
    warnings = []

    if not file_path.exists():
        errors.append(f"File not found: {file_path}")
        return errors, warnings

    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
    except Exception as e:
        errors.append(f"Failed to parse XML: {e}")
        return errors, warnings

    # Locate mxGraphModel and root
    model = root.find(".//mxGraphModel")
    if model is None and root.tag == "mxGraphModel":
        model = root
    if model is None:
        errors.append("Missing <mxGraphModel> element in diagram XML.")
        return errors, warnings

    # Check grid size
    grid_size = model.get("gridSize", "10")
    if grid_size != "10":
        warnings.append(f"gridSize is '{grid_size}', recommended is '10'")

    cells_container = model.find("root")
    if cells_container is None:
        errors.append("Missing <root> element inside <mxGraphModel>.")
        return errors, warnings

    cells = cells_container.findall("mxCell")

    # Map cells by id
    cell_map = {c.get("id"): c for c in cells if c.get("id")}

    # Find layers
    layers = [c for c in cells if c.get("parent") == "0"]
    layer_ids = [c.get("id") for c in layers]
    notes_layer_ids = [
        c.get("id")
        for c in layers
        if "notes" in (c.get("value") or "").lower() or c.get("id") == "layer_notes" or "notes" in (c.get("id") or "").lower()
    ]

    if not notes_layer_ids:
        warnings.append("No dedicated 'Notes' layer detected with parent='0'.")

    # Classify elements
    pools = []
    lanes = []
    nodes = []
    notes = []
    flow_connectors = []
    note_connectors = []

    for cell in cells:
        cell_id = cell.get("id", "unknown")
        style_str = cell.get("style", "")
        styles = parse_style(style_str)
        parent_id = cell.get("parent")
        is_vertex = cell.get("vertex") == "1"
        is_edge = cell.get("edge") == "1"

        if "swimlane" in styles:
            start_size = styles.get("startSize")
            if start_size == "0" or styles.get("childLayout") == "stackLayout":
                pools.append((cell, styles))
            else:
                lanes.append((cell, styles))
        elif styles.get("shape") == "note":
            notes.append((cell, styles))
        elif is_edge:
            if styles.get("dashed") == "1" or styles.get("strokeColor") == "#d6b656":
                note_connectors.append((cell, styles))
            else:
                flow_connectors.append((cell, styles))
        elif is_vertex:
            # Check if title block
            if "text" in styles and ("<h1>" in (cell.get("value") or "") or "title" in cell_id.lower()):
                continue
            # Normal node
            nodes.append((cell, styles))

    # 1. Validate grid alignment of geometries
    for cell in cells:
        cell_id = cell.get("id", "unknown")
        geom = cell.find("mxGeometry")
        if geom is not None and cell.get("vertex") == "1":
            for attr in ("x", "y", "width", "height"):
                val_str = geom.get(attr)
                if val_str is not None:
                    try:
                        val = float(val_str)
                        if val % 10 != 0:
                            warnings.append(
                                f"Cell '{cell_id}' geometry {attr}='{val_str}' is not aligned to the 10px grid."
                            )
                    except ValueError:
                        pass

    # 2. Validate Node Dimensions & Styles
    for cell, styles in nodes:
        cell_id = cell.get("id", "unknown")
        geom = cell.find("mxGeometry")
        if geom is None:
            continue

        w = float(geom.get("width", 0))
        h = float(geom.get("height", 0))

        # Decision Node
        if "rhombus" in styles:
            if w != 60 or h != 60:
                errors.append(
                    f"Decision node '{cell_id}' must be exactly 60x60px (found {w}x{h})."
                )
            if styles.get("labelWidth") != "40":
                errors.append(
                    f"Decision node '{cell_id}' must specify labelWidth=40 for diamond text wrapping."
                )
        # Terminal Node (Start / End)
        elif styles.get("arcSize") == "50" or (styles.get("rounded") == "1" and h == 40):
            if w != 120 or h != 40:
                errors.append(
                    f"Terminal node '{cell_id}' must be exactly 120x40px (found {w}x{h})."
                )
        # Action Node
        else:
            if w != 120 or h != 60:
                errors.append(
                    f"Action node '{cell_id}' must be exactly 120x60px (found {w}x{h})."
                )

    # 3. Validate Note Dimensions & Layer
    for cell, styles in notes:
        cell_id = cell.get("id", "unknown")
        geom = cell.find("mxGeometry")
        parent_id = cell.get("parent")

        if notes_layer_ids and parent_id not in notes_layer_ids:
            errors.append(
                f"Note '{cell_id}' parent='{parent_id}' must be parented to the Notes layer ({notes_layer_ids})."
            )

        if geom is not None:
            w = float(geom.get("width", 0))
            h = float(geom.get("height", 0))
            if w != 200 or h != 60:
                errors.append(
                    f"Note '{cell_id}' must be exactly 200x60px (found {w}x{h})."
                )

    # 4. Validate Pools and Lanes
    for pool_cell, pool_styles in pools:
        pool_id = pool_cell.get("id", "unknown")
        val = pool_cell.get("value", "")
        if val:
            errors.append(f"Pool '{pool_id}' must have an empty value (found '{val}').")
        if pool_styles.get("startSize") != "0":
            errors.append(
                f"Pool '{pool_id}' must specify startSize=0 (found {pool_styles.get('startSize')})."
            )

        pool_geom = pool_cell.find("mxGeometry")
        if pool_geom is not None:
            pool_w = float(pool_geom.get("width", 0))
            pool_h = float(pool_geom.get("height", 0))

            # Find child lanes
            child_lanes = [
                l for l, _ in lanes if l.get("parent") == pool_id
            ]
            if child_lanes:
                sum_w = 0.0
                for lane in child_lanes:
                    lane_geom = lane.find("mxGeometry")
                    if lane_geom is not None:
                        sum_w += float(lane_geom.get("width", 0))
                        lane_h = float(lane_geom.get("height", 0))
                        if lane_h != pool_h:
                            errors.append(
                                f"Lane '{lane.get('id')}' height ({lane_h}) does not match pool height ({pool_h})."
                            )
                if sum_w != pool_w:
                    errors.append(
                        f"Pool '{pool_id}' width ({pool_w}) does not match sum of child lane widths ({sum_w})."
                    )

    # 5. Validate Flow Connectors
    for edge_cell, styles in flow_connectors:
        edge_id = edge_cell.get("id", "unknown")
        parent_id = edge_cell.get("parent")

        if parent_id != "1":
            errors.append(
                f"Flow connector '{edge_id}' parent='{parent_id}' must be parented to default layer '1'."
            )

        # Check explicit exits and entries
        has_exit = "exitX" in styles and "exitY" in styles
        has_entry = "entryX" in styles and "entryY" in styles
        if not (has_exit and has_entry):
            warnings.append(
                f"Flow connector '{edge_id}' should have explicit exitX/exitY and entryX/entryY coordinates."
            )

        # Check labeled connectors
        value = edge_cell.get("value", "").strip()
        if value:
            geom = edge_cell.find("mxGeometry")
            if geom is not None:
                x_val = geom.get("x")
                if x_val != "-1":
                    errors.append(
                        f"Labeled connector '{edge_id}' must anchor label at start with x='-1' (found x='{x_val}')."
                    )
            if styles.get("labelBackgroundColor") != "none":
                errors.append(
                    f"Labeled connector '{edge_id}' must set labelBackgroundColor=none."
                )

    # 6. Validate Note Connectors
    for edge_cell, styles in note_connectors:
        edge_id = edge_cell.get("id", "unknown")
        parent_id = edge_cell.get("parent")
        if notes_layer_ids and parent_id not in notes_layer_ids:
            errors.append(
                f"Note connector '{edge_id}' parent='{parent_id}' must be on the Notes layer ({notes_layer_ids})."
            )

    return errors, warnings


def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <path-to-diagram.drawio>")
        sys.exit(2)

    target_file = Path(sys.argv[1])
    print(f"Validating {target_file}...")
    errors, warnings = validate_drawio(target_file)

    if warnings:
        print(f"\n[WARNINGS] ({len(warnings)}):")
        for w in warnings:
            print(f"  - {w}")

    if errors:
        print(f"\n[ERRORS] ({len(errors)}):")
        for e in errors:
            print(f"  - {e}")
        print("\nValidation FAILED.")
        sys.exit(1)
    else:
        print("\nValidation PASSED. Diagram conforms to rules.")
        sys.exit(0)


if __name__ == "__main__":
    main()
