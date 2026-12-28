"""Tokens and basic shapes for images in the visual style of eis-ds.

Every function returns SVG. A scene is the sum of those strings, passed to draw().
Coordinates are pixels on a canvas 1000 wide. The PNG comes out at double size.
The meaning of each token and shape is in ../references/visual-guide.md.
"""
import html
import math
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

INK, MUTED, LINE = "#111111", "#6d6d6d", "#cfcfcf"
ACCENT, ACCENT_TEXT = "#f35919", "#b5400c"
CANVAS, WHITE = "#f7f7f7", "#ffffff"
GREYS = ("#dddddd", "#a3a3a3", "#6d6d6d", "#111111")
SANS, MONO = "Geist, Helvetica, Arial, sans-serif", "Geist Mono, Helvetica, Arial, sans-serif"
DASH = 'stroke-dasharray="5 5"'
WIDTH = 1000
FONTS = ("https://fonts.googleapis.com/css2?family=Geist:wght@300;400;500"
         "&family=Geist+Mono:wght@300;400&display=block")


def text(x, y, value, size=18, color=INK, anchor="start", mono=False, weight=400, fit=None):
    """One line of text. y is the baseline. fit = width in px the line must not exceed."""
    family = MONO if mono else SANS
    spacing = ' letter-spacing="-1"' if size > 35 else ""
    limit = f' data-fit="{fit}"' if fit else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" '
            f'font-weight="{weight}" font-family="{family}"{spacing}{limit}>{html.escape(value, quote=False)}</text>')


def title(value):
    return text(50, 86, value, 44, weight=300)


def subtitle(value):
    """Mono line under the title."""
    return text(50, 122, value, 15, MUTED, mono=True)


def note(y, value, size=18):
    """Muted centred line: the conclusion of the image or of one part."""
    return text(500, y, value, size, MUTED, "middle")


def path(d, color=INK, width=1.5, extra=""):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" {extra}/>'


def rule(x1, y, x2):
    """Light divider."""
    return path(f"M{x1} {y}H{x2}", LINE, 1)


def circle(x, y, r, fill="none", stroke=INK, width=1.5, dashed=False):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{width}" {DASH if dashed else ""}/>')


def bar(x, y, w, h, color=INK):
    """Solid bar of a chart."""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{color}"/>'


def curve(d, accent=False):
    """Data line of a chart."""
    return path(d, ACCENT if accent else INK, 3)


def dot(x, y, r=6.75, color=ACCENT):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def box(x, y, w, h, value="", size=20, fill=WHITE, stroke=INK, dashed=False):
    """Rounded box with centred text. Break lines with \\n."""
    lines = value.split("\n")
    step = size * 1.4
    top = y + h / 2 - (len(lines) - 1) * step / 2 + size * 0.35
    out = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" '
           f'stroke="{stroke}" stroke-width="1.5" {DASH if dashed else ""}/>')
    return out + "".join(text(x + w / 2, top + i * step, line, size, INK, "middle", fit=w - 24)
                         for i, line in enumerate(lines) if line)


def ellipse(x, y, rx, ry, value, accent=False):
    """A state. accent = the point that matters (solid orange). Otherwise uncertain (dashed)."""
    if accent:
        shape = f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{ACCENT}"/>'
        return shape + text(x, y + 8, value, 24, INK, "middle", weight=500, fit=2 * rx - 24)
    shape = (f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{CANVAS}" '
             f'stroke="{MUTED}" stroke-width="1.5" {DASH}/>')
    return shape + text(x, y + 7, value, 22, MUTED, "middle", fit=2 * rx - 24)


def arrow(x1, y1, x2, y2, color=INK):
    """Straight arrow with an open head. Leave 12px between its ends and the shapes."""
    a = math.atan2(y2 - y1, x2 - x1)
    head = "".join(f"M{x2 - 11 * math.cos(a + k):.1f} {y2 - 11 * math.sin(a + k):.1f}L{x2} {y2}"
                   for k in (0.5, -0.5))
    return path(f"M{x1} {y1}L{x2} {y2}{head}", color)


def arc_arrow(cx, cy, r, start, end, color=INK):
    """Clockwise arrow on a circle, for cycles. Angles in degrees: 0 = right, 90 = down."""
    a, b = math.radians(start), math.radians(end)
    x1, y1, x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a), cx + r * math.cos(b), cy + r * math.sin(b)
    way = b + math.pi / 2 - 5.5 / r
    head = "".join(f"M{x2 - 11 * math.cos(way + k):.1f} {y2 - 11 * math.sin(way + k):.1f}L{x2:.1f} {y2:.1f}"
                   for k in (0.5, -0.5))
    large = 1 if (end - start) % 360 > 180 else 0
    return path(f"M{x1:.1f} {y1:.1f}A{r} {r} 0 {large} 1 {x2:.1f} {y2:.1f}{head}", color)


def chrome():
    found = [os.environ.get("CHROME", ""),
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    found += [shutil.which(n) or "" for n in ("google-chrome", "chromium", "chrome")]
    for candidate in found:
        if candidate and Path(candidate).exists():
            return candidate
    raise SystemExit("Chrome not found. Set CHROME to its path.")


CHECK = """<script>addEventListener('load',()=>document.fonts.ready.then(()=>{
const bad=[],H=document.querySelector('svg').height.baseVal.value;
for(const t of document.querySelectorAll('text')){const b=t.getBBox();
if(b.x<20||b.x+b.width>980||b.y<0||b.y+b.height>H)bad.push('outside the canvas: '+t.textContent);
if(t.dataset.fit&&b.width>+t.dataset.fit)bad.push('wider than its shape: '+t.textContent);}
document.body.dataset.font=[...document.fonts].some(f=>f.status==='loaded')?'Geist':'Helvetica (Geist did not load)';
document.body.dataset.check=bad.join(' | ')||'ok';}))</script>"""


def draw(out, height, scene):
    """Write <out>.svg (editable source) and <out>.png. Stop when a text does not fit."""
    out = Path(out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
           f'viewBox="0 0 {WIDTH} {height}"><rect width="{WIDTH}" height="{height}" fill="{CANVAS}"/>{scene}</svg>')
    page = (f'<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="{FONTS}">'
            f"<style>body{{margin:0}}svg{{display:block}}</style><body>{svg}{CHECK}")
    base = [chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--virtual-time-budget=8000", f"--window-size={WIDTH},{height}"]
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "scene.html"
        source.write_text(page, encoding="utf-8")
        dom = subprocess.run(base + ["--dump-dom", source.as_uri()],
                             capture_output=True, text=True, timeout=90).stdout
        result = re.search(r'data-check="([^"]*)"', dom)
        if not result or result[1] != "ok":
            raise SystemExit(f"{out.name}: {html.unescape(result[1]) if result else 'the page did not render'}")
        png = out.with_name(out.name + ".png")
        subprocess.run(base + ["--force-device-scale-factor=2", f"--screenshot={png}", source.as_uri()],
                       capture_output=True, timeout=90, check=True)
    out.with_name(out.name + ".svg").write_text(svg, encoding="utf-8")
    font = re.search(r'data-font="([^"]*)"', dom)[1]
    print(f"{png} | font: {font}")
