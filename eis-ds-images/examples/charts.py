"""Write the chart examples line-chart.svg and bars.svg. Run: python3 examples/charts.py OUTPUT_FOLDER

Model for charts: Observable Plot draws each chart with the theme T (see plot() in
scripts/image_kit.py), inside the body of the frame (see body()). The subjects and numbers
are fictional. line-chart also shows the place of a signature, with a neutral text.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from image_kit import *

OUT = Path(sys.argv[1])

# Behaviour over time: no numbers, the accent on the stretch that matters.
rise = [{"x": x, "y": 0.03 + 0.74 * (1 - (1 - x / 52) ** 3)} for x in range(1, 53, 2)]
head, sub, sign = "Learning reaches a plateau", "skill over practice, a behaviour without numbers", "example.com"
b = body(sub, sign)
s = plot(0, b.top, 960, b.height, """{
  marginLeft: 70, marginRight: 60, marginTop: 10, marginBottom: 30,
  x: {domain: [0, 100], axis: null}, y: {domain: [0, 1], axis: null},
  marks: [
    Plot.arrow([{x1: 0, y1: 0, x2: 0, y2: 1}, {x1: 0, y1: 0, x2: 100, y2: 0}],
               {...T.arrow, x1: "x1", y1: "y1", x2: "x2", y2: "y2"}),
    Plot.text(["skill"], {...T.axisLabel, x: 0, y: 1, dx: 16, dy: 5, textAnchor: "start"}),
    Plot.text(["practice"], {...T.axisLabel, x: 100, y: 0, dy: 25, textAnchor: "end"}),
    Plot.line(data, {...T.dataLine, x: "x", y: "y", curve: "monotone-x"}),
    Plot.line([[52, 0.77], [95, 0.77]], {...T.dataLine, stroke: T.accent}),
    Plot.dot([[52, 0.77]], {r: 6.75, fill: T.accent}),
    Plot.text(["the same practice stops working"],
              {...T.accentLabel, x: 52, y: 0.77, dy: -24, textAnchor: "start", lineAnchor: "bottom"})
  ]}""", rise)
draw(OUT / "line-chart", s, head, sub, signature=sign)

# Quantities: bars from a common zero, labels next to the data.
head, sub = "Where the week goes", "hours per week, fictional data"
b = body(sub)
week = [{"label": "Meetings", "hours": 16}, {"label": "Messages", "hours": 11},
        {"label": "Planned work", "hours": 8}, {"label": "Reviews", "hours": 5}]
s = plot(0, b.top + 10, 960, 270, """{
  marginLeft: 254, marginRight: 62, marginTop: 0, marginBottom: 0,
  x: {domain: [0, 18], axis: null},
  y: {domain: data.map(d => d.label), axis: null, paddingInner: 0.42, paddingOuter: 0.21},
  marks: [
    Plot.barX(data, {x: "hours", y: "label", rx: T.radius,
                     fill: d => d.label === "Planned work" ? T.accent : T.ink}),
    Plot.text(data, {...T.text, x: 0, y: "label", text: "label", dx: -24, textAnchor: "end"}),
    Plot.text(data, {...T.label, fontSize: 18, x: "hours", y: "label", text: "hours", dx: 16, textAnchor: "start"})
  ]}""", week)
draw(OUT / "bars", s, head, sub)

# The repo keeps the examples only as SVG: in examples/, remove the PNGs that draw() also writes.
# In any other folder the PNGs stay, as in a real run.
if OUT.resolve() == Path(__file__).resolve().parent:
    for name in ("line-chart", "bars"):
        (OUT / f"{name}.png").unlink(missing_ok=True)
