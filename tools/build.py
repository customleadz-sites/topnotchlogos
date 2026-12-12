"""Builds the three logo ideas for Top Notch Tint & Detailing.

Run from anywhere:
    uv run --with fonttools python3 "logo-ideas/tools/build.py"

Writes logo-ideas/svg/*.svg (letters are turned into shapes, so the files
work without the fonts installed) and logo-ideas/index.html (the board).
"""
import math
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
SVG = OUT / "svg"
SVG.mkdir(exist_ok=True)

# the site's colors (design-preview/a1.html)
GREY = "#202124"
GREY_DEEP = "#18191b"
TEXT = "#ecebe7"
RED = "#cf2330"
SLANT = math.tan(math.radians(20))  # the site's one slant (skewX -20deg)

_fonts = {}


def font(name, wght):
    key = (name, wght)
    if key not in _fonts:
        f = TTFont(HERE / "fonts" / f"{name}.ttf")
        _fonts[key] = instantiateVariableFont(f, {"wght": wght})
    return _fonts[key]


def cap(name, wght, size):
    f = font(name, wght)
    return f["OS/2"].sCapHeight * size / f["head"].unitsPerEm


def glyphs(name, wght, text, size, tracking=0.0):
    """-> list of (glyphname, x offset, advance) in output units, and total width."""
    f = font(name, wght)
    upm = f["head"].unitsPerEm
    cmap = f.getBestCmap()
    hmtx = f["hmtx"]
    s = size / upm
    out, x = [], 0.0
    for i, ch in enumerate(text):
        g = cmap[ord(ch)]
        adv = hmtx[g][0] * s
        out.append((g, x, adv))
        x += adv + (tracking * size if i < len(text) - 1 else 0)
    return out, x


def glyph_d(name, wght, g, size, x, y):
    f = font(name, wght)
    s = size / f["head"].unitsPerEm
    gs = f.getGlyphSet()
    pen = SVGPathPen(gs, lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x, y)))
    return pen.getCommands()


def text(name, wght, txt, size, x, y, tracking=0.0, anchor="start", fit=None):
    """Text as one path. y = baseline. fit = stretch the letter spacing to this width."""
    gl, w = glyphs(name, wght, txt, size, tracking)
    if fit is not None and len(txt) > 1:
        tracking += (fit - w) / (len(txt) - 1) / size
        gl, w = glyphs(name, wght, txt, size, tracking)
    if anchor == "middle":
        x -= w / 2
    elif anchor == "end":
        x -= w
    d = "".join(glyph_d(name, wght, g, size, x + gx, y) for g, gx, _ in gl)
    return d, w


def arc_text(name, wght, txt, size, cx, cy, r_mid, tracking=0.0, bottom=False):
    """Letters set around a circle, centered on 12 o'clock (or 6 o'clock)."""
    gl, w = glyphs(name, wght, txt, size, tracking)
    c = cap(name, wght, size)
    parts = []
    for g, gx, adv in gl:
        mid = gx + adv / 2 - w / 2          # distance along the arc from center
        ang = math.degrees(mid / r_mid)
        if bottom:
            ang = -ang
            y = cy + r_mid + c / 2
        else:
            y = cy - r_mid + c / 2
        d = glyph_d(name, wght, g, size, cx - adv / 2, y)
        if d:
            parts.append(f'<path transform="rotate({ang:.3f} {cx} {cy})" d="{d}"/>')
    return "".join(parts), math.degrees(w / r_mid)


def svg(w, h, body, pad=0):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad:.1f} {-pad:.1f} '
            f'{w + 2 * pad:.1f} {h + 2 * pad:.1f}" role="img">{body}</svg>')


# ---------------------------------------------------------------- 1. THREE BARS
RED_DEEP = "#8f1620"   # the darker of the two reds


