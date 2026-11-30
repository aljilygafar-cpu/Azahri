"""Generate the footing waterproofing explainer (Arabic, RTL) as HTML with inline SVG.

Section through the edge of a footing: replacement, blinding, footing + KIM, brick wall,
plaster, torch-on membrane, neck band + bitumen, protection, backfill.
Coordinates are in metres (x: outward from footing edge, y: level from natural ground).
Thin layers are exaggerated for legibility.
"""
import re
from pathlib import Path

OUT = Path(__file__).with_name("waterproofing.html")


def bidi(t: str) -> str:
    """Isolate signed numbers (e.g. −2.00) so they keep their order inside Arabic text."""
    return re.sub(r"([−\-]\d+(?:\.\d+)?)", "⁦\\1⁩", t)

C = {
    "clay": "#5b4d42", "clay2": "#7a6a5c",
    "repl": "#dcc792", "repl2": "#b39a58",
    "pcc": "#bfc3c6", "pcc2": "#9aa0a4",
    "conc": "#d7dde2", "conc2": "#98a4ad",
    "brick": "#c4643c", "brick2": "#ecd5c3",
    "plaster": "#f1ead9", "membrane": "#1d2b4f", "bitumen": "#3a2618",
    "prot": "#6fae4f", "fill": "#eadcb3", "fill2": "#c7b17a",
    "void": "#eef5fa", "steel": "#8a1c1c", "hl": "#ff6a13", "red": "#d62828",
    "ink": "#1f2933",
}
FONT = "'Noto Kufi Arabic','DejaVu Sans',sans-serif"

X0, X1, Y0, Y1 = -1.95, 1.60, -2.85, 0.75   # drawing window (m)


def hbidi(t: str) -> str:
    """Same for HTML text: wrap signed numbers in a left-to-right <bdi>."""
    return re.sub(r"([−\-]\d+(?:\.\d+)?)", r'<bdi dir="ltr">\1</bdi>', t)


