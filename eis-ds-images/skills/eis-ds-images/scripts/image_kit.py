"""Tokens and basic shapes for images in the visual style of eis-ds.

Every function returns SVG. A scene is the sum of those strings, passed to draw().
Coordinates are pixels on a canvas of 960 x 540 (16:9) by default; draw(size=(w, h))
takes another size. The PNG comes out at double size. draw() draws the frame (title,
optional subtitle, optional signature); the scene draws only the body, inside body().
The tokens come from the front matter of ../DESIGN.md, which also gives the meaning
of each token and shape. Charts use Observable Plot: see plot() and plot_theme().
"""
import html
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from collections import namedtuple
from pathlib import Path

DESIGN = Path(__file__).resolve().parent.parent / "DESIGN.md"


def _front_matter(file):
    """Minimal YAML reader for the DESIGN.md front matter: nested maps of scalars.
    Returns a flat dict of dotted paths, with {token.references} resolved."""
    lines = file.read_text(encoding="utf-8").split("\n")
    end = lines.index("---", 1)
    flat, stack = {}, []
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        depth = len(raw) - len(raw.lstrip(" "))
        key, _, value = raw.strip().partition(":")
        while stack and stack[-1][0] >= depth:
            stack.pop()
        value = value.strip()
        if value:
            flat[".".join([k for _, k in stack] + [key])] = value.strip("\"'")
        else:
            stack.append((depth, key))
    ref = re.compile(r"^\{([^}]+)\}$")
    for name in flat:
        while ref.match(flat[name]):
            flat[name] = flat[ref.match(flat[name])[1]]
    return flat


TOKENS = _front_matter(DESIGN)


def token(name):
    """Value of a token by its dotted path, e.g. token('colors.ink')."""
    return TOKENS[name]


def px(name):
    """Numeric value of a dimension token, e.g. px('spacing.margin') -> 50."""
    value = float(re.sub(r"px$", "", token(name)))
    return int(value) if value.is_integer() else value


def font(name):
    """(size, weight) of a typography token."""
    return px(f"typography.{name}.fontSize"), int(token(f"typography.{name}.fontWeight"))


INK, MUTED, LINE = token("colors.ink"), token("colors.muted"), token("colors.line")
ACCENT, ACCENT_TEXT = token("colors.accent"), token("colors.accent-text")
ON_ACCENT = token("colors.on-accent")
CANVAS, SURFACE = token("colors.canvas"), token("colors.surface")
GREYS = tuple(token(f"colors.scale.step-{i}") for i in range(1, 5))
FALLBACK = "Helvetica, Arial, sans-serif"
SANS = f'{token("typography.body-md.fontFamily")}, {FALLBACK}'
MONO = f'{token("typography.label-md.fontFamily")}, {FALLBACK}'
OUTLINE, DIVIDER, DATA = (px(f"spacing.stroke.{k}") for k in ("outline", "divider", "data"))
WIDTH, HEIGHT = int(px("spacing.canvas-width")), int(px("spacing.canvas-height"))
MARGIN, MARGIN_BOTTOM = px("spacing.margin"), px("spacing.margin-bottom")
DASH = 'stroke-dasharray="5 5"'
HEAD, HEAD_ANGLE = 11, 0.5  # arrow head: leg length in px, half-angle in radians


def _fonts_url():
    weights = {}
    for name, value in TOKENS.items():
        if name.startswith("typography.") and name.endswith(".fontFamily"):
            weight = token(name.replace("fontFamily", "fontWeight"))
            weights.setdefault(value, set()).add(int(weight))
    families = "&".join(f"family={f.replace(' ', '+')}:wght@{';'.join(map(str, sorted(w)))}"
                        for f, w in sorted(weights.items()))
    return f"https://fonts.googleapis.com/css2?{families}&display=block"


FONTS = _fonts_url()
D3_JS = "https://cdn.jsdelivr.net/npm/d3@7.9.0/dist/d3.min.js"
PLOT_JS = "https://cdn.jsdelivr.net/npm/@observablehq/plot@0.6.17/dist/plot.umd.min.js"


def text(x, y, value, size=None, color=INK, anchor="start", mono=False, weight=400, fit=None):
    """One line of text. y is the baseline. fit = width in px the line must not exceed."""
    size = size or font("body-md")[0]
    family = MONO if mono else SANS
    spacing = ' letter-spacing="-1"' if size > 35 else ""
    limit = f' data-fit="{fit}"' if fit else ""
    return (f'<text x="{x}" y="{y}" font-size="{size:g}" fill="{color}" text-anchor="{anchor}" '
            f'font-weight="{weight}" font-family="{family}"{spacing}{limit}>{html.escape(value, quote=False)}</text>')