def logo_bars(fg=TEXT, red=RED, red2=RED_DEEP, bar3=None, sub=None, gap=0.0, shadow=0.0, icon=False):
    """shadow = how dark the overlap shadow is at its darkest (0 = none)."""
    """gap = space between the bars as a share of one bar (0 = touching)."""
    bar3 = bar3 or fg
    sub = sub or fg
    S, W8 = 100, 800
    c = cap("Unbounded", W8, S)
    _, w = text("Unbounded", W8, "NOTCH", S, 0, 0, tracking=-0.015)
    d1, w1 = text("Unbounded", W8, "TOP", S, 0, c, tracking=-0.015)
    row2 = c + c * 0.24 + c
    d2, _ = text("Unbounded", W8, "NOTCH", S, 0, row2, tracking=-0.015)
    # bar width is fixed (the width from the first draft, when the bars had gaps)
    dx = c * SLANT
    b = (w - (w1 + S * 0.10) - dx) / (3 + 2 * 0.42)
    # the three bars touch and sit flush with the right edge of NOTCH
    x0 = w - dx - 3 * b - 2 * gap * b
    bars = ""
    for i, col in enumerate((red2, red, bar3)):
        bx = x0 + i * b * (1 + gap)
        shape = f'M{bx + dx:.2f} 0H{bx + dx + b:.2f}L{bx + b:.2f} {c:.2f}H{bx:.2f}Z'
        bars += f'<path fill="{col}" d="{shape}"/>'
        if shadow and i < 2:
            # the bar to the right sits on top and drops a soft shadow onto this one
            n = math.hypot(c, dx)
            mx, my = bx + b + dx / 2, c / 2            # middle of this bar's right edge
            ln = b * 0.62
            gid = f"sh{i}"
            bars += (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{mx:.2f}" y1="{my:.2f}" '
                     f'x2="{mx - c / n * ln:.2f}" y2="{my - dx / n * ln:.2f}">'
                     f'<stop offset="0" stop-color="#000" stop-opacity="{shadow:.2f}"/>'
                     f'<stop offset=".35" stop-color="#000" stop-opacity="{shadow * 0.38:.2f}"/>'
                     f'<stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>'
                     f'<path fill="url(#{gid})" d="{shape}"/>')
    if icon:      # the three bars alone
        return w - x0, c, f'<g transform="translate({-x0:.2f} 0)">{bars}</g>'
    ss = 17.5
    sy = row2 + c * 0.36 + cap("Figtree", 600, ss)
    d3, _ = text("Figtree", 600, "TINT & DETAILING", ss, 1, sy, fit=w - 2)
    body = (f'<path fill="{fg}" d="{d1}{d2}"/>{bars}<path fill="{sub}" d="{d3}"/>')
    return w, sy, body


# ---------------------------------------------------------------- 2. TN ICON + NAME
# Kennedy's TN mark, redrawn as clean shapes from his picture (tools/tn-icon-reference.png).
TN_W, TN_H, TN_BODY = 593, 381, 306     # full size; TN_BODY = height without the N's tail


def icon_tn(fg=TEXT, red=RED):
    t = 'M0 60L63 0H420L369 60H216L165 306H91L141 60Z'
    n = 'M244 86H319L434 219L461.3 86H542L496.9 306H415L300 175L273 305L184 381Z'
    flag = 'M462 0H593L546 55H415Z'
    return f'<path fill="{fg}" d="{t}{n}"/><path fill="{red}" d="{flag}"/>'


def logo_badge(fg=TEXT, red=RED, sub=None, accent=None):
    sub = sub or fg
    B = 150                                   # icon height, tail included
    k = B / TN_H
    S = 50
    c = cap("Unbounded", 600, S)
    x = TN_W * k + 34
    ss = 15.5
    cs = cap("Figtree", 600, ss)
    gap = 20
    block = c + gap + cs
    # the words line up with the middle of the letters, not counting the tail
    y1 = (TN_BODY * k - block) / 2 + c
    d1, w1 = text("Unbounded", 600, "TOP NOTCH", S, x, y1, tracking=0.06)
    # small slanted red dash, then the second line
    dash_w, dash_h = 26, 3.2
    y2 = y1 + gap + cs
    dy = y2 - cs / 2 - dash_h / 2
    sk = dash_h * SLANT
    dash = (f'<path fill="{red}" d="M{x + 2 + sk:.2f} {dy:.2f}h{dash_w}l{-sk:.2f} {dash_h}h{-dash_w}Z"/>')
    tx = x + 2 + dash_w + 14
    d2, _ = text("Figtree", 600, "TINT & DETAILING", ss, tx, y2, fit=x + w1 - tx - 2)
    body = (f'<g transform="scale({k:.4f})">{icon_tn(fg, accent or red)}</g>'
            + f'<path fill="{fg}" d="{d1}"/>' + dash + f'<path fill="{sub}" d="{d2}"/>')
    return x + w1, B, body


