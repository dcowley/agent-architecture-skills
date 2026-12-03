# Sequence diagram XML snippets

Copyable `mxCell` snippets. Replace the colour placeholders (`FILL`, `STROKE`, …) and `{…}` with values. All cells use `parent="1"` unless noted. Escape `<`, `>`, `&`, `"` in `value`/`style` (`&lt;`, `&gt;`, `&amp;`, `&quot;`).

## Document

Page view is off (`page="0"`). Put every cell below inside `<root>` after cells `0` and `1`.

```xml
<mxfile>
  <diagram id="seq" name="Sequence">
    <mxGraphModel grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="0" pageScale="1" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

## Lifeline (header 160×60 at y=10)

```xml
<mxCell id="L1" parent="1" vertex="1" value="Name" style="html=1;shape=umlLifeline;perimeter=lifelinePerimeter;whiteSpace=wrap;container=1;dropTarget=0;collapsible=0;recursiveResize=0;outlineConnect=0;portConstraint=eastwest;newEdgeStyle={&quot;edgeStyle&quot;:&quot;sequenceEdgeStyle&quot;,&quot;libavoidRouting&quot;:0,&quot;curved&quot;:0,&quot;rounded&quot;:0};lifelineDashed=1;strokeWidth=1;rounded=1;absoluteArcSize=1;arcSize=6;size=60;lifelineMirror=0;fontFamily=Helvetica;fontSize=12;fillColor=FILL;strokeColor=STROKE;">
  <mxGeometry x="{centre-80}" y="10" width="160" height="{total}" as="geometry" />
</mxCell>
```

A stereotype is a first line in `value`: `«external»&lt;br&gt;Name`.

## Activation box (10px wide)

```xml
<mxCell id="A1" parent="1" vertex="1" style="html=1;points=[];perimeter=orthogonalPerimeter;outlineConnect=0;targetShapes=umlLifeline;portConstraint=eastwest;newEdgeStyle={&quot;curved&quot;:0,&quot;rounded&quot;:0};strokeWidth=1;fontSize=12;fontFamily=Helvetica;fillColor=FILL;strokeColor=STROKE;">
  <mxGeometry x="{centre-5}" y="{first connector y}" width="10" height="{h}" as="geometry" />
</mxCell>
```

Nested box: `x = parent x + 5`.

## Messages

Shared base: `edgeStyle=sequenceEdgeStyle;libavoidRouting=0;curved=0;rounded=0;fontSize=12;labelBackgroundColor=none;strokeWidth=1;fontFamily=Helvetica;verticalAlign=bottom;spacingBottom=2;`

| Kind | Add to style |
| --- | --- |
| Sync call | `endArrow=block;endSize=9;` |
| Async call or signal | `endArrow=open;endSize=9;` |
| Reply | `endArrow=open;endSize=9;dashed=1;` |

```xml
<mxCell id="M1" edge="1" parent="1" source="A1" target="A2" value="doWork()" style="endArrow=block;endSize=9;{base}">
  <mxGeometry relative="1" as="geometry">
    <Array as="points"><mxPoint x="{target x}" y="{y}" /></Array>
    <mxPoint x="{source x}" y="{y}" as="sourcePoint" />
  </mxGeometry>
</mxCell>
```

`source`/`target` are the activation boxes (the lifeline where no box exists). Source and target points sit on the same y.

### Self-message

`source` is the parent box, `target` the nested box. Use `rounded=1` in place of `rounded=0`. The loop leaves the parent's right edge at y and arrives at the nested box's right edge at y+30. The nested box is 20px high, starts at y+30, x = parent x + 5.

## Frame (`alt` / `opt`)

```xml
<mxCell id="F1" parent="1" vertex="1" value="alt" style="html=1;shape=umlFrame;dashed=1;fixDash=1;dashPattern=2 2;strokeWidth=1;pointerEvents=0;dropTarget=0;fontSize=12;align=center;verticalAlign=middle;fontFamily=Helvetica;height=20;width=50;strokeColor=STROKE;fillColor=TAB_FILL;">
  <mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry" />
</mxCell>
<!-- guard: child of the frame, frame-relative geometry -->
<mxCell id="F1g" parent="F1" vertex="1" value="[guard]" style="text;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;whiteSpace=wrap;fontSize=12;fontFamily=Helvetica;">
  <mxGeometry x="60" width="{w-60}" height="20" as="geometry" />
</mxCell>
<!-- operand divider (alt only): width equals the frame width -->
<mxCell id="F1d" parent="F1" vertex="1" style="shape=line;dashed=1;fixDash=1;dashPattern=2 2;fontFamily=Helvetica;strokeColor=STROKE;">
  <mxGeometry y="{divider y relative}" width="{w}" height="1" as="geometry" />
</mxCell>
<!-- second guard: same style and x, y = divider y (relative), height 20 -->
```

## Note

```xml
<mxCell id="N1" parent="1" vertex="1" value="Line one&#xa;Line two" style="shape=note;strokeWidth=1;fontSize=12;size=20;whiteSpace=wrap;html=1;backgroundOutline=1;fillColor=NOTE_FILL;strokeColor=NOTE_STROKE;align=left;perimeterSpacing=0;spacing=10;fontFamily=Helvetica;">
  <mxGeometry x="{x}" y="{y}" width="{w}" height="{40|60|80}" as="geometry" />
</mxCell>
```

## Phase banner

```xml
<mxCell id="B1" parent="1" vertex="1" value="Phase title" style="html=1;fillColor=BANNER_FILL;strokeColor=BANNER_STROKE;fontFamily=Helvetica;fontSize=12;fontColor=BANNER_TEXT;">
  <mxGeometry x="{first centre-20}" y="{y}" width="{span}" height="40" as="geometry" />
</mxCell>
```
