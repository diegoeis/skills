"""Six example covers in the eis-retro-images style, drawn with retro_kit.

    python3 scenes.py OUT_DIR             # full size, 1600 x 900
    python3 scenes.py OUT_DIR --width 800 # light JPEG previews (the ones kept in this folder)

Each scene starts with its metaphor in one line, as the skill asks. The themes are
titles of public articles; read the code as a model for new scenes, not as a template.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from retro_kit import *  # noqa: E402,F403

args = sys.argv[1:]
if not args:
    sys.exit(__doc__)
OUT = Path(args[0])
WIDTH = int(args[args.index("--width") + 1]) if "--width" in args else None


def out(name, img, rng):
    save(grain(img, rng), OUT / (name.replace(".png", ".jpg") if WIDTH else name), WIDTH)


# 1. "Intuition first, validation later": a lead sphere runs ahead of faded, measured copies of itself.
rng = np.random.default_rng(11)
img = bg((58, 100, 165))
HZ = 560
img = over(img, hfade(layer(lambda d: floor(d, HZ)), HZ, 340) * 0.7, (230, 225, 215))
cy, R = 400, 120
xs = [330, 500, 670, 840, 1060]           # trail (validation) -> lead (intuition)
for i, cx in enumerate(xs[:-1]):           # ghosts: wire outlines with measurement marks
    ring = layer(lambda d, cx=cx: (d.ellipse([(cx - R) * S, (cy - R) * S, (cx + R) * S, (cy + R) * S], outline=255, width=2 * S),
                                   d.line([((cx - R - 14) * S, cy * S), ((cx + R + 14) * S, cy * S)], fill=255, width=S),
                                   d.line([(cx * S, (cy - R - 14) * S), (cx * S, (cy + R + 14) * S)], fill=255, width=S)))
    img = over(img, ring * (0.5 + i * 0.12), (235, 230, 220))
    img = over(img, disc(cx, cy, R) * (0.25 + i * 0.1) * 0.35, (240, 150, 90))
rule = layer(lambda d: ([d.line([(x * S, 560 * S), (x * S, (560 - (16 if (x - 330) % 85 == 0 else 8)) * S)], fill=255, width=2 * S)
                         for x in range(330, 841, 17)], d.line([(330 * S, 560 * S), (840 * S, 560 * S)], fill=255, width=2 * S)))
img = over(img, rule * 0.8, (235, 230, 220))
lx = xs[-1]
img = glow(img, lx, 575, 220, 30, (250, 170, 110), 0.6)
img = ball(img, lx, cy, R + 10, (245, 125, 60))
img = over(img, layer(lambda d: figure(d, 1290, 700, 64)), (22, 28, 52))
out("1-intuition-ahead.png", img, rng)

# 2. "One AGENTS.md, not one file per AI": one monolith feeds every coloured orb through a beam.
rng = np.random.default_rng(12)
img = bg((24, 26, 44), 0.1)
HZ = 600
img = over(img, hfade(layer(lambda d: floor(d, HZ, 70, 14)), HZ, 300) * 0.35, (200, 200, 220))
mx, mw, mtop, mbot = 800, 150, 210, 640
orbs = [(330, 260, 40, (235, 80, 140)), (420, 520, 30, (90, 200, 170)), (1210, 230, 46, (250, 170, 60)),
        (1300, 470, 32, (120, 150, 240)), (560, 140, 24, (200, 230, 110)), (1060, 110, 26, (240, 120, 90))]


def beams(d):
    for ox, oy, r, _ in orbs:
        sx = mx - mw / 2 if ox < mx else mx + mw / 2
        sy = np.clip(oy, mtop + 30, mbot - 60)
        d.line([(sx * S, sy * S), (ox * S, oy * S)], fill=255, width=2 * S)


img = over(img, layer(beams) * 0.55, (235, 228, 210))
img = glow(img, mx, mbot, 300, 34, (240, 215, 170), 0.55)
mono = ((abs(xx - mx) < mw / 2) & (yy > mtop) & (yy < mbot)).astype(float)[..., None]
shade = (0.78 + 0.22 * (1 - (yy - mtop) / (mbot - mtop)))[..., None]   # lighter at the top
img = img * (1 - mono) + np.array([238, 228, 205]) / 255 * shade * mono
lines = layer(lambda d: [d.line([((mx - 50) * S, y * S), ((mx + (50 if k % 3 else 15)) * S, y * S)], fill=255, width=3 * S)
                         for k, y in enumerate(range(270, 420, 22))])   # abstract "text" lines, no letters
img = over(img, lines * 0.55, (60, 60, 80))
for ox, oy, r, c in orbs:
    img = ball(img, ox, oy, r, c)
img = over(img, layer(lambda d: figure(d, 960, 700, 56)), (235, 228, 210))
out("2-one-source.png", img, rng)

# 3. "Everything is a service": a wire-mesh funnel narrows from the object to a dark core (the outcome).
rng = np.random.default_rng(13)
img = bg((195, 68, 48), 0.12)
cx, cy0, N = 800, 360, 13
rings = [(cx, cy0 + 300 * (1 - 1 / (1 + k * 0.35)), 700 / (1 + k * 0.55)) for k in range(N)]


def funnel(d):
    for x, y, r in rings:
        d.ellipse([(x - r) * S, (y - r * .26) * S, (x + r) * S, (y + r * .26) * S], outline=255, width=2 * S)
    for ang in np.linspace(0, 2 * np.pi, 33)[:-1]:
        d.line([((x + r * np.cos(ang)) * S, (y + r * .26 * np.sin(ang)) * S) for x, y, r in rings], fill=255, width=2 * S)


img = over(img, layer(funnel) * 0.85, (238, 226, 200))
hx, hy, hr = rings[-1]
hole = ((xx - hx) ** 2 / hr ** 2 + (yy - hy) ** 2 / (hr * .26) ** 2 < 1).astype(float)[..., None]
img = over(img, hole, (35, 18, 20))
img = glow(img, hx, hy - 40, 60, 90, (250, 235, 205), 0.35)
img = over(img, layer(lambda d: figure(d, 1458, 424, 58)), (38, 18, 18))
out("3-funnel-core.png", img, rng)

# 4. "Intuition first" (variation): the trajectory curve runs ahead of the measured data points.
rng = np.random.default_rng(21)
img = bg((234, 223, 200), 0.08)
HZ = 600
img = over(img, hfade(layer(lambda d: floor(d, HZ)), HZ) * 0.55, (40, 70, 78))
t = np.linspace(0, 1, 400)
px, py = 220 + 1020 * t, 700 - 470 * np.sin(t * np.pi * 0.5) ** 1.3
arc = layer(lambda d: d.line([(a * S, b * S) for a, b in zip(px, py)], fill=255, width=3 * S))
img = over(img, arc * 0.85, (40, 70, 78))
img = over(img, layer(lambda d: [d.ellipse([(px[i] - 7) * S, (py[i] - 7) * S, (px[i] + 7) * S, (py[i] + 7) * S], fill=255)
                                 for i in range(20, 210, 24)]), (40, 70, 78))
img = over(img, layer(lambda d: [d.line([(px[i] * S, py[i] * S), (px[i] * S, 700 * S)], fill=255, width=S)
                                 for i in range(20, 210, 24)]) * 0.5, (40, 70, 78))
img = glow(img, 1240, 230, 190, 190, (240, 120, 70), 0.3)
img = ball(img, 1240, 230, 95, (225, 75, 45))
img = over(img, layer(lambda d: figure(d, 205, 712, 58)), (30, 36, 40))
out("4-trajectory-ahead.png", img, rng)

# 5. "One source" (variation): a central sun lights every orbiting planet from its own side.
rng = np.random.default_rng(22)
img = bg((24, 58, 68), 0.25)
cx, cy = 800, 400
img = glow(img, cx, cy, 260, 260, (250, 210, 150), 0.35)
orbit = layer(lambda d: [d.ellipse([(cx - a) * S, (cy - a * .32) * S, (cx + a) * S, (cy + a * .32) * S], outline=255, width=2 * S)
                         for a in (260, 420, 600)])
img = over(img, orbit * 0.45, (230, 225, 210))
img = ball(img, cx, cy, 95, (252, 222, 160), 0, 0)
planets = [(260, 0.6, 30, (235, 85, 130)), (260, 3.6, 22, (120, 200, 190)), (420, 2.2, 36, (245, 150, 60)),
           (420, 5.2, 26, (150, 160, 240)), (600, 0.3, 42, (200, 225, 120)), (600, 3.0, 32, (240, 110, 80))]
for a, ang, r, c in planets:
    ox, oy = cx + a * np.cos(ang), cy + a * .32 * np.sin(ang)
    v = np.array([cx - ox, cy - oy])
    v = v / np.linalg.norm(v)
    img = ball(img, ox, oy, r, c, 0.55 * v[0], 0.55 * v[1])   # lit from the side that faces the sun
img = over(img, layer(lambda d: d.line([(0, 820 * S), (W * S, 820 * S)], fill=255, width=2 * S)) * 0.4, (230, 225, 210))
img = over(img, layer(lambda d: figure(d, 1180, 820, 50)), (230, 225, 210))
out("5-one-light.png", img, rng)

# 6. "Everything is a service" (variation, after Levitt 1960): light through a small hole reaches
#    the spot where the person stands; people want the hole, not the drill.
rng = np.random.default_rng(23)
HZ = 520
img = bg((226, 128, 140), 0.05)
img[HZ:] = (np.ones((H - HZ, W, 3)) * np.array([58, 98, 160]) / 255) * (1 - 0.2 * (yy[HZ:] - HZ) / (H - HZ))[..., None]
img = over(img, hfade(layer(lambda d: floor(d, HZ)), HZ, 300) * 0.6, (235, 230, 220))
hx, hy, hr = 560, 260, 16
spot = (1080, 760, 230, 60)
cone = layer(lambda d: d.polygon([((hx - hr) * S, hy * S), ((hx + hr) * S, hy * S),
                                  ((spot[0] + spot[2]) * S, spot[1] * S), ((spot[0] - spot[2]) * S, spot[1] * S)], fill=255))
img = over(img, cone * np.clip((yy - hy) / 600, 0.15, 0.4)[..., None], (255, 240, 220))
img = over(img, np.clip((1 - ((xx - spot[0]) ** 2 / spot[2] ** 2 + (yy - spot[1]) ** 2 / spot[3] ** 2)) * 4, 0, 1)[..., None] * 0.5,
           (255, 236, 215))
img = over(img, disc(hx, hy, hr + 3), (255, 248, 235))
img = glow(img, hx, hy, 45, 45, (255, 240, 220), 0.5)
img = over(img, layer(lambda d: figure(d, 1080, 770, 60)), (30, 32, 60))
out("6-hole-not-drill.png", img, rng)