# ---------------------------------------------------------------- 3. ROUND SEAL
def sparkle(cx, cy, r, fill, pinch=0.16):
    p = r * pinch
    return (f'<path fill="{fill}" d="M{cx} {cy - r}Q{cx + p} {cy - p} {cx + r} {cy}'
            f'Q{cx + p} {cy + p} {cx} {cy + r}Q{cx - p} {cy + p} {cx - r} {cy}'
            f'Q{cx - p} {cy - p} {cx} {cy - r}Z"/>')


def logo_seal(fg=TEXT, red=RED, on_red="#fff", uid="s"):
    R = 200
    cx = cy = R
    r_out, r_in, r_mid, r_disc = 196, 120, 158, 104
    top, a_top = arc_text("Unbounded", 700, "TOP NOTCH", 40, cx, cy, r_mid, tracking=0.07)
    bot, a_bot = arc_text("Unbounded", 500, "TINT & DETAILING", 21.5, cx, cy, r_mid,
                          tracking=0.11, bottom=True)
    # slanted red dashes at 9 and 3 o'clock
    dashes = ""
    for sx in (cx - r_mid, cx + r_mid):
        dashes += (f'<path fill="{red}" d="M{sx - 9 + 5:.1f} {cy - 7}h9l-5 14h-9Z"/>')
    rings = (f'<circle cx="{cx}" cy="{cy}" r="{r_out}" fill="none" stroke="{fg}" stroke-width="5"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r_in}" fill="none" stroke="{fg}" stroke-width="2"/>')
    # center: a pane of glass, one half tinted red, cut on the site's slant
    off = r_disc * SLANT
    half = (f'<clipPath id="{uid}c"><circle cx="{cx}" cy="{cy}" r="{r_disc}"/></clipPath>'
            f'<g clip-path="url(#{uid}c)">'
            f'<path fill="{red}" d="M{cx - r_disc - 5} {cy - r_disc - 5}H{cx + off + 12:.1f}'
            f'L{cx - off + 12:.1f} {cy + r_disc + 5}H{cx - r_disc - 5}Z"/></g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r_disc}" fill="none" stroke="{fg}" stroke-width="2"/>')
    stars = sparkle(cx + 52, cy - 14, 34, fg) + sparkle(cx + 82, cy + 30, 13, fg)
    stars += sparkle(cx - 50, cy + 12, 22, on_red)
    body = rings + half + stars + f'<g fill="{fg}">{top}{bot}</g>' + dashes
    return 2 * R, 2 * R, body


# ---------------------------------------------------------------- write files
def save(name, w, h, body, pad):
    s = svg(w, h, body, pad)
    (SVG / f"{name}.svg").write_text(s)
    return s


INK = GREY
for old in SVG.glob("*.svg"):
    old.unlink()