class Canvas:
    def __init__(self, s, left=0, top=0, pid="a", ts=1.0, y1=Y1):
        self.s, self.pid, self.ts = s, pid, ts
        self.ox = left - X0 * s
        self.oy = top + y1 * s
        self.items = []

    def X(self, x):
        return self.ox + x * self.s

    def Y(self, y):
        return self.oy - y * self.s

    def k(self, v):  # scale a px size defined for s=250
        return v * self.s / 250

    def add(self, t):
        self.items.append(t)

    def rect(self, x1, y1, x2, y2, fill, stroke="none", sw=0, extra=""):
        self.add(f'<rect x="{self.X(x1):.1f}" y="{self.Y(y2):.1f}" width="{(x2-x1)*self.s:.1f}" '
                 f'height="{(y2-y1)*self.s:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')

    def line(self, x1, y1, x2, y2, stroke, sw, extra=""):
        self.add(f'<line x1="{self.X(x1):.1f}" y1="{self.Y(y1):.1f}" x2="{self.X(x2):.1f}" '
                 f'y2="{self.Y(y2):.1f}" stroke="{stroke}" stroke-width="{sw:.2f}" {extra}/>')

    def path(self, pts, stroke, sw, fill="none", extra=""):
        d = " ".join(("M" if i == 0 else "L") + f"{self.X(x):.1f},{self.Y(y):.1f}" for i, (x, y) in enumerate(pts))
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw:.2f}" '
                 f'stroke-linejoin="round" stroke-linecap="round" {extra}/>')

    def text(self, x, y, t, size, fill=C["ink"], anchor="middle", weight="normal", extra="", bg=False):
        # anchors are given in left-to-right terms; text itself is laid out right-to-left
        rtl_anchor = {"start": "end", "end": "start", "middle": "middle"}[anchor]
        fs = self.k(size) * self.ts
        if bg:
            w = len(t) * fs * 0.56 + 10
            x0 = {"middle": self.X(x) - w / 2, "start": self.X(x) - 5, "end": self.X(x) - w + 5}[anchor]
            self.add(f'<rect x="{x0:.1f}" y="{self.Y(y) - fs * 1.05:.1f}" width="{w:.1f}" height="{fs * 1.45:.1f}" '
                     f'rx="4" fill="#fff" opacity="0.92"/>')
        self.add(f'<text x="{self.X(x):.1f}" y="{self.Y(y):.1f}" font-size="{fs:.1f}" fill="{fill}" direction="rtl" '
                 f'text-anchor="{rtl_anchor}" font-weight="{weight}" {extra}>{bidi(t)}</text>')

    def circle_num(self, x, y, n):
        r = self.k(15)
        self.add(f'<circle cx="{self.X(x):.1f}" cy="{self.Y(y):.1f}" r="{r:.1f}" fill="#fff" '
                 f'stroke="{C["ink"]}" stroke-width="{self.k(2):.1f}"/>')
        self.add(f'<text x="{self.X(x):.1f}" y="{self.Y(y) + r*0.38:.1f}" font-size="{self.k(16):.1f}" '
                 f'text-anchor="middle" font-weight="bold" fill="{C["ink"]}">{n}</text>')

    def leader(self, x1, y1, x2, y2):
        self.line(x1, y1, x2, y2, C["ink"], self.k(1.5))
        self.add(f'<circle cx="{self.X(x1):.1f}" cy="{self.Y(y1):.1f}" r="{self.k(3):.1f}" fill="{C["ink"]}"/>')

    def dim_h(self, x1, x2, y, label, size=15, color=C["ink"], bg=False):
        sw = self.k(1.6) * max(1.0, self.ts * 0.8)
        self.line(x1, y, x2, y, color, sw, f'marker-start="url(#{self.pid}arr)" marker-end="url(#{self.pid}arr)"')
        self.text((x1 + x2) / 2, y + 0.04, label, size, color, weight="bold", bg=bg)

    def svg(self, w, h, extra_defs=""):
        p = self.pid
        defs = f"""<defs>
<pattern id="{p}clay" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="{C['clay']}"/><path d="M2 11 L6 9 M9 4 L13 2" stroke="{C['clay2']}" stroke-width="1.4"/></pattern>
<pattern id="{p}repl" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="{C['repl']}"/><circle cx="3" cy="3" r="1.3" fill="{C['repl2']}"/><circle cx="8" cy="7.5" r="1" fill="{C['repl2']}"/></pattern>
<pattern id="{p}pcc" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="{C['pcc']}"/><path d="M0 8 L8 0" stroke="{C['pcc2']}" stroke-width="0.8"/></pattern>
<pattern id="{p}conc" width="12" height="12" patternUnits="userSpaceOnUse"><rect width="12" height="12" fill="{C['conc']}"/><circle cx="3" cy="4" r="0.9" fill="{C['conc2']}"/><circle cx="9" cy="9" r="1.2" fill="{C['conc2']}"/><path d="M7 2 l2 1 l-2 1 z" fill="{C['conc2']}"/></pattern>
<pattern id="{p}brick" width="24" height="12" patternUnits="userSpaceOnUse"><rect width="24" height="12" fill="{C['brick']}"/><path d="M0 0 H24 M0 6 H24 M6 0 V6 M18 6 V12" stroke="{C['brick2']}" stroke-width="1.2"/></pattern>
<pattern id="{p}fill" width="16" height="16" patternUnits="userSpaceOnUse"><rect width="16" height="16" fill="{C['fill']}"/><circle cx="4" cy="5" r="1.2" fill="{C['fill2']}"/><circle cx="12" cy="12" r="1" fill="{C['fill2']}"/></pattern>
<marker id="{p}arr" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L9 5 L0 9 z" fill="{C['ink']}"/></marker>
{extra_defs}</defs>"""
        return (f'<svg viewBox="0 0 {w:.0f} {h:.0f}" xmlns="http://www.w3.org/2000/svg" '
                f'style="font-family:{FONT}">' + defs + "".join(self.items) + "</svg>")


# geometry (m)
FOOT_TOP, FOOT_BOT, PCC_BOT, REPL_BOT = -1.20, -1.90, -2.00, -2.50
WALL_OUT, PCC_OUT, PL_OUT, MEM_X, PROT_OUT, PIT_X = 0.19, 0.20, 0.235, 0.245, 0.295, 0.90
NECK_L, NECK_R, NECK_TOP = -1.40, -1.10, 0.40


