"""
Core library for the 2027 reMarkable planner.
Coordinates are TOP-LEFT origin, 1 unit = 1 device pixel = 1 PDF point (page = 1404 x 1872).
"""
import calendar
import datetime as dt
import os

from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ------------------------------------------------------------------ settings
W, H = 1404, 1872
YEAR = 2027
HAND = os.environ.get("PLANNER_HAND", "right")      # 'right' -> nav tabs on the left edge

FONT_DIR = "/usr/share/fonts/truetype/liberation/"
pdfmetrics.registerFont(TTFont("S", FONT_DIR + "LiberationSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("SB", FONT_DIR + "LiberationSans-Bold.ttf"))

SB_W = 78                 # sidebar width
TAB_TOP = 20
N_TABS = 13
TAB_H = 141
TAB_FS = 20
if HAND == "right":
    SB_X = 0
    CX0, CX1 = SB_W + 30, W - 44
else:
    SB_X = W - SB_W
    CX0, CX1 = 44, W - SB_W - 30
CW = CX1 - CX0
TOP, BOT = 198, 1744      # content area (below title rule, above bottom bar)

INK, DK, MD, LT, FT, WK = 0.0, 0.25, 0.5, 0.72, 0.86, 0.94

TAB_LABELS = ["INDEX", "YEAR", "QTR", "MONTH", "WEEK", "DAY", "GOALS",
              "PROJECTS", "MEETINGS", "SCHOOL", "HOME", "NOTES", "LISTS"]
(T_INDEX, T_YEAR, T_QTR, T_MONTH, T_WEEK, T_DAY, T_GOALS, T_PROJ, T_MEET,
 T_SCHOOL, T_HOME, T_NOTES, T_LISTS) = range(13)

# ------------------------------------------------------------------ calendar model
MON = list(calendar.month_name)[1:]
MON3 = list(calendar.month_abbr)[1:]
WD = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
WD3 = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
JAN1 = dt.date(YEAR, 1, 1)
MONDAY0 = JAN1 - dt.timedelta(days=JAN1.weekday())          # Monday of the week that holds Jan 1
DAYS = [JAN1 + dt.timedelta(i) for i in range(365)]
assert not calendar.isleap(YEAR)
N_WEEKS = 53


def dkey(d):
    return d.strftime("%Y%m%d")


def widx(d):
    return (d - MONDAY0).days // 7


def wlabel(i):
    """ISO week number. Index 0 is the ISO week 53 of 2026 that still holds Jan 1-3 2027."""
    return 53 if i == 0 else i


def week_days(i):
    return [MONDAY0 + dt.timedelta(7 * i + k) for k in range(7)]


def wmonth(i):
    thu = MONDAY0 + dt.timedelta(7 * i + 3)
    return 1 if thu.year < YEAR else thu.month


def q_of(m):
    return (m - 1) // 3 + 1


def hour12(h):
    return f"{(h % 12) or 12} {'AM' if h < 12 else 'PM'}"


def short_date(d):
    return f"{MON3[d.month - 1]} {d.day}"


def week_range(i):
    ds = [d for d in week_days(i) if d.year == YEAR]
    a, b = ds[0], ds[-1]
    if a.month == b.month:
        return f"{a.day}-{b.day} {MON3[a.month - 1]}"
    return f"{a.day} {MON3[a.month - 1]} - {b.day} {MON3[b.month - 1]}"


def resolve(ctx):
    """Fill in q, m, w, d from the most specific context available."""
    d = ctx.get("d")
    w = ctx.get("w")
    m = ctx.get("m")
    q = ctx.get("q")
    if d is not None:
        m, w = d.month, widx(d)
    elif w is not None:
        d = max(week_days(w)[0], JAN1)
        m = wmonth(w)
    elif m is not None:
        d = dt.date(YEAR, m, 1)
        w = widx(d)
    elif q is not None:
        m = 3 * (q - 1) + 1
        d = dt.date(YEAR, m, 1)
        w = widx(d)
    else:
        d, m, w = JAN1, 1, 0
    return q_of(m), m, w, d


# ------------------------------------------------------------------ page registry
pages = []           # dicts: key, sig, fn, ctx
idx = {}


def add(key, sig, fn, **ctx):
    assert key not in idx, key
    idx[key] = len(pages)
    pages.append(dict(key=key, sig=sig, fn=fn, ctx=ctx))


class Pg:
    def __init__(self, c, n, spec):
        self.c, self.n, self.spec = c, n, spec
        self.links = []
        self.ctx = spec["ctx"]

    def link(self, x, y, w, h, key):
        assert key in idx, f"unknown link target {key} on page {self.spec['key']}"
        self.links.append((round(x, 2), round(y, 2), round(w, 2), round(h, 2), key))


# ------------------------------------------------------------------ primitives
def T(p, x, y, s, size=28, font="S", g=INK, al="l"):
    """Text with baseline at top-origin y."""
    c = p.c
    c.setFillGray(g)
    c.setFont(font, size)
    if al == "l":
        c.drawString(x, H - y, s)
    elif al == "c":
        c.drawCentredString(x, H - y, s)
    else:
        c.drawRightString(x, H - y, s)


def sw(s, size, font="S"):
    return pdfmetrics.stringWidth(s, font, size)


def L(p, x1, y1, x2, y2, w=1.5, g=INK, dash=None):
    c = p.c
    c.setStrokeGray(g)
    c.setLineWidth(w)
    if dash:
        c.setDash(*dash)
    c.line(x1, H - y1, x2, H - y2)
    if dash:
        c.setDash()


def R(p, x, y, w, h, sk=1.5, g=INK, fill=None, r=0):
    c = p.c
    c.setLineWidth(sk)
    c.setStrokeGray(g)
    if fill is not None:
        c.setFillGray(fill)
    if r:
        c.roundRect(x, H - y - h, w, h, r, stroke=1 if sk else 0, fill=1 if fill is not None else 0)
    else:
        c.rect(x, H - y - h, w, h, stroke=1 if sk else 0, fill=1 if fill is not None else 0)


def CIRC(p, x, y, r, sk=1.5, g=INK, fill=None):
    c = p.c
    c.setLineWidth(sk)
    c.setStrokeGray(g)
    if fill is not None:
        c.setFillGray(fill)
    c.circle(x, H - y, r, stroke=1 if sk else 0, fill=1 if fill is not None else 0)


def CB(p, x, y, s=26, g=MD):
    """Checkbox, top-left origin."""
    R(p, x, y, s, s, 1.6, g, r=4)


def lines(p, x, y, w, n, gap, g=LT, sk=1.3):
    """n ruled lines; first at y+gap. Returns y of last line."""
    for i in range(n):
        y += gap
        L(p, x, y, x + w, y, sk, g)
    return y


def label(p, x, y, s, size=22, g=MD):
    T(p, x, y, s.upper(), size, "SB", g)


def heading(p, x, y, w, s, size=30):
    T(p, x, y, s, size, "SB")
    L(p, x, y + 10, x + w, y + 10, 2.2, INK)


def prompt(p, x, y, w, text, n, gap=46, size=26, numbered=False, lg=LT):
    """Bold wrapped prompt followed by n ruled lines. y = top of prompt. Returns next free y."""
    for ln in simpleSplit(text, "SB", size, w):
        y += size + 6
        T(p, x, y, ln, size, "SB")
    y += 4
    for i in range(n):
        y += gap
        L(p, x, y, x + w, y, 1.3, lg)
        if numbered:
            T(p, x + 2, y - 10, f"{i + 1}.", 22, "S", MD)
    return y + 26


def wrap(p, x, y, w, text, size=24, g=DK, font="S", lead=1.28):
    for ln in simpleSplit(text, font, size, w):
        y += size * lead
        T(p, x, y, ln, size, font, g)
    return y


def chip(p, x, y, w, h, text, key=None, size=26, active=False, font="S", r=12, fill=None, sk=1.6, g=DK):
    if active:
        R(p, x, y, w, h, 0, INK, fill=INK, r=r)
        T(p, x + w / 2, y + h / 2 + size * 0.35, text, size, "SB", 1.0, "c")
        return
    R(p, x, y, w, h, sk, g, fill=fill, r=r)
    T(p, x + w / 2, y + h / 2 + size * 0.35, text, size, font, INK, "c")
    if key:
        p.link(x, y, w, h, key)


def grid(p, x, y, colw, rowh, nrows, headers=None, hh=46, hsize=21, g=MD, sk=1.4, hfill=FT):
    """Table. Returns y of first body row. Header drawn above y+hh."""
    total = sum(colw)
    body_y = y
    if headers:
        R(p, x, y, total, hh, 0, g, fill=hfill)
        cx = x
        for wcol, hd in zip(colw, headers):
            T(p, cx + wcol / 2, y + hh / 2 + hsize * 0.35, hd, hsize, "SB", DK, "c")
            cx += wcol
        body_y = y + hh
    bottom = body_y + nrows * rowh
    for r in range(nrows + 1):
        L(p, x, body_y + r * rowh, x + total, body_y + r * rowh, sk, g)
    L(p, x, y, x + total, y, sk, g) if headers else None
    cx = x
    for wcol in colw + [0]:
        L(p, cx, y if headers else body_y, cx, bottom, sk, g)
        cx += wcol
    return body_y


# ------------------------------------------------------------------ static forms (drawn once, reused)
DOT_SP = 44
NT = TOP + 62                       # notes area top (below a header row)


def make_forms(c):
    # sidebar skeleton
    rot = 90 if HAND == "right" else -90
    xc = SB_X + SB_W / 2
    c.beginForm("sidebar")
    for i, lab in enumerate(TAB_LABELS):
        y0 = TAB_TOP + i * TAB_H
        c.setStrokeGray(0.35)
        c.setLineWidth(1.6)
        c.setFillGray(1)
        c.roundRect(SB_X + 7, H - (y0 + TAB_H - 5), SB_W - 14, TAB_H - 10, 12, stroke=1, fill=0)
        c.saveState()
        c.setFillGray(0)
        c.setFont("SB", TAB_FS)
        off = TAB_FS * 0.36
        c.translate(xc + (off if rot == 90 else -off), H - (y0 + TAB_H / 2))
        c.rotate(rot)
        c.drawCentredString(0, 0, lab)
        c.restoreState()
    c.endForm()

    # dotted
    c.beginForm("dots")
    c.setFillGray(0.5)
    cols = int((CW - 10) // DOT_SP)
    rows = int((BOT - NT - 10) // DOT_SP)
    x0 = CX0 + (CW - cols * DOT_SP) / 2 + DOT_SP / 2
    y0 = NT + (BOT - NT - rows * DOT_SP) / 2 + DOT_SP / 2
    for r in range(rows + 1):
        for k in range(cols + 1):
            xx = x0 + (k - 0.5) * DOT_SP
            yy = y0 + (r - 0.5) * DOT_SP
            if CX0 + 6 <= xx <= CX1 - 6 and NT + 6 <= yy <= BOT - 6:
                c.circle(xx, H - yy, 1.9, stroke=0, fill=1)
    c.endForm()

    # lined
    c.beginForm("lined")
    c.setStrokeGray(0.72)
    c.setLineWidth(1.3)
    yy = NT + 52
    while yy <= BOT:
        c.line(CX0, H - yy, CX1, H - yy)
        yy += 52
    c.endForm()

    # grid
    c.beginForm("grid")
    c.setStrokeGray(0.8)
    c.setLineWidth(1.1)
    cols = int(CW // DOT_SP)
    gx0 = CX0 + (CW - cols * DOT_SP) / 2
    rows = int((BOT - NT) // DOT_SP)
    gy0 = NT + ((BOT - NT) - rows * DOT_SP) / 2
    for k in range(cols + 1):
        c.line(gx0 + k * DOT_SP, H - gy0, gx0 + k * DOT_SP, H - (gy0 + rows * DOT_SP))
    for r in range(rows + 1):
        c.line(gx0, H - (gy0 + r * DOT_SP), gx0 + cols * DOT_SP, H - (gy0 + r * DOT_SP))
    c.endForm()


# ------------------------------------------------------------------ chrome
def tab_targets(ctx):
    q, m, w, d = resolve(ctx)
    return ["index", "year:glance", f"q{q}:plan", f"m{m}:cal", f"w{w}:plan", f"d{dkey(d)}:plan",
            "goals:map", "proj:index", "meet:index", "school:hub", "home:hub", "notes:hub", "lists:hub"]


def chrome(p, crumbs, sub="", tabs=None, prev=None, nxt=None, title=None, tsize=54):
    """crumbs: [(label, key|None)], last one = current. tabs: [(label, key)] for the bottom bar."""
    c = p.c
    ctx = p.ctx
    me = p.spec["key"]
    title = title or p.spec["sig"]
    # --- sidebar
    c.doForm("sidebar")
    targets = tab_targets(ctx)
    active = ctx.get("tab", -1)
    rot = 90 if HAND == "right" else -90
    xc = SB_X + SB_W / 2
    for i, key in enumerate(targets):
        y0 = TAB_TOP + i * TAB_H
        if i == active:
            R(p, SB_X + 7, y0 + 5, SB_W - 14, TAB_H - 10, 0, INK, fill=INK, r=12)
            c.saveState()
            c.setFillGray(1)
            c.setFont("SB", TAB_FS)
            off = TAB_FS * 0.36
            c.translate(xc + (off if rot == 90 else -off), H - (y0 + TAB_H / 2))
            c.rotate(rot)
            c.drawCentredString(0, 0, TAB_LABELS[i])
            c.restoreState()
        p.link(SB_X, y0, SB_W, TAB_H, key)
    # --- breadcrumb bar
    x = CX0
    base = 62
    for i, (lab, key) in enumerate(crumbs):
        last = i == len(crumbs) - 1
        font = "SB" if last else "S"
        wlab = sw(lab, 27, font)
        T(p, x, base, lab, 27, font, INK if last else DK)
        if key and key != me:
            p.link(x - 10, 20, wlab + 20, 64, key)
        x += wlab
        if not last:
            x += 12
            T(p, x, base, "\u203a", 27, "S", MD)
            x += sw("\u203a", 27) + 12
    T(p, CX1, base, f"{p.n + 1} / {len(pages)}", 21, "S", MD, "r")
    L(p, CX0, 90, CX1, 90, 1.5, LT)
    # --- title
    subw = sw(sub, 26) if sub else 0
    ts = tsize
    while sw(title, ts, "SB") > CW - subw - 40 and ts > 30:
        ts -= 2
    T(p, CX0, 158, title, ts, "SB")
    if sub:
        T(p, CX1, 158, sub, 26, "S", MD, "r")
    L(p, CX0, 176, CX1, 176, 3, INK)
    # --- bottom bar
    L(p, CX0, 1762, CX1, 1762, 1.5, LT)
    by, bh = 1776, 72
    pw = 200
    if prev:
        chip(p, CX0, by, pw, bh, "\u2039 " + prev[0], prev[1], 25)
    if nxt:
        chip(p, CX1 - pw, by, pw, bh, nxt[0] + " \u203a", nxt[1], 25)
    if tabs:
        avail = CW - 2 * (pw + 16)
        gap = 10
        tw = (avail - gap * (len(tabs) - 1)) / len(tabs)
        for i, (lab, key) in enumerate(tabs):
            chip(p, CX0 + pw + 16 + i * (tw + gap), by, tw, bh, lab, key, 25, active=(key == me),
                 font="SB" if key == me else "S")


# ------------------------------------------------------------------ shared widgets
AREAS = ["Health", "Career", "Money", "Relationships", "Learning", "Fun & rest", "Home", "Purpose"]


def checklist(p, x, y, w, n, gap=50, size=28, g=LT):
    for i in range(n):
        yy = y + i * gap
        CB(p, x, yy + gap - size - 8, size)
        L(p, x + size + 14, yy + gap - 8, x + w, yy + gap - 8, 1.3, g)
    return y + n * gap


def score_rows(p, x, y, w, names, rh=58, scale=10):
    nw = 190
    step = (w - nw) / scale
    r = min(step / 2 - 4, 16)
    for i, nm in enumerate(names):
        yy = y + i * rh
        T(p, x, yy + rh / 2 + 8, nm, 25, "S")
        for k in range(scale):
            cx = x + nw + step * k + step / 2
            CIRC(p, cx, yy + rh / 2, r, 1.4, MD)
            T(p, cx, yy + rh / 2 + 5, str(k + 1), 13, "S", LT, "c")
    return y + len(names) * rh


def field(p, x, y, w, lab, size=24):
    T(p, x, y, lab, size, "S", DK)
    lw = sw(lab, size) + 10
    if w - lw > 8:
        L(p, x + lw, y + 4, x + w, y + 4, 1.3, LT)


def cross_chips(p, x, y, w, h, items, size=22, gap=8):
    """Row of equal chips: items = [(label, key)]."""
    cw = (w - gap * (len(items) - 1)) / len(items)
    for i, (lab, key) in enumerate(items):
        chip(p, x + i * (cw + gap), y, cw, h, lab, key, size, active=(key == p.spec["key"]),
             font="SB" if key == p.spec["key"] else "S")
