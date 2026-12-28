---
version: alpha
name: eis-ds images
description: Visual language of eis-ds applied to images for articles, posts, documents and slides.
colors:
  primary: "{colors.ink}"
  canvas: "#111111"
  surface: "#1c1c1c"
  ink: "#f7f7f7"
  muted: "#a3a3a3"
  line: "#3d3d3d"
  accent: "#f35919"
  accent-text: "#f35919"
  on-accent: "#111111"
  scale:
    step-1: "#3d3d3d"
    step-2: "#6d6d6d"
    step-3: "{colors.muted}"
    step-4: "{colors.ink}"
typography:
  headline-display:
    fontFamily: Geist
    fontSize: 44px
    fontWeight: 300
  headline-md:
    fontFamily: Geist
    fontSize: 24px
    fontWeight: 400
  body-lg:
    fontFamily: Geist
    fontSize: 20px
    fontWeight: 400
  body-md:
    fontFamily: Geist
    fontSize: 18px
    fontWeight: 400
  state-label:
    fontFamily: Geist
    fontSize: 24px
    fontWeight: 500
  label-md:
    fontFamily: Geist Mono
    fontSize: 15px
    fontWeight: 400
  label-sm:
    fontFamily: Geist Mono
    fontSize: 14px
    fontWeight: 400
  number-display:
    fontFamily: Geist Mono
    fontSize: 72px
    fontWeight: 300
rounded:
  sm: 2px
  md: 10px
spacing:
  canvas-width: 960px
  canvas-height: 540px
  margin: 50px
  margin-bottom: 40px
  arrow-gap: 12px
  stroke:
    outline: 1.5px
    divider: 1px
    data: 3px
---

# eis-ds images

## Overview

An equipment manual that someone made too beautiful: thin light line on near-black, a lot of empty space, clear type and one orange mark.

The direction is minimalist retrofuturism. It takes the precision of technical drawings, lab instruments and electronics from the 60s to the 90s, and draws them with today's restraint. The image feels calm, exact and flat.

1. **One idea per image.** The reader gets it in a few seconds, without the text around it.
2. **Meaning before form.** Every shape, line and position says something. If you remove an element and nothing is lost, remove it.
3. **Relations are explicit.** The reader sees what leads to what, what belongs together and what is compared. Arrows, alignment, proximity and labels do this work.
4. **Line before fill.** Structure comes from thin lines and space. Fill is rare and has a reason.
5. **Empty space is material.** An image with few elements and a lot of space is right. A full one is wrong: split it in two.
6. **One accent.** Orange shows where to look. Everything else is neutral.

## Colors

| Role | Token | Use |
|---|---|---|
| Canvas | `canvas` | Background of every image |
| Surface | `surface` | Inside of shapes that hold content, one step lighter than the canvas |
| Ink | `ink` (also `primary`) | Main text, outlines, arrows, data |
| Muted | `muted` | Secondary text, dashed outlines |
| Line | `line` | Dividers, guides, ticks |
| Greys | `scale.step-1` to `scale.step-4` | Steps of a scale, from low to high |
| Accent | `accent` | The one point that matters |
| Accent text | `accent-text` | Orange text on the canvas or on a surface |
| On accent | `on-accent` | Text on an accent fill |

- The accent covers about 5% of the image or less. It marks one role: the result, the exception, the turning point or the chosen option. The same role can have two marks (two results of one cause).
- Text on an accent fill is `on-accent` (dark), never ink.
- The dark theme is the default. A light version is an alternative, in `references/composition-recipes.md`.
- When nothing stands out from the rest, the image has no accent.

## Typography

| Role | Token | Colour |
|---|---|---|
| Title | `headline-display` | Ink |
| Subtitle | `label-md` | Muted |
| Signature | `label-sm` | Muted |
| Heading of a part | `headline-md` | Ink |
| Text in a shape | `body-lg`, from 18 to 22 | Ink |
| Note | `body-md`, from 18 to 20 | Muted |
| Text in an accent state | `state-label` | On accent |
| Label, axis, unit, technical detail | `label-md` or `label-sm` | Muted |
| Protagonist number | `number-display` or larger | Ink |

- Two voices: Geist speaks the text, Geist Mono speaks the instrument (labels, numbers, axes).
- Hierarchy comes from size and space. Weight stays between 300 and 500.
- Without Geist, use Helvetica for both voices. Sizes and colours stay the same.

## Layout

