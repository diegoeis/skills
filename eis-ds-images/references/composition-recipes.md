# Composition recipes

Forms that the kit has no function for. Each recipe uses only `circle`, `text`, `path` and raw SVG, with the kit's colours.

## Venn with 3 sets

- Same radius `r` for the 3 circles, centres on an equilateral triangle with side `d`. On a 1000 px canvas the margins give `r + d/2 ≤ 450`. Top centre `(500, 50 + r)`, bottom centres `(500 ± d/2, top_y + d·sin 60°)`, canvas height `bottom_y + r + 40`.
- Choose `d` from the text, not from the source image: with `d ≈ 1.17 × r` (r ≈ 280) the pairwise lenses are too narrow for lists of words in Geist Mono 14, and lines touch the circles. When the overlap areas hold text, start with more overlap (`d ≈ r`, r ≈ 300) and widen only if the outer areas become too small.
- Circles: ink outline, no fill. The sets are equal, so they get the same style.
- Mark an overlap area with nested `clipPath`, not with a hand-made arc path:

```python
def disc(k, extra=""):
    x, y = C[k]
    return f'<circle cx="{x}" cy="{y}" r="{R}" {extra}/>'

defs = "<defs>" + "".join(f'<clipPath id="c{k}">{disc(k)}</clipPath>' for k in C)
for a, b in (("L", "R"), ("T", "R"), ("T", "L")):
    inner = disc(a, 'clip-path="url(#c%s)"' % b)   # no backslash inside an f-string expression
    defs += f'<clipPath id="c{a}{b}">{inner}</clipPath>'
defs += "</defs>"
# area common to the 3: fill, then an accent edge from each circle, clipped to the other two
s = defs + disc("T", f'fill="{WHITE}" clip-path="url(#cLR)"')
for k, pair in (("T", "LR"), ("L", "TR"), ("R", "TL")):
    s += disc(k, f'fill="none" stroke="{ACCENT}" stroke-width="{OUTLINE}" clip-path="url(#c{pair})"')
```

- Text: set name as a heading of a part (24, ink). The words of each area are labels (Geist Mono 14, muted), centred on the area. The protagonist of the centre area uses the accent text colour.

## Text inside a circle or an overlap area

`draw()` does not know the borders of an area. Before you place a line, calculate the free width at its baseline:

- Half chord of a circle at height y: `sqrt(r² − (y − cy)²)`. The area of a set or of an overlap is the intersection of the circle intervals at that y, minus the intervals of the circles it excludes.
- Width of a Geist Mono line ≈ characters × 0.6 × size (14 px → about 8.4 px per character). Leave about 12 px free on each side.
- Put this check in the scene and stop before `draw()` when a line fails: sample points along the line's box (plus the free margin, at the baseline and at cap height) and test that each point is inside exactly the circles of its area. Looking at the PNG alone misses lines that touch by a few pixels.
- When a line does not fit, break it into more lines (keep the order of the words) or move the block to a wider height. Do not go below the minimum type sizes of `DESIGN.md`.
- Lens-shaped areas get narrow fast towards their ends: put the longest line in the widest part.

## Dark background

`DESIGN.md` has only the light theme. When the user asks for a dark version, render against dark tokens and say that the palette is a proposal, not an eis-ds value:

| Token | Light | Dark |
|---|---|---|
| canvas | `#f7f7f7` | `#111111` |
| white (inside of shapes) | `#ffffff` | `#1c1c1c` |
| ink | `#111111` | `#f7f7f7` |
| muted | `#6d6d6d` | `#a3a3a3` |
| line, scale step-1 | `#cfcfcf`, `#dddddd` | `#3d3d3d` |
| scale step-2 | `#a3a3a3` | `#6d6d6d` |
| accent-text | `#b5400c` | `#f35919` (the dark orange is unreadable on black) |

- Change the tokens, not the scene: copy the current `scripts/` and `DESIGN.md` of the skill into one temporary folder in the same run, swap the hex values in the copied front matter, and run the scene against the copied kit (the kit reads `../DESIGN.md` next to itself). This also themes Plot charts, because `plot_theme()` reads the same tokens. A regex over the scene string misses the Plot theme.
- Text on an accent fill stays dark (`#111111`), as in the light theme.