def draw_section(c: Canvas, step: int, hl: set, full=False):
    """Draw the section as it stands after `step` (1..8). hl = element keys to highlight."""
    p = c.pid
    k = c.k
    H = {"stroke": C["hl"], "sw": k(5)}

    def hi(key):
        return key in hl

    # natural clay + replacement
    c.rect(X0, Y0, X1, 0, f"url(#{p}clay)")
    c.rect(X0, REPL_BOT, 0, PCC_BOT, f"url(#{p}repl)", C["ink"], k(1))
    # pit: void before backfill, backfill at step 8
    if step >= 8:
        c.rect(X0, PCC_BOT, PIT_X, 0, f"url(#{p}fill)", H["stroke"] if hi("fill") else "none", H["sw"] if hi("fill") else 0)
        y = PCC_BOT + 0.2
        while y < -0.05:
            c.line(X0, y, PIT_X, y, C["fill2"], k(1.4), 'stroke-dasharray="6 5"')
            y += 0.2
    else:
        c.rect(X0, PCC_BOT, PIT_X, 0, C["void"])
    # pit wall + bottom
    c.path([(PIT_X, 0), (PIT_X, PCC_BOT), (PROT_OUT, PCC_BOT)], C["ink"], k(2.2))
    if hi("pit"):
        c.path([(PIT_X, 0), (PIT_X, PCC_BOT), (PROT_OUT, PCC_BOT)], C["hl"], k(6), extra='opacity="0.85"')
    # ground line
    c.line(PIT_X, 0, X1, 0, "#3b2f26", k(3))
    c.line(X0, 0, PIT_X, 0, "#3b2f26", k(1.5), 'stroke-dasharray="8 6"')

    # blinding (PCC)
    if step >= 2:
        c.rect(X0, PCC_BOT, PCC_OUT, FOOT_BOT, f"url(#{p}pcc)", H["stroke"] if hi("pcc") else C["ink"],
               H["sw"] if hi("pcc") else k(1))
    # footing + bottom mesh + starter bars
    if step >= 3:
        c.rect(X0, FOOT_BOT, 0, FOOT_TOP, f"url(#{p}conc)", H["stroke"] if hi("foot") else C["ink"],
               H["sw"] if hi("foot") else k(1.2))
        yb = FOOT_BOT + 0.06
        c.line(X0, yb, -0.05, yb, C["steel"], k(2.2))
        x = X0 + 0.08
        while x < -0.06:
            c.add(f'<circle cx="{c.X(x):.1f}" cy="{c.Y(yb + 0.015):.1f}" r="{k(3):.1f}" fill="{C["steel"]}"/>')
            x += 0.15
        top = NECK_TOP if step >= 7 else -0.35
        for xs, xe in ((-1.355, -1.65), (-1.145, -0.85)):
            c.path([(xe, yb + 0.01), (xs, yb + 0.01), (xs, top)], C["steel"], k(3))
        ys = FOOT_TOP + 0.05
        while ys < top - 0.03:
            c.line(-1.37, ys, -1.13, ys, C["steel"], k(1.8))
            ys += 0.15
        if step < 7:
            c.text(-1.25, top + 0.06, "أشاير الرقبة", 13, C["steel"], weight="bold")
        if not full:
            c.text(-0.55, -1.60, "القاعدة + KIM", 15, C["ink"], weight="bold")
    # brick wall
    if step >= 4:
        c.rect(0, FOOT_BOT, WALL_OUT, FOOT_TOP, f"url(#{p}brick)", H["stroke"] if hi("wall") else C["ink"],
               H["sw"] if hi("wall") else k(1))
    # plaster (down over the blinding edge, cap on wall top)
    if step >= 5:
        pts = [(WALL_OUT, FOOT_TOP + 0.012), (PL_OUT, FOOT_TOP + 0.012), (PL_OUT, PCC_BOT),
               (PCC_OUT, PCC_BOT), (PCC_OUT, FOOT_BOT), (WALL_OUT, FOOT_BOT)]
        c.path(pts + [pts[0]], H["stroke"] if hi("plaster") else C["ink"], H["sw"] if hi("plaster") else k(0.8),
               fill=C["plaster"])
        c.rect(0, FOOT_TOP, PL_OUT, FOOT_TOP + 0.012, C["plaster"], C["ink"], k(0.6))
    # membrane on footing side
    if step >= 6:
        pts = [(MEM_X, PCC_BOT), (MEM_X, FOOT_TOP + 0.022), (-0.30, FOOT_TOP + 0.022)]
        if hi("membrane"):
            c.path(pts, C["hl"], k(13), extra='opacity="0.55"')
        c.path(pts, C["membrane"], k(6))
    # neck + its waterproofing
    if step >= 7:
        c.rect(NECK_L, FOOT_TOP, NECK_R, NECK_TOP, f"url(#{p}conc)", H["stroke"] if hi("neck") else C["ink"],
               H["sw"] if hi("neck") else k(1.2))
        ys = FOOT_TOP + 0.05
        for xs in (-1.355, -1.145):
            c.line(xs, FOOT_TOP, xs, NECK_TOP, C["steel"], k(3))
        while ys < NECK_TOP - 0.03:
            c.line(-1.37, ys, -1.13, ys, C["steel"], k(1.8))
            ys += 0.15
        # zig-zag break at neck top
        c.path([(NECK_L - 0.03, NECK_TOP), (-1.30, NECK_TOP + 0.05), (-1.20, NECK_TOP - 0.05), (NECK_R + 0.03, NECK_TOP)],
               C["ink"], k(1.6))
        band = [[(NECK_R + 0.01, FOOT_TOP - 0.0), (NECK_R + 0.01, -0.70)], [(NECK_R, FOOT_TOP + 0.012), (-0.88, FOOT_TOP + 0.012)],
                [(NECK_L - 0.01, FOOT_TOP), (NECK_L - 0.01, -0.70)], [(NECK_L, FOOT_TOP + 0.012), (-1.62, FOOT_TOP + 0.012)]]
        for seg in band:
            if hi("band"):
                c.path(seg, C["hl"], k(13), extra='opacity="0.55"')
            c.path(seg, C["membrane"], k(6))
        for xb in (NECK_R + 0.028, NECK_L - 0.028):
            if hi("bitumen"):
                c.path([(xb, -0.85), (xb, 0.0)], C["hl"], k(12), extra='opacity="0.45"')
            c.path([(xb, -0.85), (xb, 0.0)], C["bitumen"], k(5), extra=f'stroke-dasharray="{k(10):.1f} {k(5):.1f}"')
    # protection
    if step >= 8:
        c.rect(MEM_X + 0.017, PCC_BOT, PROT_OUT, FOOT_TOP + 0.035, C["prot"], H["stroke"] if hi("prot") else C["ink"],
               H["sw"] if hi("prot") else k(0.8))
        c.rect(-0.30, FOOT_TOP + 0.035, PROT_OUT, FOOT_TOP + 0.06, C["prot"], H["stroke"] if hi("prot") else C["ink"],
               H["sw"] if hi("prot") else k(0.8))

    # break line on the left (section continues inside the footing)
    zz = [(X0 + 0.03, REPL_BOT - 0.05)]
    y = REPL_BOT
    flip = 1
    while y < FOOT_TOP + 0.05:
        zz.append((X0 + 0.03 + 0.035 * flip, y))
        flip *= -1
        y += 0.09
    c.path(zz, C["ink"], k(1.6))

    # "do not dig below" red line
    c.line(PROT_OUT, PCC_BOT - 0.012, PIT_X + 0.02, PCC_BOT - 0.012, C["red"], k(3), f'stroke-dasharray="{k(9):.1f} {k(6):.1f}"')


