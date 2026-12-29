---
name: eis-ds-images
description: Create images for articles, posts, documents and slides in the visual style of eis-ds - diagrams, flows, comparisons, charts, concept drawings and covers. Use when the user asks for an image, diagram, chart or illustration ("faz uma imagem para esse texto", "cria um diagrama", "ilustra essa ideia", "make a diagram of"), or asks to redo an existing image in this style. The user gets a PNG at double size; an SVG copy is kept only as an editable file. Not for interfaces or web pages (use eis-ds itself), photos or screenshots.
author: Diego Eis
---

# eis-ds-images

Makes images that look like one family. The base is [eis-ds](https://diegoeis.github.io/eis-ds/), a minimal retrofuturist design system. The images take its visual language (colour, type, line, space) and not its interface components.

The images have a dark background by default. When the user asks for a light background, use the light tokens of `references/composition-recipes.md` (section "Light background").

`DESIGN.md` defines the style, in the [DESIGN.md format](https://github.com/google-labs-code/design.md/blob/main/docs/spec.md): the tokens in its front matter, and what the style is, what to do and what not to do in its sections. Read it in full before you draw. `scripts/image_kit.py` reads the tokens from it, so a change in `DESIGN.md` changes every image.

## Needs

- Python 3.9 or later, standard library only.
- Chrome or Chromium, to turn the drawing into a PNG. Set `CHROME` to its path when it is not in a usual place.
- Network, for the Geist fonts and for the chart libraries (d3 and Observable Plot, from jsdelivr). With no network the images use Helvetica, and charts are drawn by hand (see "Charts").

## Steps

1. **Find the idea.** Read the text the image is for. Write in one sentence what the reader must understand from the image. When the user did not say which images to make, list the candidates (where, what it shows, why) and let the user choose.
2. **Choose the form** from the idea, with the section "Form follows the idea" of `DESIGN.md`. When the user gives an existing image, its content is the spec: keep its elements, connections, order and texts, and change only the look. Keep its texts word for word, typos included, and name the doubtful ones to the user: a silent fix is invented content. When the source is a text format (`.excalidraw`, `.svg`), compare its texts with the texts of the new SVG in code: a changed word is easy to miss by eye. You may break a list of words into more lines so it fits, but keep the order. When an element breaks a rule of `DESIGN.md` (a paragraph, a second accent), leave it out or adapt it and say so. Change or drop a source element only for a rule that `DESIGN.md` actually states. Read the rule before you cite it, because a remembered rule that does not exist changes the content (for example, replacing a product name the source showed with a generic term). An image adapted from someone else's slide or chart keeps that author's content. Translate its texts only when the user asks, and stay faithful to the source. Its caption credits the origin ("Adaptado de {autor}, {título} ({ano})") with a link to the source page. The caption only states where the image came from: the text of the piece stays the author's own.

   **Images for the blocks of an article:** the user may ask for abstract images that evoke the theme of each block instead of explanatory diagrams. For these, use the forms "An object or a concept" or "A cover": one technical line drawing, a short title and a lot of space. Make one image per block and keep the style rules. In the report, give the metaphor of each image and why it fits its block. Flag each image that the reader understands only with its caption: in that case the rule of `DESIGN.md` asks for a diagram, and the user decides.
3. **Write the frame.** Every image has a title (required) and may have a subtitle. The title says the idea; the subtitle says what the image shows, the unit and the source when there is data. For images that go in a published article or post, ask once, before you render, if they carry a signature (a site, a name, a handle) and with which text, unless the user or their rules already said it: a signature found missing after the upload costs a second render and upload of the whole set. Never invent the text. For other images, add one only when the user asks. The canvas is 960 × 540 (16:9); use another `size` only when the user asks for it.
4. **Draw it.** Write a Python scene in a temporary folder that imports `scripts/image_kit.py` from this skill's folder, which holds the tokens and the basic shapes. Do not reuse a copy of the kit or the examples from an earlier run: an old copy does not get later changes to the skill (new tokens, Plot), so the image comes out in an old version. (The light version copies the kit on purpose, fresh, in the same run.) `examples/*.svg` are complete images in the style: read them and imitate their look. For a chart, start from the code in `examples/charts.py`. The scene draws only the body: `draw()` draws the title, the subtitle and the signature, and writes the PNG that the user gets. Place every element inside `body(subtitle, signature, size)`, called with the same values that go to `draw()`. When the content does not fit in the body, remove text or split the image, and tell the user; a larger `size` is the user's choice. Do not pass an empty string to `text` or `ellipse`: the empty text has no position and `draw()` reports it as outside the canvas. When the kit has no shape for the idea, compose it with `path`, `circle` and `text`, inside the rules of `DESIGN.md`. Recipes for forms that the kit does not cover (Venn and overlap areas, text inside a circle) for a light-background version, and for a signature on finished images (without drawing them again) are in `references/composition-recipes.md`.
5. **Render.** `draw()` writes the PNG at double size: it is the image the user gets, to put in articles and sites. It also writes an SVG of what was rendered, only as an editable file. The SVG imports the Geist fonts of `DESIGN.md`, so it opens with Geist in a browser with network; Slides and Figma can ignore the import and use another font. To use the image, use the PNG. `draw()` prints the path of the PNG, the font in use and the path of the SVG. It stops with an error when a text leaves the canvas or does not fit in its shape, an element touches the title, subtitle or signature, or a chart is not drawn. It checks only texts placed with `fit` (as in `box`). It does not check free text inside a circle or an overlap area: calculate the free width at each baseline before you place the text (`references/composition-recipes.md`).
6. **Look at each PNG**, the image the user gets, and check it against the section "Checklist" of `DESIGN.md`. `draw()` does not see two shapes of the scene that touch: look at arrow ends, at notes near boxes, and at the start of a curve near the head of the axis. Fix it and render again until every item passes. For a batch, put the PNGs in one HTML page, two per row and up to eight per page, and take a screenshot with Chrome: one look covers the whole set and shows differences between the images. Open an image alone when a detail is not clear in the sheet.
7. **Show each PNG** to the user and give its path, before you put it in a document or replace a file. The PNG is the result; name the SVG only as the editable file, with its path. Say which path drew each image: Plot, or by hand with the kit (a diagram such as a Venn is always by hand). Say when an image uses Helvetica or a chart drawn by hand, and name any text in it that did not come from the user's material, the title and the subtitle included. Say that the images have no signature, unless the user asked for one.

## Scene

```python
import sys
sys.path.insert(0, "<path-to-this-skill>/scripts")
from image_kit import *

b = body()                                   # free area: b.top, b.bottom, b.cx, b.cy...
y = b.cy - 45
s = box(50, y, 370, 90, "A decision waits") + arrow(432, y + 45, 528, y + 45)
s += box(540, y, 370, 90, "The work stops", stroke=ACCENT)
s += note(b.bottom - 20, "The cost starts with the wait")
draw("<output-folder>/delay", s, "How a delay grows")
```

`draw(out, scene, title, subtitle=None, size=None, signature=None)`:

- `title` is required. `subtitle` is one mono line under it.
- `size=(width, height)` changes the canvas. The default comes from `DESIGN.md` (`canvas-width` × `canvas-height`). With another size, use `body(..., size=size)` and `note(..., x=b.cx)`.
- `signature="text"` puts the text in the bottom right corner, always in the same place and style. Pass it only when the user asks for a signature. With a signature, the body ends higher: pass the same text to `body()`.

## Charts

A chart (line, bars, points on two axes) is drawn by [Observable Plot](https://observablehq.com/plot/) inside the same scene. The data can come in any form (CSV, spreadsheet, numbers in the text): put it in the scene as a list of dicts.

```python
week = [{"label": "Meetings", "hours": 16}, {"label": "Reviews", "hours": 5}]
sub = "hours per week, fictional data"
b = body(sub)
s = plot(50, b.top, 860, 140, """{
  marginLeft: 180, marginRight: 60,
  x: {axis: null}, y: {domain: data.map(d => d.label), axis: null, padding: 0.4},
  marks: [Plot.barX(data, {x: "hours", y: "label", rx: T.radius, fill: T.ink}),
          Plot.text(data, {...T.text, x: 0, y: "label", text: "label", dx: -24, textAnchor: "end"}),
          Plot.text(data, {...T.label, x: "hours", y: "label", text: "hours", dx: 16, textAnchor: "start"})]}""",
          week)
draw("<output-folder>/week", s, "Where the week goes", sub)
```

- `plot(x, y, w, h, options, data)` puts the chart in that region of the canvas. Keep the region inside `body()`: axis labels go to its edges.
- `options` is a JavaScript object for `Plot.plot()`. In it, `data` is the data, and `T` is `plot_theme()`: the one theme of every chart, from the tokens of `DESIGN.md`. Do not set colours, fonts or line widths by hand: spread `T.dataLine` into data lines, `T.text` into texts, `T.label` and `T.accentLabel` into direct labels, `T.arrow` into arrows, and use `T.ink`, `T.accent` and `T.scale` as colours.
- No legend, title or caption from Plot: put labels next to the data, and the title, the unit and the source in the `title` and `subtitle` of `draw()`.

**When the chart libraries do not load** (no network, CDN down), `draw()` stops with "chart not drawn: d3 or Plot did not load from the CDN". Then draw the chart by hand with the kit (`bar`, `curve`, `dot`, `arrow`, `text`), with the same rules, and tell the user that the chart was drawn by hand because Plot did not load.

## Base values

The type, spacing, radius and accent tokens in `DESIGN.md` follow eis-ds v0.8.0. The colour tokens are the dark theme of this skill; the light values are in `references/composition-recipes.md`. `DESIGN.md` is the only source of values for this skill: nothing reads eis-ds when it runs. When eis-ds changes, update `DESIGN.md` by hand from its [token file](https://diegoeis.github.io/eis-ds/src/shared/css/tokens.css) and check it with `npx @google/design.md lint DESIGN.md`. The examples in `examples/` keep fixed values: when `DESIGN.md` changes, make them again. For the charts, run `python3 examples/charts.py examples/`. For the other four SVGs, replace the old values in the file with the new ones, or draw the scene again in a temporary scene that writes over the file. When `DESIGN.md` does not answer a visual question, the [eis-ds visual guidance](https://github.com/diegoeis/eis-ds/blob/main/docs/visual-guidance/visual-guidance.md) does.
