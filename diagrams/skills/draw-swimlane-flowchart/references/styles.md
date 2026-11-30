# Styles and XML Snippets

Copy these style strings exactly. The validator identifies shapes by their style.

## Style Strings

| Element | Style | Size |
| --- | --- | --- |
| Action | `rounded=0;fillColor=#f5f5f5;strokeColor=#666666;fontSize=8;spacing=2;whiteSpace=wrap;html=1;` | 120 × 60 |
| Decision | `rhombus;overflow=visible;labelWidth=40;fillColor=#f5f5f5;strokeColor=#666666;fontSize=8;spacing=2;whiteSpace=wrap;html=1;` | 60 × 60 |
| Start terminal | `rounded=1;arcSize=50;fillColor=#dae8fc;strokeColor=#6c8ebf;fontSize=8;spacing=2;whiteSpace=wrap;html=1;` | 120 × 40 |
| End (success) | `rounded=1;arcSize=50;fillColor=#d5e8d4;strokeColor=#82b366;fontSize=8;spacing=2;whiteSpace=wrap;html=1;` | 120 × 40 |
| End (failure) | `rounded=1;arcSize=50;fillColor=#f8cecc;strokeColor=#b85450;fontSize=8;spacing=2;whiteSpace=wrap;html=1;` | 120 × 40 |
| Note | `shape=note;size=14;fillColor=#fff2cc;strokeColor=#d6b656;align=left;verticalAlign=top;fontSize=8;whiteSpace=wrap;html=1;` | 200 × 60 |
| Note connector | `endArrow=none;dashed=1;strokeColor=#d6b656;` | none |
| Flow connector | `edgeStyle=orthogonalEdgeStyle;rounded=1;arcSize=10;endArrow=block;endFill=1;strokeColor=#666666;` plus exit and entry points | none |
| Connector label | `labelBackgroundColor=none;fontSize=8;spacing=4;align=…;verticalAlign=…;` | none |
| Lane | `swimlane;startSize=30;fontSize=11;strokeColor=#666666;fillColor=#ffffff;html=1;whiteSpace=wrap;` | fits its columns + 60 margins × pool height |
| Pool | `swimlane;html=1;childLayout=stackLayout;resizeParent=1;resizeParentMax=0;startSize=0;horizontal=0;horizontalStack=1;strokeColor=#666666;fillColor=none;` | Σ lane widths × lane height |
| Title block | `text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=top;whiteSpace=wrap;overflow=hidden;` | wide and tall enough for its text (usually the pool width) |

Don't use circles, dots or pills in place of these shapes, and don't use containers or groups.

## Layers

```xml
<mxCell id="0" />
<mxCell id="1" parent="0" />
<!-- title, pool, lanes, nodes and flow connectors go here -->
<mxCell id="layer_notes" value="Notes" parent="0" />
<!-- notes and note connectors go here -->
```

## Node (lane-relative coordinates)

```xml
<mxCell id="validate" parent="lane_system" vertex="1" value="Validate request"
  style="rounded=0;fillColor=#f5f5f5;strokeColor=#666666;fontSize=8;spacing=2;whiteSpace=wrap;html=1;">
  <mxGeometry x="60" y="190" width="120" height="60" as="geometry" />
</mxCell>
```

## Straight Connector

```xml
<mxCell id="flow_3" parent="1" source="validate" target="d_valid" edge="1"
  style="edgeStyle=orthogonalEdgeStyle;rounded=1;arcSize=10;endArrow=block;endFill=1;strokeColor=#666666;exitX=0.5;exitY=1;exitDx=0;exitDy=0;exitPerimeter=0;entryX=0.5;entryY=0;entryDx=0;entryDy=0;entryPerimeter=0;">
  <mxGeometry relative="1" as="geometry" />
</mxCell>
```

## Labelled Connector with Waypoints (Side Loop-back)

The first segment goes right, so the label uses `align=left;verticalAlign=bottom`. The waypoints are absolute.

```xml
<mxCell id="flow_retry" parent="1" source="d_retry" target="fetch" edge="1" value="retry"
  style="edgeStyle=orthogonalEdgeStyle;rounded=1;arcSize=10;endArrow=block;endFill=1;strokeColor=#666666;exitX=1;exitY=0.5;exitDx=0;exitDy=0;exitPerimeter=0;entryX=1;entryY=0.5;entryDx=0;entryDy=0;entryPerimeter=0;labelBackgroundColor=none;fontSize=8;spacing=4;align=left;verticalAlign=bottom;">
  <mxGeometry relative="1" x="-1" as="geometry">
    <Array as="points">
      <mxPoint x="400" y="580" />
      <mxPoint x="400" y="460" />
    </Array>
    <mxPoint as="offset" />
  </mxGeometry>
</mxCell>
```

## Note

```xml
<mxCell id="note_submit" parent="layer_notes" vertex="1"
  value="&lt;b&gt;Note&lt;/b&gt;&lt;br&gt;Payload must conform to the OpenAPI schema."
  style="shape=note;size=14;fillColor=#fff2cc;strokeColor=#d6b656;align=left;verticalAlign=top;fontSize=8;whiteSpace=wrap;html=1;">
  <mxGeometry x="-120" y="380" width="200" height="60" as="geometry" />
</mxCell>
```