# The frame: title at the top left, subtitle under it, signature at the bottom right.
TITLE_Y = round(MARGIN + 0.8 * font("headline-display")[0])      # title baseline
SUBTITLE_Y = round(TITLE_Y + 0.82 * font("headline-display")[0])  # subtitle baseline

Body = namedtuple("Body", "left top right bottom width height cx cy")


def body(subtitle=None, signature=None, size=None):
    """Free area of the body: where the scene draws. Pass the same subtitle, signature
    and size that go to draw(). It starts `margin` below the last line of the frame and
    ends `margin-bottom` above the bottom edge, or above the signature row when there
    is a signature. Every shape and every text baseline of the scene stays inside it."""
    w, h = size or (WIDTH, HEIGHT)
    top = (SUBTITLE_Y if subtitle else TITLE_Y) + MARGIN
    bottom = h - MARGIN_BOTTOM * (2 if signature else 1)
    return Body(MARGIN, top, w - MARGIN, bottom, w - 2 * MARGIN, bottom - top,
                w / 2, (top + bottom) / 2)


def _frame(title, subtitle, signature, w, h):
    size, weight = font("headline-display")
    out = text(MARGIN, TITLE_Y, title, size, weight=weight, fit=w - 2 * MARGIN)
    if subtitle:
        out += text(MARGIN, SUBTITLE_Y, subtitle, font("label-md")[0], MUTED, mono=True, fit=w - 2 * MARGIN)
    if signature:
        out += text(w - MARGIN, h - MARGIN_BOTTOM, signature, font("label-sm")[0], MUTED, "end", mono=True)
    return f'<g data-frame="1">{out}</g>'


def note(y, value, size=None, x=None):
    """Muted centred line: the conclusion of the image or of one part.
    x defaults to the centre of the default canvas; with another size use body(...).cx."""
    return text(WIDTH / 2 if x is None else x, y, value, size, MUTED, "middle")


def path(d, color=INK, width=OUTLINE, extra=""):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:g}" stroke-linecap="round" {extra}/>'


def rule(x1, y, x2):
    """Light divider."""
    return path(f"M{x1} {y}H{x2}", LINE, DIVIDER)


def circle(x, y, r, fill="none", stroke=INK, width=OUTLINE, dashed=False):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{width:g}" {DASH if dashed else ""}/>')


def bar(x, y, w, h, color=INK):
    """Solid bar of a chart drawn by hand (fallback when Plot does not load)."""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{px("rounded.sm"):g}" fill="{color}"/>'


def curve(d, accent=False):
    """Data line of a chart drawn by hand (fallback when Plot does not load)."""
    return path(d, ACCENT if accent else INK, DATA)


def dot(x, y, r=6.75, color=ACCENT):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def box(x, y, w, h, value="", size=None, fill=SURFACE, stroke=INK, dashed=False):
    """Rounded box with centred text. Break lines with \\n. On an ACCENT fill the text is ON_ACCENT."""
    size = size or font("body-lg")[0]
    lines = value.split("\n")
    step = size * 1.4
    top = y + h / 2 - (len(lines) - 1) * step / 2 + size * 0.35
    out = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{px("rounded.md"):g}" fill="{fill}" '
           f'stroke="{stroke}" stroke-width="{OUTLINE:g}" {DASH if dashed else ""}/>')
    color = ON_ACCENT if fill == ACCENT else INK
    return out + "".join(text(x + w / 2, top + i * step, line, size, color, "middle", fit=w - 24)
                         for i, line in enumerate(lines) if line)


def ellipse(x, y, rx, ry, value, accent=False):
    """A state. accent = the point that matters (solid orange). Otherwise uncertain (dashed)."""
    if accent:
        size, weight = font("state-label")
        shape = f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{ACCENT}"/>'
        return shape + text(x, y + 8, value, size, ON_ACCENT, "middle", weight=weight, fit=2 * rx - 24)
    shape = (f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{CANVAS}" '
             f'stroke="{MUTED}" stroke-width="{OUTLINE:g}" {DASH}/>')
    return shape + text(x, y + 7, value, 22, MUTED, "middle", fit=2 * rx - 24)


def _head(x2, y2, a):
    return "".join(f"M{x2 - HEAD * math.cos(a + k):.1f} {y2 - HEAD * math.sin(a + k):.1f}L{x2:.1f} {y2:.1f}"
                   for k in (HEAD_ANGLE, -HEAD_ANGLE))