def main_figure():
    s = 250
    c = Canvas(s, left=110, top=24, pid="m")
    draw_section(c, 8, set(), full=True)
    # level axis
    xa = X0
    for lv, lab in ((0.0, "±0.00"), (FOOT_TOP, "−1.20"), (FOOT_BOT, "−1.90"), (PCC_BOT, "−2.00"), (REPL_BOT, "−2.50")):
        c.line(xa - 0.12, lv, xa, lv, C["ink"], c.k(1.6))
        c.text(xa - 0.14, lv - 0.018, lab, 17, C["ink"], anchor="end", weight="bold")
    c.text(xa - 0.14, 0.07, "منسوب الأرض", 13, "#52606d", anchor="end")
    c.text(xa - 0.14, FOOT_TOP + 0.07, "سطح القاعدة", 13, "#52606d", anchor="end")
    c.text(xa - 0.14, PCC_BOT - 0.09, "سطح الإحلال", 13, "#52606d", anchor="end")
    # labels on big areas
    c.text(-0.95, -2.29, "الإحلال 50 سم (مدموك ومختبر)", 15, "#5b4a1f", weight="bold")
    c.text(-0.62, -1.62, "القاعدة 0.70 م + KIM", 17, C["ink"], weight="bold")
    c.text(1.25, -0.55, "طين أسود طبيعي", 15, "#f3e9dc", weight="bold")
    c.text(1.25, -2.60, "طين طبيعي", 14, "#f3e9dc")
    c.text(0.38, -0.55, "ردم غير", 14, "#5b4a1f", weight="bold")
    c.text(0.38, -0.65, "انتفاخي", 14, "#5b4a1f", weight="bold")
    c.text(-1.25, 0.47, "الرقبة تستمر حتى البلاطة المعلقة", 14, "#52606d")
    # numbered call-outs
    nums = [
        (1, -1.75, -2.30, None),
        (2, 0.52, -2.33, (0.10, -1.955)),
        (3, -1.75, -1.62, None),
        (4, 0.095, -1.55, None),
        (5, 0.62, -1.52, (0.226, -1.52)),
        (6, 0.62, -1.32, (MEM_X, -1.32)),
        (7, -1.25, -0.25, None),
        (8, -0.72, -0.86, (NECK_R + 0.01, -0.90)),
        (9, -0.72, -0.40, (NECK_R + 0.028, -0.40)),
        (10, 0.62, -1.72, (0.28, -1.72)),
        (11, 0.62, -1.05, None),
        (12, 1.08, 0.24, None),
        (13, 1.25, -1.40, None),
    ]
    for n, x, y, tgt in nums:
        if tgt:
            c.leader(tgt[0], tgt[1], x, y)
        c.circle_num(x, y, n)
    # dimensions
    for xx in (0.0, PCC_OUT, PROT_OUT, PIT_X):
        c.line(xx, PCC_BOT - 0.02, xx, -2.78, "#f3e9dc", c.k(1.2), 'stroke-dasharray="4 4"')
    c.dim_h(0.0, PCC_OUT, -2.72, "20 سم", 13, bg=True)
    c.dim_h(PROT_OUT, PIT_X, -2.72, "≈ 60 سم", 14, bg=True)
    c.dim_h(-0.30, 0.0, -1.02, "ثنية 30 سم", 13)
    c.dim_h(PROT_OUT, PIT_X, 0.22, "مسافة العمل ≈ 60 سم", 14)
    c.text(0.60, -1.95, "لا حفر تحت −2.00", 14, C["red"], weight="bold", bg=True)
    # neck band height
    c.line(-0.98, FOOT_TOP, -0.98, -0.70, C["ink"], c.k(1.4),
           'marker-start="url(#marr)" marker-end="url(#marr)"')
    c.text(-0.93, -0.98, "50", 13, C["ink"], anchor="start", weight="bold")
    w = c.X(X1) + 10
    h = c.Y(Y0) + 10
    return c.svg(w, h)