- The canvas is 16:9 by default: `canvas-width` × `canvas-height` (960 × 540, the size of a slide). It is exported at double size. Use another size only when the user asks for one; the content adapts to the canvas, not the canvas to the content.
- Every image has the same frame:
  - **Title**, required, at the top left, on the `margin`. It says the idea of the image.
  - **Subtitle**, optional, under the title. It says what the image shows, the unit and the source when there is data.
  - **Signature**, optional, only when the user asks for one (a site, a name, a handle). It has a fixed place: the bottom right corner, its end on the right `margin` and its baseline `margin-bottom` above the bottom edge.
- The drawing goes in the body: `margin` below the last line of the frame, `margin` on the left and right, and `margin-bottom` above the bottom edge (twice that with a signature). The drawing sits on an implicit grid: equal shapes have equal sizes, gaps repeat, edges align.
- When the content does not fit in the body, remove text or split the image in two. A larger canvas is the user's choice.
- Reading goes from left to right, then from top to bottom.
- Space separates groups. When space is not enough, use one thin divider.
- A closing note, when there is one, says the conclusion in one line.
- In a narrow column or on a phone the image gets smaller. Keep text at 18 or more, and only labels at 14 or 15.

## Elevation & Depth

Everything is flat and drawn with exact geometry. There is no elevation: hierarchy comes from size, space, line weight and the one accent.

## Shapes

- Outline of a shape: `stroke.outline`, ink. Divider or guide: `stroke.divider`, line grey. Data line: `stroke.data`.
- Rectangles have the radius `rounded.md`. Bars of a chart have `rounded.sm`. Circles and ellipses are perfect. Curves are smooth and have a purpose.
- A dashed outline means something not certain, not reached yet, or a remark outside the main flow.
- Arrows are thin, with an open head, and stop `arrow-gap` before the shape.

## Voice & Content Strategy

- Sentence case. Short phrases, up to three lines in one shape.
- The language is the language of the text the image is for.

## Do's and Don'ts

| Do | Do not |
|---|---|
| Use flat colour and thin line | Use shadow, gradient, glow, texture, 3D effect or blur |
| Use neutrals and one orange | Add a second accent, or orange as decoration |
| Take the visual language of eis-ds | Copy interface components: cards with a header bar, buttons, chips, tables, windows |
| Use exact geometry | Use hand-drawn, sketch or cartoon strokes |
| Write short labels in the drawing | Put paragraphs in the image, or repeat the article |
| Use shapes that carry meaning | Add icons, emojis, background grids or ornaments to fill space |
| Keep retro in the discipline and the precision | Use neon, synthwave, glitch, chrome or cyberpunk looks |
| Give equal things equal size and style | Change size or style without a change in meaning |
| Show only what the source material says | Invent data, steps, names or conclusions |

## Form follows the idea

| The idea is | Form |
|---|---|
| A sequence, cause and effect | Flow: shapes joined by arrows |
| A choice or a split | Flow that divides |
| Two or more states or options | Equal blocks side by side, with the same structure inside |
| Pairs (question and answer, problem and solution) | Aligned rows |
| A repeated process | Cycle with a clear direction |
| Parts of a whole, levels | Nested or stacked shapes |
| Change over time | Line chart |
| Quantities to compare | Bars from a common zero |
| A position between two criteria | Two crossed axes with points |
| One number | The number, very large, with its meaning below |
| An object or a concept | Technical line drawing: section, front view or isometric, with labels |
| A cover | One drawing, a short title and a lot of space |

The table is a start, not a limit. A new form is right when it follows the principles above.

### Data

- Real data keeps its proportions, unit and source. When a chart shows only a behaviour, it has no numbers on the axes.
- Data is ink and grey. The accent marks the stretch, the bar or the point the text talks about.
- Put labels next to the data, in place of a legend. Show only the axes and ticks the reader needs.

### Technical drawings and metaphors

- Draw objects with thin line and no fill, like a manual. Label the parts that matter.
- Use a metaphor only when the reader understands it without an explanation. If it needs one, use a diagram.

## Checklist

- [ ] A person who did not read the text can say what the image means.
- [ ] Every element has a function, and every relation is visible.
- [ ] The form fits the idea and the type of data.
- [ ] Only the point that matters is orange.
- [ ] Texts are short, correct, readable and inside their shapes.
- [ ] Margins and gaps are even. Nothing touches, overlaps or is cut.
- [ ] There is empty space around the drawing.
- [ ] It looks like the same family as the images of `examples/`.
