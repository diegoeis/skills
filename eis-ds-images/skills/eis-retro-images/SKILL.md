---
name: eis-retro-images
description: Create abstract retrofuturist, dreamlike illustrations drawn in code - article covers, posters and images that evoke a theme instead of explaining it. Flat geometric poster style - a solid colour background, white line work (perspective grid floor, wire-mesh sphere, wireframe funnel, orbits), one solid shaded central object with a soft glow, one small human silhouette for scale, light grain. Use when the user asks for a cover, poster or abstract illustration ("faz uma capa para esse artigo", "uma ilustração abstrata sobre X", "make a retro poster about"), often with reference images. The user gets a PNG (1600 x 900 by default). Not for photos, photographic realism, interfaces or text-heavy images.
author: Diego Eis
---

# eis-retro-images

Makes abstract illustrations that look like one family: flat geometric posters with a retrofuturist, dreamlike mood, in the line of Swiss and retro science-diagram posters. An image here usually evokes the theme of a text rather than explaining it.

## Needs

- Python 3.9 or later with numpy and Pillow. When the system Python has no numpy, make a virtual environment in a temporary folder: `python3 -m venv .venv && .venv/bin/pip install numpy pillow`.
- No network, no fonts, no browser.

## The style

This is the default for every image of the skill:

- **Background:** one solid colour with a soft vertical fade (`bg`). Some scenes split it at the horizon into two colours.
- **Line work:** white or off-white lines at partial opacity: a perspective grid floor that fades toward the horizon (`floor` + `hfade`), wire-mesh spheres, wireframe funnels, orbits, measurement marks, beams.
- **One central object:** solid and shaded (`ball`, or a block such as a monolith). Other objects are outlines, faded copies or small orbs, so the central one stays the focus.
- **Light:** a flat soft glow under or around the central object (`glow`). No hard shadows, no lens effects.
- **Scale:** one small human silhouette (`figure`), dark on light backgrounds and light on dark ones. It is present but never the focus, and it never overlaps a form.
- **Texture:** light grain (`grain`: noise sigma 0.03, paper mottling 0.975 + 0.05). Neither clean nor heavy.
- **Colour:** a limited palette, two or three hues plus the line colour. The central object takes the strongest hue.
- **Text:** none, unless the user gives the text. Never invent captions, and never copy brand text from a reference image.
- **Size:** 1600 × 900 (16:9) by default for covers. Tell the user that it is a default and ask for the crop of the target site when it is unknown.

**Limits of drawing in code.** Geometry, gradients, glow and grids come out well. A photographic look (volumetric clouds, reflections on water, lens blur, realistic architecture, detailed bodies) does not: tell the user that it needs an image-generation model, and offer a geometric version of the same idea instead.

## Steps

1. **Read the references.** When the user gives reference images, look at them and describe each in a few traits: palette, light, central object, scale, texture. For each one, say how well it can be done in code, with your confidence: geometry, gradients and glow are high; organic volume (clouds, smoke, ink, bodies) is medium or low.
2. **One metaphor per theme.** Read the text the image is for and write its metaphor in one line before you draw ("a lead sphere runs ahead of faded, measured copies of itself"). Start from the vocabulary below; a new metaphor must still be one central object and a few lines.
3. **Draw.** Write a Python scene in a temporary folder that imports `scripts/retro_kit.py` from this skill's folder (add the folder to `sys.path`; do not copy the kit, so the image gets its current version). Start from the closest scene in `examples/scenes.py`. Build the image back to front: background, floor, line work, glow, the central object, the figure, then `grain` and `save`. Use one fixed random seed per image, so a re-render with a small change keeps the same grain.
4. **Check.** Put the images in one contact sheet (`contact_sheet` in the kit) and look at it. Fix and render again until each image passes:
   - the central object reads first, and it sits on its glow (it does not float off it);
   - the figure is small, clear and does not touch any form;
   - outlined copies stay apart and do not merge into one blob;
   - a light shaft reads as light, not as a hole in the background;
   - the floor fades before the horizon and no line ends abruptly in the middle of the image;
   - there is no text that the user did not give.
5. **Report.** Show each PNG and give its path. For each image give its metaphor in one line. Flag each metaphor you are not sure the reader gets, and the assumption it rests on. Name the weak points honestly. When the files are in a temporary folder, say so and offer to move them.

## Metaphor vocabulary

| Metaphor | Fits ideas like | Example |
| --- | --- | --- |
| A lead object ahead of faded, outlined copies with measurement marks | first vs after; intuition before validation | `1-intuition-ahead` |
| A trajectory curve running ahead of measured data points | direction before proof | `4-trajectory-ahead` |
| A monolith linked by beams to many coloured orbs | one source for many consumers | `2-one-source` |
| A central sun lighting every orbiting planet from its own side | one source, each consumer seen from its side | `5-one-light` |
| A wire-mesh funnel narrowing to a dark core | outcome over object; everything converges | `3-funnel-core` |
| Light through a small hole in a wall, onto the spot where the person stands | people want the result, not the tool (Levitt, 1960: the hole, not the drill) | `6-hole-not-drill` |

`examples/` holds small JPEG previews of the six. `python3 examples/scenes.py <folder>` draws them at full size (add `--width 800` for previews).

## Kit

`scripts/retro_kit.py` (numpy + Pillow). An image is a float RGB array in 0..1; line work is drawn with Pillow on a supersampled mask and painted with `over`, so each element takes its own opacity.

| Function | Does |
| --- | --- |
| `size(w, h)` | sets the canvas (default 1600 × 900); see the kit's docstring for the import order |
| `bg(c, fade)` | solid background with a vertical fade |
| `layer(fn)` | mask from a Pillow drawing function; draw in white and multiply coordinates and widths by `S` |
| `over(img, mask, c)` | paints colour `c` through a mask |
| `floor(d, horizon, step, rows)` / `hfade(mask, horizon, span)` | perspective grid floor / its fade toward the horizon |
| `disc`, `shaded`, `ball(img, cx, cy, r, c, lx, ly)` | disc mask, sphere shading, solid shaded sphere lit from `(lx, ly)` |
| `glow(img, cx, cy, rx, ry, c, k)` | soft elliptical glow |
| `figure(d, x, y, h)` | small standing silhouette with its feet at `(x, y)` |
| `grain(img, rng)` / `save(img, out, width)` | light grain / write PNG (or JPEG for `.jpg`), scaled down to `width` when given |
| `contact_sheet(paths, out)` | stacks images for the visual check |

## Pitfalls

- A 2-D mask multiplied onto an RGB array needs a third axis: `mask[..., None]`. The kit's masks already have it; masks you build from `xx`/`yy` need it.
- When numpy in the virtual environment fails to import (`numpy._core._multiarray_umath`), the host's `PYTHONPATH` leaks another Python's packages into it: run the scene with `env -u PYTHONPATH .venv/bin/python scene.py`.
- Grain makes PNGs heavy (about 3 MB at 1600 × 900). For previews or a size-limited upload, save a `.jpg` or pass `width`.