def plan_figure():
    s = 80
    half = {"foot": 1.40, "pcc": 1.60, "layers": 1.70, "pit": 2.30}
    W = 2 * half["pit"] * s + 70
    Hh = 2 * half["pit"] * s + 130
    cx, cy = W / 2, 62 + half["pit"] * s
    out = [f'<svg viewBox="0 0 {W:.0f} {Hh:.0f}" xmlns="http://www.w3.org/2000/svg" style="font-family:{FONT}">',
           f'<defs><marker id="parr" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L9 5 L0 9 z" fill="{C["ink"]}"/></marker>'
           f'<marker id="parrw" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L9 5 L0 9 z" fill="#fff"/></marker>'
           f'<pattern id="pclay" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="{C["clay"]}"/><path d="M2 11 L6 9 M9 4 L13 2" stroke="{C["clay2"]}" stroke-width="1.4"/></pattern>'
           f'<pattern id="pbrick" width="24" height="12" patternUnits="userSpaceOnUse"><rect width="24" height="12" fill="{C["brick"]}"/><path d="M0 0 H24 M0 6 H24 M6 0 V6 M18 6 V12" stroke="{C["brick2"]}" stroke-width="1.2"/></pattern></defs>']

    def sq(hw, fill, stroke="none", sw=0, extra=""):
        out.append(f'<rect x="{cx-hw*s:.1f}" y="{cy-hw*s:.1f}" width="{2*hw*s:.1f}" height="{2*hw*s:.1f}" '
                   f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')

    def txt(x, y, t, size=15, fill=C["ink"], weight="bold"):
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="middle" direction="rtl" '
                   f'font-weight="{weight}" fill="{fill}">{bidi(t)}</text>')

    out.append(f'<rect x="0" y="0" width="{W:.0f}" height="{Hh:.0f}" fill="url(#pclay)"/>')
    sq(half["pit"], C["void"], "#3b2f26", 3, 'stroke-dasharray="12 7"')
    sq(half["layers"], C["prot"])
    sq(half["layers"] - 0.05, C["membrane"])
    sq(half["pcc"], "url(#pbrick)")
    sq(half["foot"], C["conc"], C["ink"], 1.5)
    out.append(f'<rect x="{cx-0.15*s:.1f}" y="{cy-0.30*s:.1f}" width="{0.30*s:.1f}" height="{0.60*s:.1f}" fill="#7d8a94" stroke="{C["ink"]}"/>')
    txt(cx, cy + 0.62 * s, "القاعدة F3", 16)
    txt(cx, cy + 0.62 * s + 22, "2.80 × 2.80 م", 15)

    def dim(x1, y1, x2, y2, lab, dy=-8, color=C["ink"], marker="parr"):
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="1.8" '
                   f'marker-start="url(#{marker})" marker-end="url(#{marker})"/>')
        txt((x1 + x2) / 2, (y1 + y2) / 2 + dy, lab, 15, color)

    yb = cy + half["pit"] * s + 32
    dim(cx - half["pit"] * s, yb, cx + half["pit"] * s, yb, "عرض الحفرة ≈ 4.60 م", dy=-9, color="#fff", marker="parrw")
    yf = cy - half["foot"] * s + 30
    dim(cx - half["foot"] * s, yf, cx + half["foot"] * s, yf, "2.80", dy=-8)
    yr = cy - 0.75 * s
    dim(cx + half["foot"] * s, yr, cx + half["pit"] * s, yr, "0.90", dy=-10)
    dim(cx - half["pit"] * s, yr, cx - half["foot"] * s, yr, "0.90", dy=-10)
    txt(cx, 38, "حد الحفرة (الخط المتقطع)", 15, "#fff")
    out.append("</svg>")
    return "".join(out)


