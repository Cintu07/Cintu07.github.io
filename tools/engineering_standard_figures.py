"""draws every figure and meme in the engineering standard post, in the blog's own type.

    <python with playwright> tools/engineering_standard_figures.py

each figure is an svg or a photo laid out in html, rendered at 2x by chromium and saved as png and
webp in assets/img/engineering-standard/. diagrams sit on the sheet colour so the site's night mode
can invert them. files named photo-* or meme-* are photographs or memes and are never inverted.
"""

import math
import random
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "assets" / "img" / "engineering-standard"
FONTS = (ROOT / "assets" / "fonts").as_uri() + "/"
SRC = ROOT / "tools" / "engineering-standard-photos"   # photos the memes are made from

INK, SOFT, FAINT = "#23211d", "#4b4740", "#7c766a"
RED, GREEN, ORANGE, TEAL = "#a3392a", "#4d7638", "#a8571e", "#2f6f69"
SHEET, PAPER, RULE = "#f6f2e7", "#ede7d8", "#dcd4c3"
TT, SERIF = "CMU Typewriter", "CMU Serif"

figures = {}   # name -> (width, height, inner html)


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">'
            f'<path d="M0 0 L10 5 L0 10 z" fill="{INK}"/></marker>'
            f'<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">'
            f'<path d="M0 0 L10 5 L0 10 z" fill="{RED}"/></marker>'
            f'<pattern id="hatch" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<line x1="0" y1="0" x2="0" y2="10" stroke="{FAINT}" stroke-width="2"/></pattern>'
            f'<pattern id="hatchr" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<line x1="0" y1="0" x2="0" y2="10" stroke="{RED}" stroke-width="2.5"/></pattern></defs>'
            f'<rect width="{w}" height="{h}" fill="{SHEET}"/>{body}</svg>')


def t(x, y, s, size=22, fam=TT, fill=INK, anchor="start", weight=400, italic=False, extra=""):
    style = "font-style:italic;" if italic else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}" style="{style}" {extra}>{s}</text>')


def lines(x, y, rows, size=20, gap=None, **kw):
    gap = gap or size * 1.3
    return "".join(t(x, y + i * gap, r, size, **kw) for i, r in enumerate(rows))