files = {}
w, h, b = logo_bars(shadow=0.34)
files["1-three-bars-dark"] = save("1-three-bars-for-dark-backgrounds", w, h, b, 6)
w, h, b = logo_bars(fg=INK, shadow=0.34)
files["1-three-bars-light"] = save("1-three-bars-for-light-backgrounds", w, h, b, 6)
# all white bars: they touch, and a lighter shadow keeps them apart
w, h, b = logo_bars(fg=TEXT, red=TEXT, red2=TEXT, shadow=0.20)
files["1-three-bars-one"] = save("1-three-bars-all-white", w, h, b, 6)
w, h, b = logo_badge()
files["2-tn-dark"] = save("2-tn-for-dark-backgrounds", w, h, b, 6)
w, h, b = logo_badge(fg=INK)
files["2-tn-light"] = save("2-tn-for-light-backgrounds", w, h, b, 6)
w, h, b = logo_badge(fg=TEXT, red=TEXT)
files["2-tn-one"] = save("2-tn-one-color-white", w, h, b, 6)
files["2-tn-icon"] = save("2-tn-icon-only-for-dark-backgrounds", TN_W, TN_H, icon_tn(), 0)
files["2-tn-icon-light"] = save("2-tn-icon-only-for-light-backgrounds", TN_W, TN_H, icon_tn(INK), 0)
w, h, b = logo_seal(uid="d")
files["3-seal-dark"] = save("3-round-seal-for-dark-backgrounds", w, h, b, 4)
w, h, b = logo_seal(fg=INK, uid="l")
files["3-seal-light"] = save("3-round-seal-for-light-backgrounds", w, h, b, 4)
w, h, b = logo_seal(fg=TEXT, red=TEXT, on_red=GREY, uid="o")
files["3-seal-one"] = save("3-round-seal-one-color-white", w, h, b, 4)


# ---------------------------------------------------------------- final files (Brandon picked idea 1)
# Six square (1:1) files: the full logo and the three bars icon, each on dark, on white and on red.
FINAL = OUT / "final"
FINAL.mkdir(exist_ok=True)
WHITE = "#ffffff"
VERSIONS = (("on-dark", GREY, dict(shadow=0.34)),
            ("on-white", WHITE, dict(fg=INK, shadow=0.34)),
            ("on-red", RED, dict(fg=TEXT, red=TEXT, red2=TEXT, shadow=0.20)))
for tag, bg, kw in VERSIONS:
    for kind, share in (("logo", 0.72), ("icon", 0.58)):
        w, h, b = logo_bars(icon=(kind == "icon"), **kw)
        side = w / share
        ox, oy = (side - w) / 2, (side - h) / 2
        (FINAL / f"top-notch-{kind}-{tag}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {side:.1f} {side:.1f}" width="2000" height="2000">'
            f'<rect width="100%" height="100%" fill="{bg}"/>'
            f'<g transform="translate({ox:.2f} {oy:.2f})">{b}</g></svg>')


# ---------------------------------------------------------------- the board
def header_mock(logo_html, h, name=False):
    brand = '<span class="mock-name">TOP NOTCH<small>TINT &amp; DETAILING</small></span>' if name else ""
    return f'''<div class="mock"><div class="mock-logo" style="height:{h}px">{logo_html}{brand}</div>
      <nav><span class="on">Home</span><span>Window Tint</span><span>Detailing</span><span>Pricing</span><span>Reviews</span><b>Get a Quote</b></nav></div>'''


def section(n, name, idea, where, dark, light, one, header, extra="", one_label="One color (stickers, window vinyl, stamps)"):
    return f'''
<section class="idea" id="idea-{n}">
  <header><p class="eyebrow">Idea {n} of 3</p><h2>{name}</h2></header>
  <div class="stage dark big">{dark}</div>
  <div class="row">
    <div class="stage light">{light}<em>On white (paper, invoices, shirts)</em></div>
    <div class="stage red">{one}<em>{one_label}</em></div>
  </div>
  {extra}
  <p class="label">How it sits in the website menu</p>
  {header}
</section>'''


small = lambda s, px: f'<span class="tiny" style="width:{px}px;height:{px}px">{s}</span>'

s1 = section(
    1, "Three Bars",
    "Just the name, big and bold, in the same lettering the website headlines use. Three slanted bars sit "
    "beside TOP with no gaps (dark red, red, white), each one casting a soft shadow on the one behind it so they look stacked, and lean at the same angle as every button on the site.",
    "the truck door, the tint trailer, the website menu. It reads from far away because it is all letters.",
    files["1-three-bars-dark"], files["1-three-bars-light"], files["1-three-bars-one"],
    header_mock(files["1-three-bars-dark"], 46), one_label="All white (on red or over a photo)")

def sizes(icon):
    return "".join(small(icon, px) for px in (120, 64, 32, 18))


