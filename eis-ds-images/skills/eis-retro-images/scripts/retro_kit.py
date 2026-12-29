"""retro_kit - helpers for flat geometric retrofuturist posters, drawn in code.

Needs numpy and Pillow. A scene is a float RGB array (H, W, 3) in 0..1:

    from retro_kit import *
    rng = np.random.default_rng(1)
    img = bg((58, 100, 165))                                   # solid colour, soft vertical fade
    img = over(img, hfade(layer(lambda d: floor(d, 560)), 560) * 0.7, (230, 225, 215))
    img = glow(img, 800, 575, 220, 30, (250, 170, 110), 0.6)  # flat glow under the object
    img = ball(img, 800, 400, 130, (245, 125, 60))             # the one solid, shaded object
    img = over(img, layer(lambda d: figure(d, 1100, 700, 60)), (22, 28, 52))
    save(grain(img, rng), "cover.png")

Line work is drawn with Pillow on a supersampled mask (`layer`) and composited
with `over`. Masks and colours never touch the RGB array directly, so every
element can take its own opacity. The canvas is 1600 x 900 (16:9) by default.
`W`, `H` and the pixel grids `xx`, `yy` (for masks of your own) are exported;
for another size, set it before the star import so they come with it:

    import retro_kit; retro_kit.size(1200, 1200)
    from retro_kit import *
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

S = 2                      # supersampling of line masks
W = H = 0
yy = xx = None


def size(w=1600, h=900):
    """Set the canvas size. Every helper reads it at call time."""
    global W, H, yy, xx
    W, H = w, h
    yy, xx = np.mgrid[0:H, 0:W].astype(float)


size()


# ---------- compositing ----------

def layer(fn):
    """Mask (H, W, 1) in 0..1 from a drawing function fn(ImageDraw), drawn at S x and downsampled.
    Draw in white (fill=255) and multiply coordinates and widths by S."""
    L = Image.new("L", (W * S, H * S), 0)
    fn(ImageDraw.Draw(L))
    return np.asarray(L.resize((W, H), Image.LANCZOS), float)[..., None] / 255


def over(img, a, c):
    """Paint colour c (RGB 0..255) over img through mask a (opacity included)."""
    return img * (1 - a) + np.array(c, float)[None, None] / 255 * a


# ---------- background and floor ----------

def bg(c, fade=0.18):
    """Solid colour that darkens by `fade` from top to bottom."""
    return np.ones((H, W, 3)) * np.array(c) / 255 * (1 - fade * yy / H)[..., None]


def floor(d, horizon, step=95, rows=11, w=2, vx=None):
    """Perspective grid floor: rays to a vanishing point on the horizon, rows that widen toward the viewer."""
    vx = W / 2 if vx is None else vx
    for x in range(-3000, W + 3000, step):
        d.line([(vx * S, horizon * S), (x * S, H * S)], fill=255, width=w * S)
    for k in range(1, rows):
        y = horizon + (H - horizon) * (k / rows) ** 2.2
        d.line([(0, y * S), (W * S, y * S)], fill=255, width=w * S)


def hfade(a, horizon, span=340):
    """Fade a mask in from the horizon down, so the floor dissolves into the distance."""
    return a * np.clip((yy - horizon) / span, 0, 1)[..., None] ** 0.8


# ---------- solid objects and light ----------

def disc(cx, cy, r):
    """Anti-aliased disc mask."""
    return np.clip(r - np.hypot(xx - cx, yy - cy) + 0.5, 0, 1)[..., None]


def shaded(cx, cy, r, c, lx=-0.35, ly=-0.45):
    """Flat shading of a sphere of colour c lit from (lx, ly), in units of r from its centre."""
    d = ((xx - cx - lx * r) ** 2 + (yy - cy - ly * r) ** 2) / r ** 2
    return np.array(c, float)[None, None] / 255 * np.clip(1.1 - 0.45 * d, 0.45, 1.1)[..., None]


def ball(img, cx, cy, r, c, lx=-0.35, ly=-0.45):
    """Solid shaded sphere. Point (lx, ly) at the light source: (0, 0) makes it glow evenly."""
    m = disc(cx, cy, r)
    return img * (1 - m) + shaded(cx, cy, r, c, lx, ly) * m


def glow(img, cx, cy, rx, ry, c, k):
    """Soft elliptical glow of colour c and strength k (a flat pool of light under an object)."""
    return over(img, np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))[..., None] * k, c)


# ---------- people ----------

def figure(d, x, y, h):
    """Small standing silhouette with its feet at (x, y) and height h. Draw it in a layer."""
    x, y, h = x * S, y * S, h * S
    r = h * .085
    d.ellipse([x - r, y - h, x + r, y - h + 2 * r], fill=255)
    d.polygon([(x - h * .11, y - h + 2.3 * r), (x + h * .11, y - h + 2.3 * r), (x + h * .08, y - h * .45),
               (x + h * .06, y), (x + h * .015, y), (x, y - h * .38), (x - h * .015, y), (x - h * .06, y),
               (x - h * .08, y - h * .45)], fill=255)


# ---------- finish ----------

def grain(img, rng, amt=0.03):
    """Light grain: luminance and colour noise (sigma amt) plus a soft paper mottling (0.975 + 0.05)."""
    img = img + rng.normal(0, amt, (H, W, 1)) + rng.normal(0, amt / 3, (H, W, 3))
    m = Image.fromarray((rng.random((H // 8, W // 8)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    return img * (0.975 + 0.05 * np.asarray(m, float) / 255)[..., None]


def save(img, out, width=None):
    """Write img as PNG (or JPEG when `out` ends in .jpg). `width` scales it down, keeping the ratio."""
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    if width and width < im.width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    im.save(out, **({"quality": 88} if str(out).lower().endswith((".jpg", ".jpeg")) else {}))
    print(out)


def contact_sheet(paths, out, width=800, gap=16):
    """Stack PNGs, scaled to `width`, into one image to check a set with a single look."""
    ims = [Image.open(p).convert("RGB") for p in paths]
    ims = [i.resize((width, round(i.height * width / i.width)), Image.LANCZOS) for i in ims]
    sheet = Image.new("RGB", (width, sum(i.height for i in ims) + gap * (len(ims) - 1)), (255, 255, 255))
    y = 0
    for i in ims:
        sheet.paste(i, (0, y))
        y += i.height + gap
    sheet.save(out)
    print(out)


__all__ = ["np", "Image", "ImageDraw", "S", "W", "H", "xx", "yy", "size", "layer", "over", "bg", "floor", "hfade",
           "disc", "shaded", "ball", "glow", "figure", "grain", "save", "contact_sheet"]
