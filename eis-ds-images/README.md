# eis-ds-images

Two skills that make images for articles, posts, documents and slides. Each skill has its own style and its own kit, and works alone; pick the skill by the look you want.

| Skill | Typical use | Look | Output | Needs |
| --- | --- | --- | --- | --- |
| [`eis-ds-images`](skills/eis-ds-images/) | diagrams, flows, comparisons, charts, concept drawings, covers | the visual language of [eis-ds](https://diegoeis.github.io/eis-ds/): dark background, one accent, Geist type, thin lines | PNG at double size + editable SVG (960 × 540 by default) | Python 3.9+ (standard library), Chrome or Chromium; network for fonts and chart libraries |
| [`eis-retro-images`](skills/eis-retro-images/) | abstract covers, posters, illustrations | flat geometric retrofuturist poster: solid colour, white line work, one shaded object, a tiny human silhouette, light grain; no text | PNG (1600 × 900 by default) | Python 3.9+ with numpy and Pillow |

## Install

Copy the folder of the skill you want from `skills/` into your agent's skills folder; the two are independent. With an agent that loads plugins (Agent Plugins v1), point it at this folder:

```
claude --plugin-dir /path/to/eis-ds-images
```

## Layout

```
plugin.json
skills/eis-ds-images/     SKILL.md, DESIGN.md (style + tokens), scripts/image_kit.py, examples/, references/
skills/eis-retro-images/  SKILL.md, scripts/retro_kit.py, examples/ (scenes.py + previews)
```
