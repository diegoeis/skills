# Visual guide

## The style in one sentence

An equipment manual that someone made too beautiful: thin black line on light grey, a lot of empty space, clear type and one orange mark.

The direction is minimalist retrofuturism. It takes the precision of technical drawings, lab instruments and electronics from the 60s to the 90s, and draws them with today's restraint. The image feels calm, exact and flat.

## Principles

1. **One idea per image.** The reader gets it in a few seconds, without the text around it.
2. **Meaning before form.** Every shape, line and position says something. If you remove an element and nothing is lost, remove it.
3. **Relations are explicit.** The reader sees what leads to what, what belongs together and what is compared. Arrows, alignment, proximity and labels do this work.
4. **Line before fill.** Structure comes from thin lines and space. Fill is rare and has a reason.
5. **Empty space is material.** An image with few elements and a lot of space is right. A full one is wrong: split it in two.
6. **One accent.** Orange shows where to look. Everything else is neutral.

## Colour

| Role | Value | Use |
|---|---|---|
| Canvas | `#f7f7f7` | Background of every image |
| White | `#ffffff` | Inside of shapes that hold content |
| Ink | `#111111` | Main text, outlines, arrows, data |
| Muted | `#6d6d6d` | Secondary text, dashed outlines |
| Line | `#cfcfcf` | Dividers, guides, ticks |
| Greys | `#dddddd` `#a3a3a3` `#6d6d6d` `#111111` | Steps of a scale, from low to high |
| Accent | `#f35919` | The one point that matters |
| Accent text | `#b5400c` | Orange text on a light background |

- The accent covers about 5% of the image or less. It marks one role: the result, the exception, the turning point or the chosen option. The same role can have two marks (two results of one cause).
- Text on an accent fill is ink, never white.
- When nothing stands out from the rest, the image has no accent.

## Type

| Role | Font | Size | Colour |
|---|---|---|---|
| Title | Geist Light (300) | 44 | Ink |
| Heading of a part | Geist Regular | 24 | Ink |
| Text in a shape | Geist Regular | 18 to 22 | Ink |
| Note | Geist Regular | 18 to 20 | Muted |
| Label, axis, unit, technical detail | Geist Mono Regular | 14 to 15 | Muted |
| Protagonist number | Geist Mono Light (300) | 72 or more | Ink |

- Two voices: Geist speaks the text, Geist Mono speaks the instrument (labels, numbers, axes).
- Hierarchy comes from size and space. Weight stays between 300 and 500.
- Sentence case. Short phrases, up to three lines in one shape.
- The language is the language of the text the image is for.
- Without Geist, use Helvetica for both voices. Sizes and colours stay the same.

## Line and shape

- Outline of a shape: 1.5 px, ink. Divider or guide: 1 px, line grey. Data line: 3 px.
- Rectangles have a radius of 10. Circles and ellipses are perfect. Curves are smooth and have a purpose.
- A dashed outline means something not certain, not reached yet, or a remark outside the main flow.
- Arrows are thin, with an open head, and stop 12 px before the shape.
- Everything is flat and drawn with exact geometry.

## Composition

- Canvas 1000 px wide, exported at 2000 px. The height follows the content.
- Margin of 50 px on the left and right, about 40 px below the last element.
- Title at the top left. The drawing below it, on an implicit grid: equal shapes have equal sizes, gaps repeat, edges align.
- Reading goes from left to right, then from top to bottom.
- Space separates groups. When space is not enough, use one thin divider.
- A closing note, when there is one, says the conclusion in one line.
- In a narrow column or on a phone the image gets smaller. Keep text at 18 or more, and only labels at 14 or 15.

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

## Do and do not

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

## Checklist

- [ ] A person who did not read the text can say what the image means.
- [ ] Every element has a function, and every relation is visible.
- [ ] The form fits the idea and the type of data.
- [ ] Only the point that matters is orange.
- [ ] Texts are short, correct, readable and inside their shapes.
- [ ] Margins and gaps are even. Nothing touches, overlaps or is cut.
- [ ] There is empty space around the drawing.
- [ ] It looks like the same family as the images of `scripts/examples.py`.