def arrow(x1, y1, x2, y2, color=INK):
    """Straight arrow with an open head. Leave arrow-gap px between its ends and the shapes."""
    return path(f"M{x1} {y1}L{x2} {y2}{_head(x2, y2, math.atan2(y2 - y1, x2 - x1))}", color)


def arc_arrow(cx, cy, r, start, end, color=INK):
    """Clockwise arrow on a circle, for cycles. Angles in degrees: 0 = right, 90 = down."""
    a, b = math.radians(start), math.radians(end)
    x1, y1, x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a), cx + r * math.cos(b), cy + r * math.sin(b)
    large = 1 if (end - start) % 360 > 180 else 0
    head = _head(x2, y2, b + math.pi / 2 - 5.5 / r)
    return path(f"M{x1:.1f} {y1:.1f}A{r} {r} 0 {large} 1 {x2:.1f} {y2:.1f}{head}", color)


def plot_theme():
    """The one theme of every chart, from the DESIGN.md tokens. In plot() it is `T`:
    T.options are merged under the chart options; spread the others into marks, e.g.
    Plot.lineY(data, {...T.dataLine, x: "week", y: "value"})."""
    axis = {"tickSize": 0, "tickPadding": 8, "labelArrow": "none", "grid": False}
    label = {"fontFamily": MONO, "fontSize": font("label-md")[0], "fill": MUTED}
    return {
        "ink": INK, "muted": MUTED, "line": LINE, "accent": ACCENT, "accentText": ACCENT_TEXT,
        "onAccent": ON_ACCENT, "canvas": CANVAS, "surface": SURFACE, "scale": list(GREYS), "sans": SANS, "mono": MONO,
        "radius": px("rounded.sm"), "outline": OUTLINE, "divider": DIVIDER,
        "options": {
            "style": {"fontFamily": MONO, "fontSize": f'{font("label-sm")[0]:g}px', "color": MUTED,
                      "background": "none", "overflow": "visible"},
            "grid": False, "x": axis, "y": axis, "color": {"range": list(reversed(GREYS))},
        },
        "dataLine": {"stroke": INK, "strokeWidth": DATA, "strokeLinecap": "round", "strokeLinejoin": "round"},
        "text": {"fontFamily": SANS, "fontSize": font("body-lg")[0], "fill": INK},
        "label": label,
        "accentLabel": {**label, "fill": ACCENT_TEXT},
        "axisLabel": {**label, "fontSize": font("label-sm")[0]},
        "arrow": {"stroke": INK, "strokeWidth": OUTLINE, "strokeLinecap": "round",
                  "headLength": HEAD, "headAngle": round(math.degrees(2 * HEAD_ANGLE), 1)},
    }


def plot(x, y, w, h, options, data=None):
    """A chart drawn by Observable Plot in the region (x, y, w, h) of the canvas.
    options = a JavaScript object literal for Plot.plot(), merged over T.options.
    Inside it, `Plot`, `d3`, `T` (plot_theme()) and `data` (this argument, as JSON) exist."""
    spec = json.dumps({"x": x, "y": y, "w": w, "h": h, "options": options, "data": data})
    return f'<g data-plot="{html.escape(spec)}"/>'