STEPS = [
    (1, "تجهيز الحفرة", {"pit"},
     "مسافة حوالي <b>80–90 سم</b> من حافة القاعدة إلى جدار الحفرة (20 للبروز + 10 للطبقات + 60 للعامل). "
     "التوسيع <b>جانبي فقط</b>، ولا حفر تحت <b>−2.00</b>. فحص سطح الإحلال، وإعادة الاختبار إن تخلخل أو تبلل، وسحب أي ماء."),
    (2, "الخرسانة العادية (النظافة)", {"pcc"},
     "سماكة <b>10 سم</b> على سطح الإحلال، تبرز <b>20 سم</b> خارج حافة القاعدة من كل جانب، بحواف قالب مستقيمة. "
     "حوالي <b>25 م³</b> لكل القواعد مع البروز."),
    (3, "التسليح وصب القاعدة مع KIM", {"foot"},
     "استلام الحديد والأشاير، وغطاء الرقبة <b>40–50 مم</b>. صب القاعدة بسماكتها المعتمدة مع KIM: "
     "<b>3 أكياس لكل خلاطة 8 م³</b> وخلط 8 دقائق على الأقل. سطح خشن تحت الرقبة، ومعالجة رطبة <b>7 أيام</b>."),
    (4, "جدار الطوب", {"wall"},
     "بعد فك القالب: جدار طوب <b>18 سم</b> يقف على بروز الخرسانة العادية، <b>ملاصق لوجه القاعدة</b> بمونة ممتلئة، "
     "حتى منسوب سطح القاعدة. دوره حمل العزل فقط."),
    (5, "البياض", {"plaster"},
     "بياض بمونة فيها <b>SBR100</b> على الوجه الخارجي ورأس الجدار، و<b>ينزل على وجه الخرسانة العادية حتى أسفلها</b>. "
     "زوايا مقوسة في الأركان. يُترك حتى <b>يجف تمامًا</b>."),
    (6, "البرايمر والممبرين", {"membrane"},
     "برايمر <b>D41</b>، ثم لحام الممبرين بالشعلة: من <b>أسفل الخرسانة العادية</b> صعودًا، <b>فوق رأس الجدار</b>، "
     "ثم <b>ثنية 30 سم</b> على سطح القاعدة. تراكب 10 سم، وشرائح تقوية في الأركان، وفحص كل اللحامات."),
    (7, "الرقبة وعزلها", {"neck", "band", "bitumen"},
     "صب الرقبة بـKIM (قبل الخطوة 4 أو بعدها). <b>شريط ممبرين 50 سم</b> أسفل الرقبة يغطي فاصل الصب، ثم "
     "<b>دهان بيتوميني طبقتان</b> حتى سطح الأرض بتداخل 10–15 سم."),
    (8, "الاستلام والحماية والردم", {"prot", "fill"},
     "استلام العزل <b>كتابيًا</b>، ثم حماية (جيوتكستايل 300 جم أو فلين)، ثم <b>ردم غير انتفاخي</b> بطبقات 20 سم "
     "مدموكة ومختبرة. <b>لا طين أسود في الردم</b>. لاحقًا: رصيف محيطي غير منفذ بميل للخارج."),
]


