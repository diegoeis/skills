---
name: eis-ds-images
description: Create images for articles, posts, documents and slides in the visual style of eis-ds - diagrams, flows, comparisons, charts, concept drawings and covers. Use when the user asks for an image, diagram, chart or illustration ("faz uma imagem para esse texto", "cria um diagrama", "ilustra essa ideia", "make a diagram of"), or asks to redo an existing image in this style. Not for interfaces or web pages (use eis-ds itself), photos or screenshots.
author: Diego Eis
---

# eis-ds-images

Makes images that look like one family. The base is [eis-ds](https://diegoeis.github.io/eis-ds/), a minimal retrofuturist design system. The images take its visual language (colour, type, line, space) and not its interface components.

`references/visual-guide.md` defines the style: what it is, what to do and what not to do. Read it in full before you draw.

## Needs

- Python 3.9 or later, standard library only.
- Chrome or Chromium, to turn the drawing into a PNG. Set `CHROME` to its path when it is not in a usual place.
- Network, for the Geist fonts. With no network the images use Helvetica.

## Steps

1. **Find the idea.** Read the text the image is for. Write in one sentence what the reader must understand from the image. When the user did not say which images to make, list the candidates (where, what it shows, why) and let the user choose.
2. **Choose the form** from the idea, with the table "Form follows the idea" of the guide. When the user gives an existing image, its content is the spec: keep its elements, connections, order and texts, and change only the look.
3. **Draw it.** Write a Python scene in a temporary folder with `scripts/image_kit.py`, which holds the tokens and the basic shapes. `scripts/examples.py` has complete scenes to start from. When the kit has no shape for the idea, compose it with `path`, `circle` and `text`, inside the rules of the guide.
4. **Render.** `draw()` writes a PNG at double size and an editable SVG. It prints the font in use. It stops with an error when a text leaves the canvas or does not fit in its shape.
5. **Look at each PNG** and check it against the checklist at the end of the guide. Fix it and render again until every item passes.
6. **Show the images** to the user before you put them in a document or replace a file. Say when an image uses Helvetica, and name any text in it that did not come from the user's material.

## Scene

```python
import sys
sys.path.insert(0, "<path-to-this-skill>/scripts")
from image_kit import *

s = title("How a delay grows")
s += box(50, 140, 380, 90, "A decision waits") + arrow(442, 185, 558, 185)
s += box(570, 140, 380, 90, "The work stops", stroke=ACCENT)
s += note(290, "The cost starts with the wait")
draw("<output-folder>/delay", 330, s)
```

## Base values

The colours and fonts in `image_kit.py` are the eis-ds v0.8.0 tokens. When eis-ds changes, update them from its [token file](https://diegoeis.github.io/eis-ds/src/shared/css/tokens.css). When the guide does not answer a visual question, the [eis-ds visual guidance](https://github.com/diegoeis/eis-ds/blob/main/docs/visual-guidance/visual-guidance.md) does.
