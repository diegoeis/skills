# Images in the style of a design system

For article images that follow a design system the author names, when no installed skill draws images in that style. When one does, use that skill and stop here. `article-diagrams.md` (plugin references) still decides what to draw and what to say in it. This file replaces its Excalidraw build steps.

## Order

1. Find the design system's repository on this machine. Read its agent rules, visual guidance and token usage manual. Read the decision log by search, not whole.
2. When the article already has a figure, its structure is the spec: keep its boxes, arrows, order and texts, and change only the look. A new composition or a visual metaphor loses the relations that the arrows state.
3. Make **one** sample image first, in the scratch folder, from a figure the article already has. Show it and wait: the draft, its embeds and the article's image folder stay untouched until the author approves the style.
4. After approval, make the other images in the same style. Replacing the embeds in the draft is part of that request only when the author says so.

## Build

- Take the visual language of the system (colours, type, line, space), not its interface components: panels, tables and chips make the image look like a screenshot of an app. Draw it as SVG with the token values.
- Put the SVG in one HTML page that loads the system's fonts. Set the page to about the width the article column shows and raise the device scale factor. A wide page scaled down makes small labels unreadable in the article.
- Follow the system's accent budget: use the accent on the one point the image exists to show, and neutral tones for the rest.
- Draw a change over time as a line on two axes.
- A chart with no real data shows a shape only: label the axis "tempo", with no month numbers or values, because invented ticks read as measured data. Say in the reply that the shape is illustrative.
- Render with headless Chrome: `--headless=new --hide-scrollbars --force-device-scale-factor=2 --window-size=<w>,<h> --virtual-time-budget=8000 --screenshot=<png> file://<page>`. The time budget lets web fonts load.
- Look at the PNG after every render. Check the bottom margin (the window height crops with no warning), labels over chart marks, and the font.

## Reply

Show the image, then in a few lines: which rules of the system it follows, what the system does not define and you chose, and that the article was not changed.