def step_svg(step, hl):
    s = 120
    c = Canvas(s, left=10, top=6, pid=f"s{step}", ts=2.0, y1=0.55)
    draw_section(c, step, hl)
    if step == 1:
        c.dim_h(PROT_OUT, PIT_X, 0.22, "60 سم", 13)
        c.text(0.58, -1.90, "لا حفر تحت −2.00", 11, C["red"], weight="bold", bg=True)
        c.text(-0.95, -2.32, "الإحلال (موجود)", 13, "#5b4a1f", weight="bold")
        c.text(-0.50, -0.95, "حفرة مفتوحة", 13, "#52606d", weight="bold")
    if step == 2:
        c.dim_h(0.0, PCC_OUT, -2.33, "20 سم", 11, bg=True)
    if step == 4:
        c.text(0.10, -1.03, "18 سم", 13, C["ink"], weight="bold")
    if step == 5:
        c.text(0.60, -1.45, "بياض", 13, C["ink"], weight="bold")
    if step == 6:
        c.dim_h(-0.30, 0.0, -0.98, "30 سم", 12)
    if step == 7:
        c.text(-0.98, -0.88, "شريط 50 سم", 12, C["membrane"], anchor="start", weight="bold")
        c.text(-0.98, -0.30, "دهان بيتوميني", 12, C["bitumen"], anchor="start", weight="bold")
    if step == 8:
        c.text(0.40, -0.60, "ردم", 13, "#5b4a1f", weight="bold")
        c.text(0.60, -1.55, "حماية", 12, "#2f5d1e", weight="bold", bg=True)
    w = c.X(X1) + 10
    h = c.Y(Y0) + 8
    return c.svg(w, h)


LEGEND = [
    (C["repl"], "الإحلال", "50 سم مواد مختارة مدموكة ومختبرة، بمقاس القاعدة. موجود ولا يُمس."),
    (C["pcc"], "الخرسانة العادية (النظافة)", "10 سم، تبرز 20 سم خارج القاعدة بحواف قالب، ليقف عليها جدار الطوب."),
    (C["conc"], "القاعدة", "خرسانة C30 بسماكة 0.70 م (أو حسب اعتماد المصممة) + KIM بجرعة 3 كجم/م³."),
    (C["brick"], "جدار طوب 18 سم", "ملاصق لوجه القاعدة بمونة ممتلئة، بارتفاع القاعدة. دوره حمل العزل."),
    (C["plaster"], "بياض SBR100", "على وجه الجدار ورأسه، وينزل على وجه الخرسانة العادية حتى أسفلها، بزوايا مقوسة."),
    (C["membrane"], "الممبرين 4 مم (APP)", "بعد برايمر D41: من أسفل الخرسانة العادية، فوق رأس الجدار، وثنية 30 سم على سطح القاعدة."),
    (C["conc"], "الرقبة", "خرسانة + KIM، وغطاء الحديد 40–50 مم (قرار المصممة)."),
    (C["membrane"], "شريط الرقبة 50 سم", "ممبرين يغطي فاصل الصب بين القاعدة والرقبة، مع قاعدة على سطح القاعدة."),
    (C["bitumen"], "دهان بيتوميني", "طبقتان فوق الشريط بتداخل 10–15 سم، حتى سطح الأرض."),
    (C["prot"], "الحماية", "جيوتكستايل 300 جم/م² أو ألواح فلين، حتى لا يتمزق الممبرين أثناء الردم."),
    (C["fill"], "الردم", "مادة غير انتفاخية، طبقات 20 سم مرشوشة ومدموكة، واختبار كثافة لكل طبقتين."),
    (C["void"], "مسافة العمل", "حوالي 60 سم خارج الحماية. توسيع الحفرة جانبي فقط."),
    (C["clay"], "الطين الطبيعي", "لا يُحفر تحت −2.00 ولا تحت القاعدة أو بروزها، ولا يُكشف جانب الإحلال."),
]

RULES = [
    "لا حفر تحت منسوب <b>−2.00</b>، ولا تحت القاعدة أو بروز الخرسانة العادية.",
    "<b>لا ردم قبل استلام العزل كتابيًا.</b> الردم المبكر يعني إعادة الحفر.",
    "الطين الأسود المحفور <b>يخرج من الموقع</b>، ولا يعود في الردم.",
    "لا ماء في الحفرة: يُسحب فورًا، ولا يُترك الطين مكشوفًا طويلًا.",
    "الممبرين لا يُلحم على سطح رطب أو مغبر، ولا قبل جفاف البياض.",
    "العزل يحمي الخرسانة والحديد. أما الانتفاخ فيُعالج بالإحلال وإبعاد الماء عن المبنى.",
]

