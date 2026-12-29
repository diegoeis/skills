# Composition recipes

Forms that the kit has no function for. Each recipe uses only `circle`, `text`, `path` and raw SVG, with the kit's colours.

## Venn with 3 sets

- Same radius `r` for the 3 circles, centres on an equilateral triangle with side `d`, inside `b = body(...)`: `r + d/2 ≤ b.width / 2` and `2r + d·sin 60° ≤ b.height`. Top centre `(b.cx, b.top + r)`, bottom centres `(b.cx ± d/2, top_y + d·sin 60°)`.
- **A Venn with text in its areas does not fit in 16:9.** The 960 × 540 canvas leaves a body of about 365 px high, which gives `r` ≈ 125 (with `d = r`): too small for lists of words in the areas (the sizes below assume `r` ≈ 300 and `d` ≈ 300, a body about 900 wide and 860 high). Then remove text (keep only the set names and the protagonist of the centre) or, when the user wants all the text, ask for a larger canvas, for example `size=(1000, 1050)`. Tell the user which one you did: the size is the user's choice.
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
s = defs + disc("T", f'fill="{SURFACE}" clip-path="url(#cLR)"')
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

## Light background

`DESIGN.md` has the dark theme, the default. When the user asks for a light version (for a light page or a print), render against these light tokens:

| Token | Dark (default) | Light |
|---|---|---|
| canvas | `#111111` | `#f7f7f7` |
| surface (inside of shapes) | `#1c1c1c` | `#ffffff` |
| ink | `#f7f7f7` | `#111111` |
| muted | `#a3a3a3` | `#6d6d6d` |
| line | `#3d3d3d` | `#cfcfcf` |
| scale step-1 | `#3d3d3d` | `#dddddd` |
| scale step-2 | `#6d6d6d` | `#a3a3a3` |
| accent | `#f35919` | `#f35919` |
| accent-text | `#f35919` | `#b5400c` (the bright orange is hard to read as text on light grey) |
| on-accent | `#111111` | `#111111` |

- Change the tokens, not the scene: copy the current `scripts/` and `DESIGN.md` of the skill into one temporary folder in the same run, swap the hex values in the copied front matter, and run the scene against the copied kit (the kit reads `../DESIGN.md` next to itself). This also themes Plot charts, because `plot_theme()` reads the same tokens. A regex over the scene string misses the Plot theme.
- Swap each token by its name, not by its hex value: in the dark theme some tokens share a value (`line` and `scale.step-1`, `accent` and `accent-text`).
- Text on an accent fill stays dark (`on-accent`, `#111111`) in both themes.

## Signature on finished images

To add a signature to images that are already approved, edit their SVG files. Do not draw the scenes again: it is slower and can change the content.

1. Import the current kit. Remove the `<style>` with the font import from each SVG, and add the signature before `</svg>`, with the values that `_frame()` uses:

```python
import image_kit as K
sig = K.text(K.WIDTH - K.MARGIN, K.HEIGHT - K.MARGIN_BOTTOM, "<signature>",
             K.font("label-sm")[0], K.MUTED, "end", mono=True)
svg = svg.replace("</svg>", f'<g data-sig="1">{sig}</g></svg>')
```

2. Load it in Chrome with `K._page(svg)` and compare the box of the signature with the box of each element of `g[data-scene]`, with about 14 px free. When one touches, scale only that group, with its top fixed, until it ends at `K.HEIGHT - 2 * K.MARGIN_BOTTOM`. A scale near 0.88 was enough for full bodies and stays readable; below about 0.85, draw the scene again with `signature=`.
3. Render the PNG at `--force-device-scale-factor=2` and save the SVG with `K._embed_fonts()`. With several Chrome processes at the same time, give each one its own `--user-data-dir`.
4. Write to a temporary folder, look at the contact sheet, and only then replace the files. Upload the images again where a hosted copy is in use: the old URL keeps the old image.