s2 = section(
    2, "TN Icon + Name",
    "A slanted T and N locked together, with one red flag on top, sitting next to the name. "
    "The TN works alone as a small icon.",
    "the Facebook and Google profile picture, the little icon in the browser tab, hats and shirt chests.",
    files["2-tn-dark"], files["2-tn-light"], files["2-tn-one"],
    header_mock(files["2-tn-dark"], 48),
    extra=f'''<p class="label">The icon by itself, at profile picture and browser tab sizes</p>
  <div class="stage dark sizes">{sizes(files["2-tn-icon"])}</div>''')

s3 = section(
    3, "Round Seal",
    "A round stamp, like a shop decal. The middle is a pane of glass: one half tinted red (the tint side), "
    "the other half clear with a shine mark (the detailing side). The name runs around the ring.",
    "a sticker left on the customer's window after a tint job, the back of a shirt, the trailer side. It is too detailed to read tiny, so in the website menu it sits next to the name in plain letters.",
    files["3-seal-dark"], files["3-seal-light"], files["3-seal-one"],
    header_mock(files["3-seal-dark"], 64, name=True))

page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Logo ideas: Top Notch Tint &amp; Detailing</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600&family=Unbounded:wght@300;400;600&display=swap" rel="stylesheet">
<style>
  :root {{ --grey:{GREY}; --deep:{GREY_DEEP}; --lift:#2c2d30; --text:{TEXT}; --muted:#a9aaad; --red:{RED}; --line:rgba(255,255,255,.14); }}
  * {{ box-sizing: border-box; margin: 0; }}
  html, body {{ overflow-x: hidden; }}
  body {{ background: var(--deep); color: var(--text); font: 17px/1.55 Figtree, system-ui, sans-serif; }}
  .wrap {{ max-width: 1080px; margin: 0 auto; padding: clamp(28px, 6vw, 72px) clamp(18px, 4vw, 40px) 80px; }}
  h1, h2 {{ font-family: Unbounded, sans-serif; font-weight: 300; line-height: 1.1; letter-spacing: -.01em; }}
  h1 {{ font-size: clamp(30px, 5vw, 52px); }}
  h2 {{ font-size: clamp(26px, 4vw, 40px); margin: 6px 0 14px; }}
  .eyebrow {{ font-size: 12px; font-weight: 600; letter-spacing: .26em; text-transform: uppercase; color: var(--muted); display: flex; align-items: center; gap: 14px; }}
  .eyebrow::before {{ content: ""; width: 26px; height: 2px; background: var(--red); transform: skewX(-20deg); }}
  .intro {{ max-width: 62ch; color: var(--muted); margin-top: 18px; }}
  .jump {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 28px; }}
  .jump a {{ color: var(--text); text-decoration: none; font-size: 14px; font-weight: 600; background: var(--lift); padding: 10px 22px; clip-path: polygon(12px 0, 100% 0, calc(100% - 12px) 100%, 0 100%); }}
  .jump a:hover {{ background: var(--red); }}
  .idea {{ margin-top: clamp(56px, 9vw, 110px); padding-top: 34px; border-top: 1px solid var(--line); }}
  .lead {{ max-width: 64ch; color: #cfcfcc; }}
  .stage {{ position: relative; display: grid; grid-template-columns: minmax(0, 1fr); place-items: center; padding: clamp(34px, 6vw, 70px) clamp(22px, 5vw, 60px); margin-top: 22px; }}
  .stage svg {{ display: block; width: 100%; max-width: 560px; height: auto; max-height: 300px; }}
  .stage.big {{ clip-path: polygon(0 0, calc(100% - 34px) 0, 100% 34px, 100% 100%, 0 100%); min-height: 380px; }}
  .stage.big svg {{ max-width: 640px; max-height: 330px; }}
  .dark {{ background: var(--grey); }}
  .light {{ background: #f4f3ef; }}
  .red {{ background: var(--red); }}
  .row {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 22px; }}
  .row .stage {{ min-height: 290px; padding-bottom: 62px; }}
  .row .stage svg {{ max-width: 340px; max-height: 190px; }}
  .stage em {{ position: absolute; left: 18px; bottom: 14px; font-style: normal; font-size: 12.5px; letter-spacing: .04em; }}
  .light em {{ color: #5d5e61; }} .red em {{ color: rgba(255,255,255,.85); }}
  .label {{ margin: 34px 0 0; font-size: 12px; font-weight: 600; letter-spacing: .22em; text-transform: uppercase; color: var(--muted); }}
  .sizes {{ display: flex; align-items: flex-end; justify-content: center; gap: clamp(20px, 5vw, 54px); min-height: 0; padding: 36px; margin-top: 14px; }}
  .tiny svg {{ width: 100%; height: 100%; max-width: none; max-height: none; }}
  .mock {{ margin-top: 14px; background: var(--grey); border-bottom: 1px solid var(--line); display: flex; align-items: center; justify-content: space-between; gap: 24px; padding: 16px clamp(16px, 3vw, 34px); overflow: hidden; }}
  .mock-logo {{ display: flex; align-items: center; gap: 16px; }}
  .mock-name {{ font-family: Unbounded, sans-serif; font-weight: 600; font-size: 17px; letter-spacing: .14em; line-height: 1.1; }}
  .mock-name small {{ display: block; font-family: Figtree, sans-serif; font-weight: 500; font-size: 10.5px; letter-spacing: .34em; color: var(--muted); margin-top: 5px; }}
  .mock-logo svg {{ height: 100%; width: auto; display: block; }}
  .mock nav {{ display: flex; align-items: center; gap: 26px; font-size: 14px; font-weight: 500; color: #d6d5d1; white-space: nowrap; }}
  .mock nav .on {{ color: #ff4553; }}
  .mock nav b {{ font-weight: 600; color: #fff; background: var(--red); padding: 10px 24px; clip-path: polygon(12px 0, 100% 0, calc(100% - 12px) 100%, 0 100%); }}
  .where {{ margin-top: 22px; color: #cfcfcc; max-width: 70ch; }}
  .where strong {{ color: var(--text); }}
  footer {{ margin-top: 90px; padding-top: 26px; border-top: 1px solid var(--line); color: var(--muted); font-size: 14.5px; max-width: 70ch; }}
  .tiny {{ flex: none; }}
  @media (max-width: 760px) {{
    .row {{ grid-template-columns: minmax(0, 1fr); gap: 14px; }}
    .stage {{ margin-top: 14px; padding: 34px 22px; }}
    .stage.big {{ min-height: 250px; clip-path: polygon(0 0, calc(100% - 24px) 0, 100% 24px, 100% 100%, 0 100%); }}
    .row .stage {{ min-height: 230px; padding-bottom: 56px; }}
    .sizes {{ gap: 22px; padding: 28px 12px; }}
    .sizes .tiny:first-child {{ width: 96px !important; height: 96px !important; }}
    .label {{ letter-spacing: .16em; font-size: 11px; }}
    .mock {{ padding: 14px 16px; }}
    .mock nav span, .mock nav b {{ display: none; }}
    .mock nav::after {{ content: ""; display: block; width: 26px; height: 2px; margin: 9px 0; background: var(--text); box-shadow: 0 -8px 0 var(--text), 0 8px 0 var(--text); }}
    .idea {{ margin-top: 56px; }}
  }}
</style></head>
<body><div class="wrap">
  <p class="eyebrow">Top Notch Tint &amp; Detailing</p>
  <h1 style="margin-top:14px">Three logo ideas</h1>
  <p class="intro">Three different directions, all in the website's matte grey and red. Each one is shown on dark,
  on white, in one color, and in the website menu. Mix and match is fine: tell us which one you like, or which
  parts of each.</p>
  <div class="jump"><a href="#idea-1">1. Three Bars</a><a href="#idea-2">2. TN Icon + Name</a><a href="#idea-3">3. Round Seal</a></div>
  {s1}{s2}{s3}
  <footer>These are first drafts to pick a direction. Once one is chosen we tidy it up and hand over the final
  files for the website, signs, shirts and stickers.</footer>
</div></body></html>'''
(OUT / "index.html").write_text(page)
print("built", len(files), "svgs + index.html")
