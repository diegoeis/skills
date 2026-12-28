"""Complete scenes in the style. Run: python3 examples.py OUTPUT_FOLDER

They show the style in different forms. The subjects and numbers are fictional.
"""
import math
import sys
from pathlib import Path

from image_kit import *

OUT = Path(sys.argv[1])

# Flow that divides: a cause and its two results.
s = title("When a decision waits")
s += box(50, 150, 270, 170, "Nobody owns\nthe decision") + arrow(332, 235, 392, 235)
s += box(404, 150, 230, 170, "The team\nwaits or guesses")
s += arrow(646, 215, 704, 188) + arrow(646, 255, 704, 282)
s += box(716, 146, 234, 76, "Lost time", stroke=ACCENT) + box(716, 248, 234, 76, "Rework", stroke=ACCENT)
s += note(388, "Both cost more than a wrong decision made early", 20)
draw(OUT / "flow", 430, s)

# Comparison: two blocks with the same structure.
s = title("Two ways to release")
for x, head, lines, remark, main in (
    (50, "Once a quarter", ("Many changes together", "Long test phase", "Late feedback"), "A fault is hard to find", False),
    (560, "Once a day", ("One change at a time", "Short tests", "Feedback on the same day"), "A fault has one suspect", True),
):
    s += box(x, 140, 390, 220) + text(x + 195, 184, head, 24, anchor="middle") + rule(x, 210, x + 390)
    for i, line in enumerate(lines):
        s += text(x + 195, 257 + i * 28, line, 19, MUTED, "middle", fit=366)
    s += box(x, 384, 390, 70, remark, 18, CANVAS, ACCENT if main else MUTED, dashed=True)
s += arrow(456, 250, 544, 250)
draw(OUT / "comparison", 500, s)

# Behaviour over time: no numbers, the accent on the stretch that matters.
s = title("Learning reaches a plateau")
s += arrow(70, 450, 70, 150) + arrow(70, 450, 940, 450)
s += text(86, 160, "skill", 14, MUTED, mono=True) + text(940, 480, "practice", 14, MUTED, "end", mono=True)
s += curve("M74 440C180 300 300 220 520 220") + curve("M520 220H900", accent=True) + dot(520, 220)
s += text(520, 196, "the same practice stops working", 15, ACCENT_TEXT, mono=True)
draw(OUT / "line-chart", 520, s)

# Quantities: bars from a common zero, labels next to the data.
s = title("Where the week goes") + subtitle("hours per week, fictional data")
for i, (label, hours) in enumerate((("Meetings", 16), ("Messages", 11), ("Planned work", 8), ("Reviews", 5))):
    y, main = 170 + i * 62, label == "Planned work"
    s += text(230, y + 25, label, 20, INK, "end") + bar(254, y, hours * 38, 36, ACCENT if main else INK)
    s += text(254 + hours * 38 + 16, y + 24, str(hours), 18, MUTED, mono=True)
draw(OUT / "bars", 440, s)

# Cycle: a process that repeats, with a clear direction.
s = title("A feedback loop")
cx, cy, r = 500, 330, 170
for angle, label, main in ((-90, "Build", False), (0, "Measure", False), (90, "Learn", True), (180, "Decide", False)):
    x, y = cx + r * math.cos(math.radians(angle)), cy + r * math.sin(math.radians(angle))
    s += box(round(x - 80), round(y - 32), 160, 64, label, 20, ACCENT if main else WHITE, ACCENT if main else INK)
for start in (-55, 20, 125, 200):
    s += arc_arrow(cx, cy, r, start, start + 35)
s += note(580, "The loop is worth what the team learns in it", 20)
draw(OUT / "cycle", 620, s)

# Technical drawing: an object in thin line, with the parts named.
s = title("What a signal needs")
s += box(300, 170, 400, 230) + circle(410, 285, 70) + circle(410, 285, 52, stroke=LINE, width=1)
for i in range(-3, 4):
    for j in range(-3, 4):
        if i * i + j * j < 12:
            s += dot(410 + i * 13, 285 + j * 13, 2, INK)
s += circle(590, 250, 34) + path("M590 250L612 228", INK, 3) + rule(530, 330, 660)
for i in range(6):
    s += path(f"M{530 + i * 26} 330v{14 if i in (0, 5) else 8}", LINE, 1)
s += dot(660, 200, 7) + path("M480 170L540 110", INK)
s += path("M328 285H230", LINE, 1) + text(218, 290, "source", 15, MUTED, "end", mono=True)
s += path("M636 250H770", LINE, 1) + text(782, 255, "tuning", 15, MUTED, mono=True)
s += path("M676 200H770", LINE, 1) + text(782, 205, "proof it works", 15, ACCENT_TEXT, mono=True)
s += note(456, "A message without proof of arrival is only noise", 20)
draw(OUT / "technical-drawing", 500, s)