def box(x, y, w, h, fill=PAPER, stroke=INK, sw=2, rx=6, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'


def arrow(x1, y1, x2, y2, col=INK, sw=2, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = "arr" if col == RED else "ar"
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{sw}" marker-end="url(#{m})"{d}/>'


# 1. purpose, mechanism, evidence ------------------------------------------------------------
def three_things():
    w, h = 1000, 640
    P, M, E = (500, 130), (215, 470), (785, 470)
    b = f'<polygon points="{P[0]},{P[1]} {M[0]},{M[1]} {E[0]},{E[1]}" fill="none" stroke="{INK}" stroke-width="2.5"/>'
    for (x, y), name in ((P, "purpose"), (M, "mechanism"), (E, "evidence")):
        b += f'<circle cx="{x}" cy="{y}" r="92" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>'
        b += t(x, y + 9, name, 27, anchor="middle", weight=700)
    b += t(500, 375, "engineering", 32, SERIF, anchor="middle", italic=True)
    b += t(500, 405, "is all three at once", 20, SERIF, FAINT, anchor="middle", italic=True)
    # each side is the pair you get when the opposite corner is missing
    b += t(500, 600, "without purpose", 21, fill=RED, anchor="middle", weight=700)
    b += t(500, 626, "beautiful machinery for the wrong problem", 20, SERIF, SOFT, anchor="middle", italic=True)
    b += t(205, 250, "without evidence", 21, fill=RED, anchor="middle", weight=700)
    b += lines(205, 278, ["a very confident engineer", "with an unhelpful opinion"], 20, fam=SERIF, fill=SOFT, anchor="middle", italic=True)
    b += t(795, 250, "without mechanism", 21, fill=RED, anchor="middle", weight=700)
    b += lines(795, 278, ["a specification", "nobody can build"], 20, fam=SERIF, fill=SOFT, anchor="middle", italic=True)
    return w, h, svg(w, h, b)


# 2. three kinds of constraint ---------------------------------------------------------------
def constraints():
    w, h = 1000, 560
    cols = [
        ("physical", TEAL, "the machine", ["light covers about 30 cm", "in a nanosecond", "memory bandwidth, energy"], "no. work around it"),
        ("required", GREEN, "the problem and the people", ["correctness, cost,", "accessibility,", "real compatibility"], "only with the people who need it"),
        ("inherited", ORANGE, "earlier software choices", ["frameworks, protocols, apis,", "two digit years, the 80", "column punched card"], "yes, once you know what it protects"),
    ]
    b = ""
    cw = 300
    for i, (name, col, src, ex, change) in enumerate(cols):
        x = 30 + i * (cw + 20)
        b += box(x, 30, cw, 500, PAPER, RULE, 2, 8)
        b += f'<rect x="{x}" y="30" width="{cw}" height="10" rx="4" fill="{col}"/>'
        b += t(x + 22, 88, name, 30, fill=col, weight=700)
        b += t(x + 22, 140, "comes from", 17, fill=FAINT)
        b += t(x + 22, 170, src, 21, SERIF)
        b += t(x + 22, 230, "for example", 17, fill=FAINT)
        b += lines(x + 22, 260, ex, 21, fam=SERIF)
        b += f'<line x1="{x + 22}" y1="380" x2="{x + cw - 22}" y2="380" stroke="{RULE}" stroke-width="2"/>'
        b += t(x + 22, 420, "can you change it?", 17, fill=FAINT)
        words, rows, cur = change.split(), [], ""
        for wd in words:
            if len(cur) + len(wd) > 22:
                rows.append(cur.strip()); cur = ""
            cur += wd + " "
        rows.append(cur.strip())
        b += lines(x + 22, 452, rows, 22, fam=SERIF, weight=700, fill=INK)
    return w, h, svg(w, h, b)


# 3. a lookup you never needed ---------------------------------------------------------------
def lookup():
    w, h = 1000, 640
    b = ""
    left = [('"player_729"', "", False), ("parse the string", "", True), ("hash it", "", True),
            ("probe the name table", "", True), ("compare strings", "", True), ("check permission", "", False),
            ("update friends", "", False)]
    right = [("slot 17", "", False), ("sessions[17]", "", False), ("is the slot still current?", "", False),
             ("check permission", "", False), ("update friends", "", False)]
    bw, bh, gap = 360, 50, 24
    for col, (title, sub, steps, x0) in enumerate((("send a name", "what the old api asks for", left, 190),
                                                    ("send a slot", "what the server already knows", right, 610))):
        b += t(x0, 50, title, 28, weight=700)
        b += t(x0, 80, sub, 19, SERIF, FAINT, italic=True)
        n = len(steps)
        for i, (label, tag, extra) in enumerate(steps):
            # line both columns up at the bottom, so the shared steps sit level
            y = 110 + (7 - n + i) * (bh + gap)
            stroke, fill, colr = (RED, "#f3e3dc", RED) if extra else (INK, PAPER, INK)
            b += box(x0, y, bw, bh, fill, stroke, 2.2)
            b += t(x0 + bw / 2, y + 33, label, 21, fill=colr, anchor="middle")
            if tag:
                b += t(x0 - 12 if col else x0 + bw + 14, y + 32, tag, 16, SERIF, FAINT, anchor="end" if col else "start", italic=True)
            if i < n - 1:
                b += arrow(x0 + bw / 2, y + bh, x0 + bw / 2, y + bh + gap - 2)
    # bracket the work the click never needed
    y0, y1 = 110 + 1 * (bh + gap), 110 + 4 * (bh + gap) + bh
    b += f'<path d="M 176 {y0} h -14 V {y1} h 14" fill="none" stroke="{RED}" stroke-width="2.2"/>'
    b += lines(150, (y0 + y1) / 2 - 12, ["work the click", "never needed"], 19, fam=SERIF, fill=RED, italic=True, anchor="end")
    return w, h, svg(w, h, b)


# 4. the roofline ----------------------------------------------------------------------------
def roofline():
    w, h = 1000, 620
    X0, X1, Y0, Y1 = 120, 950, 520, 60
    lo2, hi2 = -4, 12            # 1/16 to 4096 flop per byte
    ylo, yhi = 1, math.log10(300000)

    def X(ai):
        return X0 + (math.log2(ai) - lo2) / (hi2 - lo2) * (X1 - X0)

    def Y(g):
        return Y0 - (math.log10(g) - ylo) / (yhi - ylo) * (Y0 - Y1)

    b = ""
    b += f'<rect x="{X0}" y="{Y1}" width="{X(250) - X0}" height="{Y0 - Y1}" fill="{PAPER}"/>'
    b += t(X0 + 16, Y0 - 16, "memory bound", 19, fill=FAINT)
    b += t(X1 - 12, Y0 - 16, "compute bound", 19, fill=FAINT, anchor="end")
    for k in range(lo2, hi2 + 1, 2):
        ai = 2 ** k
        b += f'<line x1="{X(ai):.1f}" y1="{Y0}" x2="{X(ai):.1f}" y2="{Y0 + 8}" stroke="{INK}" stroke-width="2"/>'
        lab = f"1/{2 ** -k}" if k < 0 else str(ai)
        b += t(X(ai), Y0 + 32, lab, 18, anchor="middle", fill=SOFT)
    for g, lab in ((10, "10 g"), (100, "100 g"), (1000, "1 t"), (10000, "10 t"), (100000, "100 t")):
        b += f'<line x1="{X0 - 8}" y1="{Y(g):.1f}" x2="{X0}" y2="{Y(g):.1f}" stroke="{INK}" stroke-width="2"/>'
        b += t(X0 - 14, Y(g) + 6, lab, 18, anchor="end", fill=SOFT)
    b += f'<path d="M{X0} {Y1} V{Y0} H{X1}" fill="none" stroke="{INK}" stroke-width="2"/>'
    b += t((X0 + X1) / 2, Y0 + 70, "arithmetic intensity, flop per byte read (log scale)", 19, SERIF, SOFT, anchor="middle", italic=True)
    b += t(32, (Y0 + Y1) / 2, "flop/s (log)", 19, SERIF, SOFT, anchor="middle", italic=True,
           extra=f'transform="rotate(-90 32 {(Y0 + Y1) / 2})"')
    # the roof: bandwidth slope, then the compute ceiling
    b += f'<polyline points="{X(1 / 16):.1f},{Y(400 / 16):.1f} {X(250):.1f},{Y(100000):.1f} {X1},{Y(100000):.1f}" fill="none" stroke="{INK}" stroke-width="4"/>'
    b += t(X1 - 6, Y(100000) - 14, "100 tflop/s of arithmetic", 20, weight=700, anchor="end")
    b += t(X(6), Y(400 * 6) - 26, "400 gb/s × flop per byte", 20, weight=700, extra=f'transform="rotate(-27.5 {X(6):.1f} {Y(400 * 6) - 26:.1f})"')
    b += f'<line x1="{X(250):.1f}" y1="{Y(100000):.1f}" x2="{X(250):.1f}" y2="{Y0}" stroke="{FAINT}" stroke-width="1.5" stroke-dasharray="5 5"/>'
    b += t(X(250) - 10, Y0 - 50, "ridge, 250 flop/byte", 17, fill=FAINT, anchor="end")
    # the example workload, one flop per four bytes
    px, py = X(0.25), Y(100)
    b += f'<line x1="{px:.1f}" y1="{py - 14:.1f}" x2="{px:.1f}" y2="{Y(100000) + 6:.1f}" stroke="{RED}" stroke-width="2" stroke-dasharray="6 5" marker-end="url(#arr)"/>'
    b += lines(px + 14, Y(3000), ["1000x of arithmetic", "it can never reach"], 19, fam=SERIF, fill=RED, italic=True)
    b += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="10" fill="{RED}"/>'
    b += lines(px + 18, py + 36, ["1 flop per 4 bytes", "100 gflop/s, 0.1% of peak"], 19, fill=RED, weight=700)
    return w, h, svg(w, h, b)


# 5. attention, materialized and tiled ---------------------------------------------------------
def flashattention():
    w, h = 1000, 600
    b = ""
    for i, (title, x0) in enumerate((("standard attention", 30), ("flashattention", 520))):
        b += t(x0 + 225, 40, title, 26, weight=700, anchor="middle")
        b += box(x0, 70, 450, 120, "#e4ecdf" if i else PAPER, INK, 2, 8)
        b += t(x0 + 16, 98, "on chip sram, small and fast", 17, fill=SOFT)
        b += box(x0, 300, 450, 270, PAPER, INK, 2, 8)
        b += t(x0 + 16, 556, "gpu main memory (hbm), big and slow", 17, fill=SOFT)
        for k, lab in enumerate(("q", "k", "v")):
            b += box(x0 + 20 + k * 50, 350, 40, 100, SHEET, INK, 1.8, 3)
            b += t(x0 + 40 + k * 50, 408, lab, 22, anchor="middle", weight=700)
        ox = x0 + 20 if i == 0 else x0 + 170
        b += box(ox, 470, 140, 40, SHEET, INK, 1.8, 3)
        b += t(ox + 70, 497, "o (out)", 20, anchor="middle")
    # left: the n by n scores go out to hbm and come back, twice
    x0 = 30
    for k, (lab, sub) in enumerate((("s = qkᵀ", "n × n"), ("p = softmax(s)", "n × n"))):
        bx = x0 + 190 + k * 128
        b += f'<rect x="{bx}" y="350" width="112" height="112" fill="url(#hatchr)" stroke="{RED}" stroke-width="2.5"/>'
        b += f'<rect x="{bx + 6}" y="388" width="100" height="40" fill="{SHEET}"/>'
        b += t(bx + 56, 405, lab, 15, anchor="middle", fill=RED, weight=700)
        b += t(bx + 56, 423, sub, 15, anchor="middle", fill=RED)
    b += t(x0 + 256, 132, "1. compute s, write it out", 18, anchor="middle")
    b += t(x0 + 256, 156, "2. read s, softmax, write p", 18, anchor="middle")
    b += t(x0 + 256, 180, "3. read p and v, write o", 18, anchor="middle")
    for k in range(3):
        xx = x0 + 205 + k * 62
        b += f'<line x1="{xx}" y1="295" x2="{xx}" y2="196" stroke="{RED}" stroke-width="2.4" marker-end="url(#arr)"/>'
        b += f'<line x1="{xx + 22}" y1="196" x2="{xx + 22}" y2="295" stroke="{RED}" stroke-width="2.4" marker-end="url(#arr)"/>'
    b += t(x0 + 360, 240, "n × n out", 18, SERIF, RED, italic=True)
    b += t(x0 + 360, 262, "and back in", 18, SERIF, RED, italic=True)
    # right: tiles stream in, only o goes back out
    x0 = 520
    for k, lab in enumerate(("q tile", "k tile", "v tile")):
        b += box(x0 + 20 + k * 92, 116, 82, 32, SHEET, INK, 1.8, 3)
        b += t(x0 + 61 + k * 92, 138, lab, 16, anchor="middle")
    b += box(x0 + 300, 108, 135, 56, SHEET, TEAL, 1.8, 3)
    b += t(x0 + 367, 131, "running max", 15, anchor="middle", fill=TEAL)
    b += t(x0 + 367, 152, "running sum", 15, anchor="middle", fill=TEAL)
    b += t(x0 + 20, 180, "per tile: scores, softmax, add to o", 16, fill=SOFT)
    for xx in (x0 + 40, x0 + 90, x0 + 140):
        b += f'<line x1="{xx}" y1="345" x2="{xx}" y2="196" stroke="{GREEN}" stroke-width="2.4" marker-end="url(#ar)"/>'
    b += f'<line x1="{x0 + 240}" y1="196" x2="{x0 + 240}" y2="466" stroke="{GREEN}" stroke-width="2.4" stroke-dasharray="6 5" marker-end="url(#ar)"/>'
    b += t(x0 + 252, 250, "only o goes out", 17, SERIF, GREEN, italic=True)
    b += lines(x0 + 322, 380, ["the n × n", "matrix never", "leaves the chip"], 19, fam=SERIF, fill=GREEN, italic=True)
    return w, h, svg(w, h, b)


# 6. the frame budget ------------------------------------------------------------------------
def frame_budget():
    w, h = 1000, 470
    X0, S = 40, 100        # px per ms
    parts = [("physics", 1.5, TEAL), ("render", 3.2, GREEN), ("transfer", 1.1, ORANGE), ("other", 0.8, RED)]
    b = ""

    def bar(y, extra):
        s, x = "", X0
        for name, ms, col in parts:
            s += f'<rect x="{x}" y="{y}" width="{ms * S - 3}" height="58" fill="{col}"/>'
            s += t(x + ms * S / 2, y + 36, f"{ms}", 20, fill=SHEET, anchor="middle", weight=700)
            x += ms * S
        if extra:
            s += f'<rect x="{x}" y="{y}" width="{2.0 * S}" height="58" fill="url(#hatchr)" stroke="{RED}" stroke-width="2.5"/>'
            s += f'<rect x="{x + 60}" y="{y + 16}" width="80" height="28" fill="{SHEET}"/>'
            s += t(x + 100, y + 36, "+2.0", 20, fill=RED, anchor="middle", weight=700)
        else:
            s += f'<rect x="{x}" y="{y}" width="{1.73 * S}" height="58" fill="url(#hatch)" stroke="{FAINT}" stroke-width="1.5"/>'
            s += f'<rect x="{x + 46}" y="{y + 16}" width="80" height="28" fill="{SHEET}"/>'
            s += t(x + 1.73 * S / 2, y + 36, "1.73", 20, fill=SOFT, anchor="middle", weight=700)
        return s

    x = X0
    for name, ms, col in parts:
        b += t(x + ms * S / 2, 60, name, 19, anchor="middle", fill=col, weight=700)
        x += ms * S
    b += t(x + 1.73 * S / 2, 60, "slack", 19, anchor="middle", fill=FAINT, weight=700)
    b += bar(80, False)
    b += t(X0, 180, "a new feature that needs 2.0 ms", 21, SERIF, INK, italic=True)
    b += bar(200, True)
    dl = X0 + 8.33 * S
    b += f'<line x1="{dl}" y1="30" x2="{dl}" y2="300" stroke="{INK}" stroke-width="3"/>'
    b += t(dl + 10, 40, "deadline", 19, weight=700)
    b += t(dl + 10, 64, "8.33 ms", 19)
    b += t(dl + 10, 88, "(120 hz)", 17, fill=FAINT)
    b += t(dl - 10, 292, "0.27 ms past the deadline", 19, fill=RED, weight=700, anchor="end")
    b += f'<line x1="{X0}" y1="320" x2="{X0 + 10.5 * S}" y2="320" stroke="{INK}" stroke-width="1.5"/>'
    for ms in range(0, 11, 2):
        b += f'<line x1="{X0 + ms * S}" y1="320" x2="{X0 + ms * S}" y2="328" stroke="{INK}" stroke-width="1.5"/>'
        b += t(X0 + ms * S, 350, f"{ms} ms", 16, anchor="middle", fill=SOFT)
    b += lines(X0, 400, ["three ways out: find slack somewhere else, trade something away,",
                         "or change the requirement. the machine will not stop time for you."], 20, fam=SERIF, fill=SOFT, italic=True)
    return w, h, svg(w, h, b)


# 7. same mean, different experience ------------------------------------------------------------
def same_mean():
    w, h = 1000, 600
    rnd = random.Random(4)
    spikes = sorted(rnd.sample(range(30, 990), 10))
    b = ""
    X0, X1 = 100, 960

    def strip(y0, label, values, mean_note):
        s = t(X0, y0 - 18, label, 22, weight=700)
        top, base = y0 + 10, y0 + 190
        ymax = 20.0

        def Y(v):
            return base - min(v, ymax) / ymax * (base - top)

        s += f'<path d="M{X0} {top} V{base} H{X1}" fill="none" stroke="{INK}" stroke-width="1.8"/>'
        for v in (0, 10, 20):
            s += t(X0 - 10, Y(v) + 6, f"{v} ms", 16, anchor="end", fill=SOFT)
        s += f'<line x1="{X0}" y1="{Y(8.33):.1f}" x2="{X1}" y2="{Y(8.33):.1f}" stroke="{RED}" stroke-width="1.6" stroke-dasharray="7 5"/>'
        s += t(X1, Y(8.33) - 8, "8.33 ms deadline", 16, fill=RED, anchor="end")
        pts = []
        for i, v in enumerate(values):
            x = X0 + (i + 0.5) / len(values) * (X1 - X0)
            pts.append(f"{x:.1f},{Y(v):.1f}")
        s += f'<polyline points="{" ".join(pts)}" fill="none" stroke="{INK}" stroke-width="2.2"/>'
        for i, v in enumerate(values):
            if v > ymax:
                x = X0 + (i + 0.5) / len(values) * (X1 - X0)
                s += f'<line x1="{x:.1f}" y1="{top + 12}" x2="{x:.1f}" y2="{top - 2}" stroke="{RED}" stroke-width="2.4" marker-end="url(#arr)"/>'
        s += t(X0 + 10, base + 30, mean_note, 18, SERIF, SOFT, italic=True)
        return s

    a = [8.0] * 1000
    bb = [602.0 if i in spikes else 2.0 for i in range(1000)]
    b += strip(50, "program a, every operation 8 ms", a, "mean 8 ms, misses nothing")
    b += strip(330, "program b, 990 at 2 ms and 10 at 602 ms", bb, "mean 8 ms, ten freezes of 602 ms, each one off the top of the chart")
    return w, h, svg(w, h, b)


# 8. the tail at scale ---------------------------------------------------------------------------
def tail():
    w, h = 1000, 520
    X0, X1, Y0, Y1 = 100, 940, 440, 50
    N = 200

    def X(n):
        return X0 + n / N * (X1 - X0)

    def Y(p):
        return Y0 - p * (Y0 - Y1)

    b = f'<path d="M{X0} {Y1} V{Y0} H{X1}" fill="none" stroke="{INK}" stroke-width="2"/>'
    for p in (0, 0.25, 0.5, 0.75, 1.0):
        b += f'<line x1="{X0}" y1="{Y(p):.1f}" x2="{X1}" y2="{Y(p):.1f}" stroke="{RULE}" stroke-width="1"/>'
        b += t(X0 - 12, Y(p) + 6, f"{int(p * 100)}%", 17, anchor="end", fill=SOFT)
    for n in (1, 50, 100, 150, 200):
        b += t(X(n), Y0 + 28, str(n), 17, anchor="middle", fill=SOFT)
    b += t((X0 + X1) / 2, Y0 + 62, "servers one request waits on", 19, SERIF, SOFT, anchor="middle", italic=True)
    for q, col, lab in ((0.01, RED, "each server slow 1% of the time"), (0.001, TEAL, "each server slow 0.1% of the time")):
        pts = " ".join(f"{X(n):.1f},{Y(1 - (1 - q) ** n):.1f}" for n in range(1, N + 1))
        b += f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="3.5"/>'
        n_end = N
        b += t(X(n_end) - 6, Y(1 - (1 - q) ** n_end) - 14, lab, 18, fill=col, anchor="end", weight=700)
    p100 = 1 - 0.99 ** 100
    b += f'<line x1="{X(100):.1f}" y1="{Y0}" x2="{X(100):.1f}" y2="{Y(p100):.1f}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="5 5"/>'
    b += f'<circle cx="{X(100):.1f}" cy="{Y(p100):.1f}" r="8" fill="{RED}"/>'
    b += lines(X(100) + 16, Y(p100) + 34, ["100 servers:", "63% of requests hit", "at least one slow one"], 19, fill=INK, weight=700)
    b += t(X0 + 14, Y1 + 26, "chance a request is slow", 18, SERIF, FAINT, italic=True)
    return w, h, svg(w, h, b)


# 9. every pair against local candidates ------------------------------------------------------
def pairs():
    w, h = 1000, 520
    rnd = random.Random(11)
    pts = []
    while len(pts) < 16:
        p = (rnd.uniform(20, 420), rnd.uniform(20, 340))
        if all(math.dist(p, q) > 40 for q in pts):
            pts.append(p)
    cell = 110
    near = [(i, j) for i in range(len(pts)) for j in range(i + 1, len(pts))
            if abs(int(pts[i][0] // cell) - int(pts[j][0] // cell)) <= 1 and abs(int(pts[i][1] // cell) - int(pts[j][1] // cell)) <= 1]
    allp = [(i, j) for i in range(len(pts)) for j in range(i + 1, len(pts))]
    b = ""
    for k, (title, use, x0) in enumerate((("check every pair", allp, 40), ("check neighbours in a grid", near, 530))):
        b += t(x0 + 215, 40, title, 24, weight=700, anchor="middle")
        b += box(x0, 60, 440, 360, PAPER, RULE, 2, 8)
        if k:
            for gx in range(1, 4):
                b += f'<line x1="{x0 + 10 + gx * cell}" y1="70" x2="{x0 + 10 + gx * cell}" y2="410" stroke="{FAINT}" stroke-width="1.2" stroke-dasharray="4 4"/>'
            for gy in range(1, 4):
                b += f'<line x1="{x0 + 10}" y1="{70 + gy * cell}" x2="{x0 + 430}" y2="{70 + gy * cell}" stroke="{FAINT}" stroke-width="1.2" stroke-dasharray="4 4"/>'
        for i, j in use:
            (ax, ay), (bx, by) = pts[i], pts[j]
            b += f'<line x1="{x0 + 10 + ax:.1f}" y1="{70 + ay:.1f}" x2="{x0 + 10 + bx:.1f}" y2="{70 + by:.1f}" stroke="{RED if not k else GREEN}" stroke-width="1.3" opacity="0.65"/>'
        for ax, ay in pts:
            b += f'<circle cx="{x0 + 10 + ax:.1f}" cy="{70 + ay:.1f}" r="7" fill="{INK}"/>'
        b += t(x0 + 220, 460, f"{len(pts)} entities, {len(use)} pairs to check", 21, anchor="middle", fill=RED if not k else GREEN, weight=700)
    b += t(500, 500, "every pair grows like n². neighbours grow like n, if the neighbours stay few.", 19, SERIF, SOFT, anchor="middle", italic=True)
    return w, h, svg(w, h, b)


# 10. amdahl -------------------------------------------------------------------------------------
def amdahl():
    w, h = 1000, 560
    X0, X1, Y0, Y1 = 100, 900, 470, 40
    lo, hi = 0, 10                  # 1x to 1024x on log2
    ymax = 21

    def X(a):
        return X0 + (math.log2(a) - lo) / (hi - lo) * (X1 - X0)

    def Y(s):
        return Y0 - s / ymax * (Y0 - Y1)

    b = f'<path d="M{X0} {Y1} V{Y0} H{X1}" fill="none" stroke="{INK}" stroke-width="2"/>'
    for s in (1, 5, 10, 15, 20):
        b += t(X0 - 12, Y(s) + 6, f"{s}x", 17, anchor="end", fill=SOFT)
    for k in range(0, 11, 2):
        b += t(X(2 ** k), Y0 + 28, f"{2 ** k}x", 17, anchor="middle", fill=SOFT)
    b += t((X0 + X1) / 2, Y0 + 64, "how much faster the part you sped up got (log scale)", 19, SERIF, SOFT, anchor="middle", italic=True)
    b += t(X0 + 10, Y1 + 4, "whole program speedup", 18, SERIF, FAINT, italic=True)
    for p, col in ((0.5, FAINT), (0.75, ORANGE), (0.9, RED), (0.95, TEAL)):
        ceil = 1 / (1 - p)
        b += f'<line x1="{X0}" y1="{Y(ceil):.1f}" x2="{X1}" y2="{Y(ceil):.1f}" stroke="{col}" stroke-width="1.4" stroke-dasharray="6 5"/>'
        pts = " ".join(f"{X(2 ** (i / 20)):.1f},{Y(1 / ((1 - p) + p / 2 ** (i / 20))):.1f}" for i in range(0, 201))
        b += f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="3.2"/>'
        b += t(X1 + 10, Y(ceil) + 6, f"{int(p * 100)}%", 18, fill=col, weight=700)
    s16 = 1 / (0.1 + 0.9 / 16)
    b += f'<circle cx="{X(16):.1f}" cy="{Y(s16):.1f}" r="8" fill="{RED}"/>'
    b += f'<line x1="{X(16) + 8:.1f}" y1="{Y(s16) - 4:.1f}" x2="{X(100) - 8:.1f}" y2="{Y(7.4):.1f}" stroke="{RED}" stroke-width="1.5"/>'
    b += lines(X(100), Y(7.4) + 6, ["90% sped up 16x,", "whole program 6.4x"], 19, fill=RED, weight=700)
    b += lines(X1 + 10, Y(20) - 44, ["share", "sped up"], 15, fill=FAINT)
    return w, h, svg(w, h, b)


# 11. the model and the machine --------------------------------------------------------------
def feedback():
    w, h = 1000, 600
    nodes = {"model design": (500, 70), "execution stack": (850, 300), "silicon": (500, 530), "serving cost": (150, 300)}
    b = ""
    for name, (x, y) in nodes.items():
        b += box(x - 120, y - 32, 240, 64, PAPER, INK, 2.2, 10)
        b += t(x, y + 8, name, 23, anchor="middle", weight=700)
    paths = [
        ("M620 90 Q 820 110 845 262", ["new architectures", "need new kernels"], 690, 180, "middle"),
        ("M845 338 Q 820 500 625 520", ["vendors speed up what is common,", "like faster exp for softmax"], 670, 420, "middle"),
        ("M380 520 Q 180 500 155 338", ["what runs fast", "is what runs cheap"], 320, 420, "middle"),
        ("M155 262 Q 180 110 380 90", ["local and sparse attention,", "mamba-2 built for tensor cores"], 320, 180, "middle"),
    ]
    for d, rows, lx, ly, anchor in paths:
        b += f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="2.4" marker-end="url(#ar)"/>'
        b += lines(lx, ly, rows, 18, fam=SERIF, fill=SOFT, italic=True, anchor=anchor)
    b += t(500, 290, "each one shapes", 22, SERIF, RED, anchor="middle", italic=True)
    b += t(500, 320, "the next", 22, SERIF, RED, anchor="middle", italic=True)
    return w, h, svg(w, h, b)


# 12. spec, code, evidence ---------------------------------------------------------------------
def spec_code_evidence():
    w, h = 1000, 330
    cards = [("spec", "what must be true?", "you write it", INK), ("code", "one candidate", "cheap now", GREEN),
             ("evidence", "what did we show?", "still expensive", RED)]
    b = ""
    for i, (name, q, stamp, col) in enumerate(cards):
        x = 30 + i * 330
        b += box(x, 60, 280, 200, PAPER, INK, 2.2, 10)
        b += t(x + 140, 120, name, 32, anchor="middle", weight=700)
        b += t(x + 140, 165, q, 21, SERIF, SOFT, anchor="middle", italic=True)
        b += f'<g transform="rotate(-6 {x + 140} 222)"><rect x="{x + 50}" y="200" width="180" height="40" rx="4" fill="none" stroke="{col}" stroke-width="2.5"/>'
        b += t(x + 140, 227, stamp, 19, anchor="middle", fill=col, weight=700) + "</g>"
        if i < 2:
            b += arrow(x + 285, 160, x + 325, 160)
    b += t(500, 310, "a coding agent makes the middle card cheap. the other two are still your job.", 19, SERIF, SOFT, anchor="middle", italic=True)
    return w, h, svg(w, h, b)


# 13. the hyatt regency hanger rods ------------------------------------------------------------
def hyatt():
    w, h = 1000, 620
    b = ""
    for i, (title, x0) in enumerate((("as designed", 50), ("as built", 540))):
        cx = x0 + 250
        b += t(x0 + 205, 40, title, 28, weight=700, anchor="middle")
        b += f'<rect x="{x0}" y="60" width="410" height="16" fill="url(#hatch)" stroke="{INK}" stroke-width="2"/>'
        b += lines(x0, 120, ["one rod runs through", "both walkways"] if i == 0 else ["the lower walkway hangs", "from the upper one"], 18, fam=SERIF, fill=SOFT, italic=True)
        rods = ""
        if i == 0:
            rods += f'<line x1="{cx}" y1="76" x2="{cx}" y2="540" stroke="{INK}" stroke-width="7"/>'
        else:
            rods += f'<line x1="{cx - 36}" y1="76" x2="{cx - 36}" y2="300" stroke="{INK}" stroke-width="7"/>'
            rods += f'<line x1="{cx + 36}" y1="226" x2="{cx + 36}" y2="540" stroke="{INK}" stroke-width="7"/>'
        b += rods
        for y, label in ((240, "4th floor"), (480, "2nd floor")):
            b += box(x0 + 20, y, 380, 46, PAPER, INK, 2.4, 2)
            b += t(x0 + 36, y + 30, label, 19)
        b += rods                                    # the rods pass in front of the beams
        if i == 0:
            b += f'<rect x="{cx - 17}" y="286" width="34" height="14" fill="{INK}"/>'
            b += f'<rect x="{cx - 17}" y="526" width="34" height="14" fill="{INK}"/>'
            b += lines(cx + 34, 330, ["this nut holds", "one walkway"], 18, fill=INK, weight=700)
            b += t(cx + 34, 572, "one walkway", 17, SERIF, SOFT, italic=True)
        else:
            b += f'<rect x="{cx - 53}" y="286" width="34" height="14" fill="{RED}"/>'
            b += f'<rect x="{cx + 19}" y="212" width="34" height="14" fill="{INK}"/>'
            b += f'<rect x="{cx + 19}" y="526" width="34" height="14" fill="{INK}"/>'
            b += arrow(cx - 36, 352, cx - 36, 308, RED, 2.6)
            b += lines(x0 + 30, 380, ["this nut now holds", "both walkways"], 18, fill=RED, weight=700)
    b += t(500, 608, "a simplified sketch of the hanger detail, not to scale", 17, SERIF, FAINT, anchor="middle", italic=True)
    return w, h, svg(w, h, b)



# 14. latency at human scale -------------------------------------------------------------------
def latency():
    # the classic numbers (dean and norvig, about 2012), scaled so an l1 cache hit takes one second
    rows = [("l1 cache hit", 0.5, "1 second"), ("l2 cache hit", 7, "14 seconds"), ("main memory", 100, "3 minutes"),
            ("random 4 kb read from ssd", 150_000, "3.5 days"), ("round trip inside a datacenter", 500_000, "12 days"),
            ("disk seek", 10_000_000, "7.6 months"), ("packet california to the netherlands and back", 150_000_000, "9.5 years")]
    w, h = 1000, 640
    X0, X1 = 40, 960
    lo, hi = math.log10(0.5), math.log10(150_000_000)
    b = t(40, 40, "if an l1 cache hit took one second", 26, weight=700)
    b += t(40, 72, "the real times scaled by two billion. bar length is on a log scale", 18, SERIF, FAINT, italic=True)
    for i, (name, ns, human) in enumerate(rows):
        y = 110 + i * 74
        frac = 0.04 + 0.96 * (math.log10(ns) - lo) / (hi - lo)
        col = [TEAL, TEAL, GREEN, ORANGE, ORANGE, RED, RED][i]
        b += f'<rect x="{X0}" y="{y + 26}" width="{frac * (X1 - X0):.1f}" height="30" fill="{col}"/>'
        b += t(X0, y + 18, name, 19)
        b += t(X1, y + 18, human, 21, anchor="end", weight=700, fill=col)
        real = f"{ns:g} ns" if ns < 1000 else (f"{ns / 1000:g} µs" if ns < 1_000_000 else f"{ns / 1_000_000:g} ms")
        b += t(X0 + frac * (X1 - X0) + 10 if frac < 0.8 else X0 + frac * (X1 - X0) - 10, y + 48, real, 16,
               fill=SOFT if frac < 0.8 else SHEET, anchor="start" if frac < 0.8 else "end")
    return w, h, svg(w, h, b)


# 15. the regex i timed --------------------------------------------------------------------------
def regex_chart():
    data = [(1000, 0.331), (2000, 1.298), (4000, 5.24), (8000, 20.592), (16000, 81.159), (32000, 329.413)]
    w, h = 1000, 560
    X0, X1, Y0, Y1 = 110, 940, 460, 60

    def X(n):
        return X0 + n / 32000 * (X1 - X0)

    def Y(ms):
        return Y0 - ms / 350 * (Y0 - Y1)

    b = f'<path d="M{X0} {Y1} V{Y0} H{X1}" fill="none" stroke="{INK}" stroke-width="2"/>'
    for ms in (0, 100, 200, 300):
        b += f'<line x1="{X0}" y1="{Y(ms):.1f}" x2="{X1}" y2="{Y(ms):.1f}" stroke="{RULE}" stroke-width="1"/>'
        b += t(X0 - 12, Y(ms) + 6, f"{ms} ms", 17, anchor="end", fill=SOFT)
    for n in (0, 8000, 16000, 24000, 32000):
        b += t(X(n), Y0 + 28, f"{n:,}", 17, anchor="middle", fill=SOFT)
    b += t((X0 + X1) / 2, Y0 + 62, "length of a line with no = in it (characters)", 19, SERIF, SOFT, anchor="middle", italic=True)
    # the fitted parabola through the last point, then the measured points
    k = 329.413 / 32000 ** 2
    pts = " ".join(f"{X(n):.1f},{Y(k * n * n):.1f}" for n in range(0, 32001, 400))
    b += f'<polyline points="{pts}" fill="none" stroke="{RED}" stroke-width="2" stroke-dasharray="6 5"/>'
    for n, ms in data:
        b += f'<circle cx="{X(n):.1f}" cy="{Y(ms):.1f}" r="8" fill="{RED}"/>'
    b += t(X(32000) - 14, Y(329.4) + 6, "329 ms", 19, fill=RED, anchor="end", weight=700)
    b += t(X(16000) - 14, Y(81.2) - 14, "81 ms", 18, fill=RED, anchor="end", weight=700)
    b += f'<line x1="{X0}" y1="{Y(0.02):.1f}" x2="{X1}" y2="{Y(0.02):.1f}" stroke="{TEAL}" stroke-width="4"/>'
    b += t(X(1500), Y1 + 30, ".*(?:.*=.*)", 22, fill=RED, weight=700)
    b += t(X(1500), Y1 + 56, "doubles the length, four times the time", 18, SERIF, RED, italic=True)
    b += t(X(14000), Y0 - 16, "[^=]*=.* matches the same lines, 0.02 ms at 32,000", 18, fill=TEAL, weight=700)
    b += t(X0 + 10, Y1 - 18, "python 3.13 re, best of 5, i7-13650hx", 16, fill=FAINT)
    return w, h, svg(w, h, b)


# 16. communication channels ----------------------------------------------------------------------
def channels():
    w, h = 1000, 400
    b = ""
    for i, n in enumerate((3, 5, 8)):
        cx, cy, r = 170 + i * 330, 190, 110
        pts = [(cx + r * math.cos(-math.pi / 2 + k * 2 * math.pi / n), cy + r * math.sin(-math.pi / 2 + k * 2 * math.pi / n)) for k in range(n)]
        for a in range(n):
            for c in range(a + 1, n):
                b += f'<line x1="{pts[a][0]:.1f}" y1="{pts[a][1]:.1f}" x2="{pts[c][0]:.1f}" y2="{pts[c][1]:.1f}" stroke="{RED}" stroke-width="1.6" opacity="0.7"/>'
        for x, y in pts:
            b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="13" fill="{INK}"/>'
        b += t(cx, 345, f"{n} people", 22, anchor="middle", weight=700)
        b += t(cx, 375, f"{n * (n - 1) // 2} channels", 20, anchor="middle", fill=RED)
    return w, h, svg(w, h, b)


# memes --------------------------------------------------------------------------------------
# real meme templates from imgflip, captioned here. a label is (text, x, y, width, size, style, rotate)
# with x, y and width as fractions of the template, so the text sits where the meme expects it.
SIZES = {"meme-distracted.jpg": (1200, 800), "meme-this-is-fine.jpg": (580, 282), "meme-two-buttons.jpg": (600, 908),
         "meme-bell-curve.png": (675, 499), "meme-expanding-brain.jpg": (857, 1202), "meme-exit-12.jpg": (804, 767),
         "meme-pigeon.jpg": (1587, 1425), "meme-gru.jpg": (700, 449), "meme-panik.png": (640, 881),
         "meme-uno.jpg": (500, 494)}
MEMES = {
    "meme-distracted": ("meme-distracted.jpg", None, [
        ("the data structure from a blog post", 0.25, 0.80, 0.36, 46, "impact", 0),
        ("me", 0.585, 0.40, 0.2, 60, "impact", 0),
        ("what the workload needs", 0.84, 0.80, 0.3, 46, "impact", 0)]),
    "meme-this-is-fine": ("meme-this-is-fine.jpg", "nvidia-smi says the gpu is 100% utilized. the arithmetic units are at 0.1% of peak.", []),
    "meme-two-buttons": ("meme-two-buttons.jpg", None, [
        ("ship the new feature", 0.3, 0.105, 0.22, 30, "board", -12),
        ("hold 120 fps", 0.6, 0.06, 0.2, 30, "board", -12),
        ("me with 1.73 ms of slack", 0.5, 0.92, 0.9, 54, "impact", 0)]),
    "meme-bell-curve": ("meme-bell-curve.png", None, [
        ("why does it stutter?", 0.15, 0.40, 0.3, 30, "board", 0),
        ("well actually the mean is 8 ms, so on average users are happy", 0.76, 0.13, 0.4, 25, "board", 0),
        ("show me the p99", 0.86, 0.40, 0.26, 30, "board", 0)]),
    "meme-expanding-brain": ("meme-expanding-brain.jpg", None, [
        ("make the loop faster", 0.25, 0.125, 0.44, 44, "board", 0),
        ("rewrite the loop in cuda", 0.25, 0.375, 0.44, 44, "board", 0),
        ("fuse three kernels into one", 0.25, 0.625, 0.44, 44, "board", 0),
        ("delete the loop, nobody needed its output", 0.25, 0.875, 0.44, 40, "board", 0)]),
    "meme-exit-12": ("meme-exit-12.jpg", None, [
        ("speed up the 10% you never touched", 0.33, 0.13, 0.36, 30, "impact", 0),
        ("make the same kernel 2% faster again", 0.70, 0.13, 0.36, 30, "impact", 0),
        ("me", 0.42, 0.84, 0.3, 56, "impact", 0)]),
    "meme-pigeon": ("meme-pigeon.jpg", None, [
        ("me", 0.30, 0.42, 0.3, 70, "impact", 0),
        ("one run on my laptop", 0.77, 0.30, 0.4, 56, "impact", 0),
        ("is this a benchmark?", 0.5, 0.90, 0.95, 74, "impact", 0)]),
    "meme-gru": ("meme-gru.jpg", None, [
        ("ask an agent for a concurrent queue", 0.375, 0.25, 0.18, 29, "board", 0),
        ("it writes 400 lines in a minute", 0.875, 0.25, 0.18, 29, "board", 0),
        ("every test passes", 0.375, 0.75, 0.18, 29, "board", 0),
        ("every test uses one thread", 0.875, 0.75, 0.18, 29, "board", 0)]),
    "meme-panik": ("meme-panik.png", None, [
        ("the new code reuses an old flag", 0.235, 0.165, 0.4, 36, "board", 0),
        ("the old code behind it was retired years ago", 0.235, 0.5, 0.4, 36, "board", 0),
        ("one server never got the new code", 0.235, 0.835, 0.4, 36, "board", 0)]),
    "meme-uno": ("meme-uno.jpg", None, [
        ("write down what correct means", 0.31, 0.36, 0.34, 34, "board", -8),
        ("me with 2,000 lines of generated code", 0.76, 0.12, 0.46, 34, "impact", 0)]),
}


def meme(name):
    file, header, labels = MEMES[name]
    path = SRC / file
    tw, th = SIZES[file]
    w = 1000
    h = round(w * th / tw)
    top = 0
    head = ""
    if header:
        top = 150
        head = f'<div class="mhead">{header}</div>'
    labs = ""
    for text, x, y, lw, size, style, rot in labels:
        labs += (f'<div class="lab {style}" style="left:{(x - lw / 2) * w:.0f}px;top:{top + y * h:.0f}px;width:{lw * w:.0f}px;'
                 f'font-size:{size}px;transform:translateY(-50%) rotate({rot}deg)">{text}</div>')
    return w, h + top, (f'<div class="meme" style="width:{w}px;height:{h + top}px">{head}'
                        f'<img src="{path.as_uri()}" style="position:absolute;left:0;top:{top}px;width:{w}px;height:{h}px">{labs}</div>')


figures = {
    "three-things": three_things(),
    "constraints": constraints(),
    "lookup": lookup(),
    "hyatt": hyatt(),
    "roofline": roofline(),
    "flashattention": flashattention(),
    "frame-budget": frame_budget(),
    "same-mean": same_mean(),
    "tail-at-scale": tail(),
    "pairs": pairs(),
    "amdahl": amdahl(),
    "feedback": feedback(),
    "spec-code-evidence": spec_code_evidence(),
    "latency": latency(),
    "regex": regex_chart(),
    "channels": channels(),
    **{name: meme(name) for name in MEMES},
}

# every photo goes out as the same 3:2 frame, 1200 by 800. each entry is (file, pre crop, focus, letterbox).
# the pre crop drops borders and captions, then the biggest 3:2 box around the focus point is kept.
# a picture that must not be cut (a side by side comparison) is letterboxed on black instead
PHOTOS = {
    "photo-hubble-mirror": ("hubble-mirror.jpg", None, (0.5, 0.5), False),
    "photo-hubble-m100": ("hubble-m100.jpg", None, (0.5, 0.5), True),
    "photo-hopper-nanosecond": ("hopper-nanosecond.jpg", None, (0.5, 0.5), False),
    "photo-punch-card": ("punch-card.jpg", None, (0.25, 0.5), False),
    "photo-tacoma": ("tacoma.jpg", (0.11, 0.18, 0.86, 0.76), (0.5, 0.5), False),
    "photo-gauss": ("gauss.jpg", None, (0.5, 0.33), False),
    "photo-first-bug": ("first-bug.jpg", None, (0.42, 0.62), False),
    "photo-feynman": ("feynman.jpg", None, (0.5, 0.42), False),
    "photo-eniac": ("eniac.jpg", None, (0.5, 0.5), False),
    "photo-brooklyn": ("brooklyn-1878.jpg", (0.01, 0.01, 0.99, 0.925), (0.5, 0.5), False),
    "photo-snow-map": ("snow-map.jpg", (0.12, 0.08, 0.88, 0.85), (0.5, 0.45), False),
    "photo-pentium": ("pentium.jpg", None, (0.5, 0.5), False),
}
XKCD = ["xkcd-workflow.png", "xkcd-dependency.png", "xkcd-worth-the-time.png"]


def photos():
    from PIL import Image
    for name, (file, pre, (fx, fy), letterbox) in PHOTOS.items():
        im = Image.open(SRC / file).convert("RGB")
        if pre:
            l, t_, r, b_ = pre
            im = im.crop((round(l * im.width), round(t_ * im.height), round(r * im.width), round(b_ * im.height)))
        if letterbox:
            canvas = Image.new("RGB", (im.width, round(im.width / 1.5)), (0, 0, 0))
            canvas.paste(im, (0, (canvas.height - im.height) // 2))
            im = canvas
        else:
            cw = min(im.width, round(im.height * 1.5))
            ch = round(cw / 1.5)
            left = min(max(0, round(fx * im.width - cw / 2)), im.width - cw)
            top = min(max(0, round(fy * im.height - ch / 2)), im.height - ch)
            im = im.crop((left, top, left + cw, top + ch))
        im = im.resize((1200, 800), Image.LANCZOS)
        im.save(D / f"{name}.jpg", quality=86, optimize=True, progressive=True)
        im.save(D / f"{name}.webp", quality=84, method=6)
        print(f"{name:26} 1200x800")
    # the blackout, the night before next to the night of, each cut to the same strip of the northeast
    from PIL import ImageDraw, ImageFont
    halves = []
    for file, label in (("blackout-before.jpg", "13 august 2003"), ("blackout-after.jpg", "14 august 2003")):
        im = Image.open(SRC / file).convert("RGB")
        x0 = round(0.27 * im.width)
        im = im.crop((x0, 0, x0 + round(im.height * 0.75), im.height)).resize((600, 800), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        font = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 30)
        d.rectangle((16, 16, 16 + d.textlength(label, font=font) + 20, 62), fill=(0, 0, 0))
        d.text((26, 22), label, font=font, fill=(255, 255, 255))
        halves.append(im)
    both = Image.new("RGB", (1200, 800))
    both.paste(halves[0], (0, 0))
    both.paste(halves[1], (600, 0))
    ImageDraw.Draw(both).line((600, 0, 600, 800), fill=(0, 0, 0), width=4)
    both.save(D / "photo-blackout.jpg", quality=86, optimize=True, progressive=True)
    both.save(D / "photo-blackout.webp", quality=84, method=6)
    print("photo-blackout             1200x800")
    # xkcd comics go up as they are, at the same medium width as the memes
    for file in XKCD:
        im = Image.open(SRC / file).convert("RGB")
        name = "meme-" + file.rsplit(".", 1)[0]
        im.save(D / f"{name}.png", optimize=True)
        im.save(D / f"{name}.webp", quality=90, method=6)
        print(f"{name:26} {im.width}x{im.height}")


css = f"""
@font-face {{ font-family: "{TT}"; src: url("{FONTS}cmuntt.woff2"); font-weight: 400; }}
@font-face {{ font-family: "{TT}"; src: url("{FONTS}cmuntb.woff2"); font-weight: 700; }}
@font-face {{ font-family: "{SERIF}"; src: url("{FONTS}cmunrm.woff2"); font-weight: 400; }}
@font-face {{ font-family: "{SERIF}"; src: url("{FONTS}cmunti.woff2"); font-weight: 400; font-style: italic; }}
@font-face {{ font-family: "{SERIF}"; src: url("{FONTS}cmunbx.woff2"); font-weight: 700; }}
* {{ margin: 0; box-sizing: border-box; }}
body {{ background: #777; }}
.fig {{ display: inline-block; margin: 0 0 20px; vertical-align: top; }}
.fig svg {{ display: block; }}
.meme {{ position: relative; }}
.meme {{ background: #fff; overflow: hidden; }}
.mhead {{ position: absolute; left: 0; right: 0; top: 0; height: 150px; padding: 0 36px; display: flex; align-items: center;
  font: 34px/1.25 Arial, Helvetica, sans-serif; color: #111; background: #fff; }}
.lab {{ position: absolute; text-align: center; line-height: 1.08; }}
.lab.impact {{ color: #fff; text-transform: uppercase; font-family: Impact, "Arial Black", sans-serif;
  -webkit-text-stroke: 0.14em #000; paint-order: stroke fill; letter-spacing: 0.01em; }}
.lab.board {{ color: #111; font-family: Arial, Helvetica, sans-serif; font-weight: 700; }}
"""


def webp():
    from PIL import Image
    photos()
    for name in figures:
        im = Image.open(D / f"{name}.png").convert("RGB")
        im.save(D / f"{name}.webp", quality=86 if name.startswith("meme-") else 92, method=6)
        if name.startswith("meme-"):          # memes ship as jpg, a png of a photo is megabytes
            im.save(D / f"{name}.jpg", quality=88, optimize=True, progressive=True)
            (D / f"{name}.png").unlink()
        print(f"{name:26} {im.width}x{im.height}")


def render():
    from playwright.sync_api import sync_playwright
    html = "".join(f'<div class="fig" id="{name}" style="width:{w}px;height:{h}px">{inner}</div><br>'
                   for name, (w, h, inner) in figures.items())
    page = D / "_figures.html"
    page.write_text(f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{html}</body></html>', encoding="utf-8")
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 1200, "height": 1200}, device_scale_factor=2)
            pg.goto(page.as_uri(), wait_until="networkidle")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(500)
            for name in figures:
                out = D / f"{name}.png"
                pg.locator(f"#{name}").screenshot(path=str(out))
                print(name)
            b.close()
    finally:
        page.unlink(missing_ok=True)
    # webp copies need pillow, which the playwright venv may not have. the blog's python does
    print("now run: python tools/engineering_standard_figures.py --webp")


if __name__ == "__main__":
    import sys
    webp() if "--webp" in sys.argv else render()