CSS = f"""
body{{margin:0;background:#fff;font-family:{FONT};color:{C['ink']}}}
.page{{width:1080px;padding:26px 30px 30px;box-sizing:border-box;direction:rtl}}
h1{{font-size:30px;margin:0 0 4px;line-height:1.5}}
.sub{{font-size:17px;color:#52606d;margin:0 0 14px;line-height:1.7}}
svg{{direction:ltr;display:block;width:100%;height:auto}}
.legend{{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:repeat(7,auto);grid-auto-flow:column;gap:8px 22px;margin-top:14px}}
.li{{display:flex;gap:10px;align-items:flex-start;font-size:15px;line-height:1.65}}
.num{{flex:0 0 30px;height:30px;border-radius:50%;border:2px solid {C['ink']};display:flex;align-items:center;justify-content:center;font-weight:700;font-size:15px}}
.sw{{flex:0 0 18px;height:18px;border:1px solid #333;margin-top:6px}}
.li b{{font-size:15.5px}}
.note{{font-size:14px;color:#52606d;margin-top:12px;line-height:1.7}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
.card{{border:1px solid #d5dbe0;border-radius:10px;padding:10px 12px 12px;background:#fbfcfd}}
.card h3{{margin:0 0 6px;font-size:19px;display:flex;gap:10px;align-items:center}}
.badge{{background:{C['hl']};color:#fff;border-radius:50%;width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;font-size:17px}}
.card p{{margin:8px 0 0;font-size:15px;line-height:1.75}}
.rules{{margin-top:16px;border:2px solid {C['red']};border-radius:10px;padding:12px 16px;background:#fff6f5}}
.rules h3{{margin:0 0 6px;font-size:20px;color:{C['red']}}}
.rules li{{font-size:16px;line-height:1.85}}
.two{{display:grid;grid-template-columns:1.05fr 0.95fr;gap:22px;align-items:start}}
"""


def build():
    legend = "".join(
        f'<div class="li"><div class="num">{i+1}</div><div class="sw" style="background:{col}"></div>'
        f'<div><b>{t}:</b> {hbidi(d)}</div></div>' for i, (col, t, d) in enumerate(LEGEND))
    fig1 = f"""<section class="page" id="fig1">
<h1>عزل القواعد: القطاع المشروح</h1>
<p class="sub">قطاع رأسي عند حافة قاعدة، بعد اكتمال كل الخطوات. المناسيب من سطح الأرض الطبيعية حسب المنفذ في الموقع (حفر 2.5 م منها 0.5 إحلال). الطبقات الرقيقة مكبّرة للتوضيح.</p>
{main_figure()}
<div class="legend">{legend}</div>
<p class="note">ملاحظة: قطاع جزئي، والقاعدة تستمر إلى اليسار (خط الكسر). السماكة 0.70 م حسب تعديل المصممة لـF1، وتُعتمد كتابيًا لبقية القواعد.</p>
</section>"""
    rules = "".join(f"<li>{hbidi(r)}</li>" for r in RULES)
    fig2 = f"""<section class="page" id="fig2">
<h1>كم نحفر حول القاعدة؟</h1>
<p class="sub">مسقط أفقي للحفرة حول قاعدة F3 (2.80 م) مثالًا. الحفر <b>جانبي فقط</b> حتى منسوب <bdi dir="ltr">−2.00</bdi>، ليتسع للجدار والعزل ومكان العامل.</p>
<div class="two">
<div>{plan_figure()}</div>
<div>
<div class="card"><h3>القاعدة العامة</h3><p>عرض الحفرة = عرض القاعدة + <b>1.80 م</b> تقريبًا (0.90 من كل جانب).<br>F1: 3.70 ← حوالي <b>5.50 م</b><br>F2: 3.30 ← حوالي <b>5.10 م</b><br>F3: 2.80 ← حوالي <b>4.60 م</b><br>F4: 2.40 ← حوالي <b>4.20 م</b><br>F8: 7.30×7.20 ← حوالي <b>9.1×9.0 م</b></p>
<p>القواعد المتقاربة قد تتصل حفرها. لا مشكلة في ذلك ما دام الحفر لا ينزل تحت <bdi dir="ltr">−2.00</bdi>.</p></div>
<div class="rules"><h3>قواعد لا تُكسر</h3><ul>{rules}</ul></div>
</div></div>
</section>"""
    cards = []
    for n, title, hl, desc in STEPS:
        cards.append(f'<div class="card"><h3><span class="badge">{n}</span>{title}</h3>{step_svg(n, hl)}<p>{hbidi(desc)}</p></div>')
    fig3 = f"""<section class="page" id="fig3">
<h1>خطوات التنفيذ (1 – 4)</h1>
<p class="sub">الجزء المضاف في كل خطوة محدد باللون البرتقالي.</p>
<div class="grid">{''.join(cards[:4])}</div></section>"""
    fig4 = f"""<section class="page" id="fig4">
<h1>خطوات التنفيذ (5 – 8)</h1>
<p class="sub">الجزء المضاف في كل خطوة محدد باللون البرتقالي.</p>
<div class="grid">{''.join(cards[4:])}</div></section>"""
    html = f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>عزل القواعد خطوة بخطوة</title>
<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@400;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>{fig1}{fig2}{fig3}{fig4}</body></html>"""
    OUT.write_text(html, encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    build()
