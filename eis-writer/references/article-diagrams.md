# Diagrams for a piece

For an image that explains a structure from the text (a hierarchy, a before/after, two team topologies).

## Which parts deserve an image

When the author asks "which parts could have images", answer with a table: where in the text, what to show, why. One row per candidate, each tied to a count, a comparison, a sequence or a set of numbers already in the text. Then say which you would make and which to skip. Build nothing until the author picks.

## What to draw

- Draw only what the author stated. A comparison is two panels side by side with the same total (the same 10 people as 2 teams of 5 and as 4 teams of 2 to 3), so the reader sees what changes and what does not.
- Each panel: a title, a one-line subtitle with the numbers, the boxes, and a dashed callout naming the cost of that side in the author's words. One footer line states the conclusion.
- Generic labels only (Team A, coordination 1). No company, squad or person names.

## How to build it (Excalidraw)

1. Generate the scene in code: a list of Excalidraw elements written as JSON `{type: "excalidraw", version: 2, source, elements, appState, files}` to a `<slug>.excalidraw` file next to the piece.
2. Every element needs the full field set or the file fails to open: `id`, `type`, `x`, `y`, `width`, `height`, `angle`, `strokeColor`, `backgroundColor`, `fillStyle`, `strokeWidth`, `strokeStyle`, `roughness`, `opacity`, `groupIds`, `frameId`, `roundness`, `seed`, `version`, `versionNonce`, `isDeleted`, `boundElements`, `updated`, `link`, `locked`. Text adds `text`, `originalText`, `fontSize`, `fontFamily`, `textAlign`, `verticalAlign`, `containerId`, `lineHeight`, `baseline`; estimate its width as `chars * fontSize * 0.55`. Arrows add `points`, `lastCommittedPoint`, `startBinding`, `endBinding`, `startArrowhead`, `endArrowhead`.
3. Use small helper functions (rect, circle, text, arrow) that append the Excalidraw element and the matching SVG node, so one geometry feeds both files.
4. Preview: render the SVG to a PNG with whatever the host offers, give the preview a canvas with some padding (some thumbnailers crop to a square), look at the image and fix overlaps before delivering.
5. Deliver the `.excalidraw` file and the preview PNG.

## What to say

The preview is your own render of the same geometry, not Excalidraw's: say so, and say whether the `.excalidraw` file was opened in Excalidraw or not. Putting the image into the piece is a separate request.

## Putting it in the piece

- Crop the preview back to the drawing and embed it in the draft with a one-line caption after the paragraph it explains. When the author changes the numbers in the image, the same numbers change in the text in that round.
- The destination may not accept a local file (a site that only takes hosted images). Say so, keep the embed in the draft, and leave the upload to the publishing step.