def chrome():
    found = [os.environ.get("CHROME", ""),
             "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    found += [shutil.which(n) or "" for n in ("google-chrome", "chromium", "chrome")]
    for candidate in found:
        if candidate and Path(candidate).exists():
            return candidate
    raise SystemExit("Chrome not found. Set CHROME to its path.")


RUN = """<script>
const merge=(a,b)=>{const o={...a};for(const k in b){const v=b[k];
o[k]=v&&a[k]&&typeof v==='object'&&typeof a[k]==='object'&&!Array.isArray(v)?merge(a[k],v):v}return o};
function charts(bad){const all=[...document.querySelectorAll('g[data-plot]')];if(!all.length)return;
if(typeof Plot==='undefined'||typeof d3==='undefined'){bad.push('chart not drawn: d3 or Plot did not load from the CDN');return}
for(const g of all){const p=JSON.parse(g.dataset.plot);try{
const o=new Function('Plot','d3','T','data','return ('+p.options+')')(Plot,d3,T,p.data);
const s=Plot.plot(merge(merge(T.options,{width:p.w,height:p.h}),o));
if(s.tagName.toLowerCase()!=='svg'){bad.push('chart not drawn: Plot made a figure (legend, title or caption)');continue}
s.setAttribute('x',p.x);s.setAttribute('y',p.y);Object.assign(s.style,{width:p.w+'px',height:p.h+'px',maxWidth:'none'});
g.replaceWith(s)}catch(e){bad.push('chart error: '+e.message)}}}
addEventListener('load',()=>{const bad=[];charts(bad);document.fonts.ready.then(()=>{
const root=document.querySelector('body>svg'),c=root.getBoundingClientRect(),W=c.width,H=c.height;
for(const t of root.querySelectorAll('text')){const r=t.getBoundingClientRect(),x=r.left-c.left,y=r.top-c.top;
if(x<20||x+r.width>W-20||y<0||y+r.height>H)bad.push('outside the canvas: '+t.textContent);
if(t.dataset.fit&&t.getBBox().width>+t.dataset.fit)bad.push('wider than its shape: '+t.textContent);}
const box=e=>e.getBoundingClientRect(),hit=(a,b)=>a.left<b.right+8&&b.left<a.right+8&&a.top<b.bottom+8&&b.top<a.bottom+8;
const frame=[...root.querySelectorAll('g[data-frame] text')];
for(const t of root.querySelectorAll('g[data-scene] :is(text,rect,circle,ellipse,path,line,polyline,polygon)'))for(const f of frame)
if(hit(box(t),box(f)))bad.push('touches the frame ('+f.textContent+'): '+(t.textContent||t.tagName+' outside body()'));
document.body.dataset.font=[...document.fonts].some(f=>f.status==='loaded')?'Geist':'Helvetica (Geist did not load)';
document.body.dataset.svg=new XMLSerializer().serializeToString(root);
document.body.dataset.check=bad.join(' | ')||'ok';})})</script>"""


def _page(svg, scripts=""):
    return (f'<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="{FONTS}">{scripts}'
            f"<style>body{{margin:0}}svg{{display:block}}</style><body>{svg}")


def _embed_fonts(svg):
    """Put the @import of FONTS right after the root <svg> tag, so the .svg file loads Geist
    by itself when it opens outside the render (a browser with network)."""
    style = f'<style>@import url("{html.escape(FONTS, quote=False)}");</style>'
    end = svg.index(">") + 1
    return svg[:end] + style + svg[end:]


def draw(out, scene, title, subtitle=None, size=None, signature=None):
    """Write <out>.png (2x, the image the user gets) and <out>.svg (editable, as rendered, with
    the @import of the Geist fonts), with the frame around the scene:
    the title (required), the subtitle (optional) and the signature (optional, only when the
    user asks for one). size = (width, height); the default is the canvas tokens, 960 x 540.
    Stop when a text leaves the canvas or does not fit, an element touches the frame, or a chart is not drawn."""
    if not title or not title.strip():
        raise SystemExit("draw() needs a title")
    width, height = size or (WIDTH, HEIGHT)
    out = Path(out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}"><rect width="{width}" height="{height}" fill="{CANVAS}"/>'
           f'<g data-scene="1">{scene}</g>{_frame(title, subtitle, signature, width, height)}</svg>')
    scripts = f'<script src="{D3_JS}"></script><script src="{PLOT_JS}"></script>' if "data-plot=" in scene else ""
    theme = f"<script>const T={json.dumps(plot_theme())};</script>"
    base = [chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
            "--virtual-time-budget=8000", f"--window-size={width},{height}"]
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "scene.html"
        source.write_text(_page(svg, scripts) + theme + RUN, encoding="utf-8")
        dom = subprocess.run(base + ["--dump-dom", source.as_uri()],
                             capture_output=True, text=True, timeout=90).stdout
        result = re.search(r'data-check="([^"]*)"', dom)
        if not result or result[1] != "ok":
            raise SystemExit(f"{out.name}: {html.unescape(result[1]) if result else 'the page did not render'}")
        final = html.unescape(re.search(r'data-svg="([^"]*)"', dom)[1])
        source.write_text(_page(final), encoding="utf-8")
        png = out.with_name(out.name + ".png")
        subprocess.run(base + ["--force-device-scale-factor=2", f"--screenshot={png}", source.as_uri()],
                       capture_output=True, timeout=90, check=True)
    editable = out.with_name(out.name + ".svg")
    editable.write_text(_embed_fonts(final), encoding="utf-8")
    used = html.unescape(re.search(r'data-font="([^"]*)"', dom)[1])
    print(f"{png} | font: {used} | editable: {editable}")
