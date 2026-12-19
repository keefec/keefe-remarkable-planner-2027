"""Index, year, quarter, month, week and day pages."""
import calendar
from functools import partial

from planner_lib import *

# ------------------------------------------------------------------ breadcrumb builders
def cr_q(q):
    return [("Index", "index"), (str(YEAR), "year:glance"), (f"Q{q}", f"q{q}:plan")]


def cr_m(m):
    return cr_q(q_of(m)) + [(MON3[m - 1], f"m{m}:cal")]


def cr_w(i):
    return cr_m(wmonth(i)) + [(f"Week {wlabel(i)}", f"w{i}:plan")]


def cr_d(d):
    i = widx(d)
    return cr_m(d.month) + [(f"Week {wlabel(i)}", f"w{i}:plan"), (f"{WD3[d.weekday()]} {d.day}", f"d{dkey(d)}:plan")]


def qweeks(q):
    return [i for i in range(N_WEEKS) if q_of(wmonth(i)) == q]


def nav(keyfmt, i, lo, hi, labfn):
    """prev/next tuples for sequential pages."""
    prev = (labfn(i - 1), keyfmt(i - 1)) if i > lo else None
    nxt = (labfn(i + 1), keyfmt(i + 1)) if i < hi else None
    return prev, nxt


QUESTIONS_WEEK = None  # (prompts live inside draw functions)

# ------------------------------------------------------------------ INDEX
def draw_index(p):
    chrome(p, [("Index", None)], sub="Monday start \u00b7 12-hour")
    x0 = CX0
    label(p, x0, 228, "Year")
    gw = (CW - 32) / 3
    for i, (t, k) in enumerate([("At a glance", "year:glance"), ("Annual goals", "year:goals"),
                                ("Annual review", "year:review")]):
        chip(p, x0 + i * (gw + 16), 244, gw, 80, t, k, 28)
    label(p, x0, 372, "Quarters")
    qw = (CW - 48) / 4
    for q in range(1, 5):
        x = x0 + (q - 1) * (qw + 16)
        chip(p, x, 388, qw, 80, f"Q{q}", f"q{q}:plan", 34, font="SB")
        hw = (qw - 8) / 2
        chip(p, x, 476, hw, 56, "Milestones", f"q{q}:miles", 20)
        chip(p, x + hw + 8, 476, hw, 56, "Review", f"q{q}:review", 20)
    label(p, x0, 580, "Months (tap for calendar)")
    mw = (CW - 5 * 12) / 6
    for m in range(1, 13):
        r, k = divmod(m - 1, 6)
        chip(p, x0 + k * (mw + 12), 596 + r * 84, mw, 72, MON[m - 1], f"m{m}:cal", 28)
    label(p, x0, 804, "Weeks (ISO numbers)")
    ww = (CW - 13 * 8) / 14
    for i in range(N_WEEKS):
        r, k = divmod(i, 14)
        chip(p, x0 + k * (ww + 8), 820 + r * 70, ww, 62, str(wlabel(i)), f"w{i}:plan", 26)
    T(p, x0, 1118, "First chip = week 53 of 2026 (holds Jan 1-3). Week 1 starts Mon Jan 4.", 21, "S", MD)
    label(p, x0, 1168, "Sections")
    secs = [("Goals", "12 goal sheets \u00b7 life-areas map \u00b7 someday list", "goals:map"),
            ("Projects", "24 projects \u00b7 overview + 4 notes pages each", "proj:index"),
            ("Meetings", "150 numbered pages \u00b7 agenda, actions, decisions", "meet:index"),
            ("School", "timetables \u00b7 8 courses \u00b7 exams \u00b7 100 lectures", "school:hub"),
            ("Home", "shopping \u00b7 meals \u00b7 cleaning \u00b7 packing \u00b7 contacts", "home:hub"),
            ("Notes", "600 pages \u00b7 dotted, lined, grid, blank, Cornell", "notes:hub"),
            ("Lists", "reading \u00b7 budgets \u00b7 ideas \u00b7 wins \u00b7 health", "lists:hub")]
    sw_ = (CW - 16) / 2
    for i, (t, desc, k) in enumerate(secs):
        r, cc = divmod(i, 2)
        x, y = x0 + cc * (sw_ + 16), 1184 + r * 112
        R(p, x, y, sw_, 100, 1.6, DK, r=12)
        T(p, x + 24, y + 44, t, 32, "SB")
        T(p, x + 24, y + 80, desc, 21, "S", MD)
        p.link(x, y, sw_, 100, k)
    x, y = x0 + (sw_ + 16), 1184 + 3 * 112
    R(p, x, y, sw_, 100, 1.2, LT, r=12)
    T(p, x + 24, y + 38, "Left tabs: jump anywhere, any time.", 21, "S", DK)
    T(p, x + 24, y + 66, "Top bar: where you are \u2014 tap any step.", 21, "S", DK)
    T(p, x + 24, y + 94, "Bottom bar: previous, next, sibling pages.", 21, "S", DK)


# ------------------------------------------------------------------ YEAR
YTABS = [("At a glance", "year:glance"), ("Goals", "year:goals"), ("Review", "year:review")]


def draw_glance(p):
    chrome(p, cr_q(1)[:2], sub="tap any date", tabs=YTABS, nxt=("Goals", "year:goals"))
    cw = CW / 12
    y0, rh = 266, 46
    for m in range(1, 13):
        chip(p, CX0 + (m - 1) * cw + 2, 204, cw - 4, 52, MON3[m - 1], f"m{m}:cal", 25, font="SB")
    for m in range(1, 13):
        nd = calendar.monthrange(YEAR, m)[1]
        for dd in range(1, 32):
            x, y = CX0 + (m - 1) * cw, y0 + (dd - 1) * rh
            if dd > nd:
                R(p, x, y, cw, rh, 0, 0, fill=0.9)
                continue
            d = dt.date(YEAR, m, dd)
            if d.weekday() >= 5:
                R(p, x, y, cw, rh, 0, 0, fill=0.93)
            T(p, x + 9, y + 32, str(dd), 22, "S")
            T(p, x + cw - 9, y + 30, "MTWTFSS"[d.weekday()], 15, "S", MD, "r")
            p.link(x, y, cw, rh, f"d{dkey(d)}:plan")
    c = p.c
    c.setStrokeGray(0.78)
    c.setLineWidth(1)
    for r in range(32):
        c.line(CX0, H - (y0 + r * rh), CX1, H - (y0 + r * rh))
    for k in range(13):
        c.line(CX0 + k * cw, H - y0, CX0 + k * cw, H - (y0 + 31 * rh))
    for m in range(1, 13):
        nd = calendar.monthrange(YEAR, m)[1]
        for dd in range(1, nd + 1):
            if dt.date(YEAR, m, dd).weekday() == 0 and dd > 1:
                L(p, CX0 + (m - 1) * cw, y0 + (dd - 1) * rh, CX0 + m * cw, y0 + (dd - 1) * rh, 2.4, DK)
    T(p, CX0, 1726, "Tap a date for its Plan page \u00b7 month name for its calendar \u00b7 heavy line = Monday (new week)",
      21, "S", MD)


def draw_ygoals(p):
    chrome(p, cr_q(1)[:2], sub="12 goals", tabs=YTABS, prev=("Glance", "year:glance"), nxt=("Review", "year:review"))
    T(p, CX0, 240, "Theme / word of 2027:", 28, "SB")
    L(p, CX0 + 330, 244, CX1, 244, 1.5, LT)
    colw = [70, 360, 300, 232, 72, 72, 72, 72]
    by = grid(p, CX0, 284, colw, 108, 12, ["#", "Goal", "Why it matters", "Measure of done", "Q1", "Q2", "Q3", "Q4"])
    for r in range(12):
        y = by + r * 108
        T(p, CX0 + 35, y + 62, str(r + 1), 32, "SB", INK, "c")
        p.link(CX0, y, 70, 108, f"goal:{r + 1}")
        for k in range(4):
            CB(p, CX0 + 70 + 360 + 300 + 232 + k * 72 + 22, y + 40, 28)
    T(p, CX0, 1724, "Tap a goal number to open its sheet. Tick a quarter box when that quarter's checkpoint is hit.", 21, "S", MD)


def score_block(p, x, y, w, title, names, rh=56):
    T(p, x, y, title, 26, "SB")
    return score_rows(p, x, y + 14, w, names, rh)


def draw_yreview(p):
    chrome(p, cr_q(1)[:2], sub="look back, then forward", tabs=YTABS, prev=("Goals", "year:goals"), nxt=("Q1", "q1:plan"))
    cw_ = (CW - 40) / 2
    xl, xr = CX0, CX0 + cw_ + 40
    y = 208
    y = prompt(p, xl, y, cw_, "My year in one sentence:", 2, 50)
    y = prompt(p, xl, y, cw_, "Top 5 wins I'm proud of", 5, 46, numbered=True)
    y = prompt(p, xl, y, cw_, "Biggest lessons (what did this year teach me?)", 4, 46)
    y = prompt(p, xl, y, cw_, "What I would do differently", 3, 46)
    y = prompt(p, xl, y, cw_, "What I'm letting go of", 3, 46)
    y = prompt(p, xl, y, cw_, "Moments I never want to forget", 4, 46)
    y = 208
    y = score_block(p, xr, y + 28, cw_, "How did each life area go? (1-10)", AREAS, 54) + 26
    y = prompt(p, xr, y, cw_, "People who mattered most this year", 3, 46)
    y = prompt(p, xr, y, cw_, "The biggest risk I took", 2, 46)
    y = prompt(p, xr, y, cw_, "Three commitments for next year", 3, 46, numbered=True)
    y = prompt(p, xr, y, cw_, "Word or theme for 2028:", 1, 50)


# ------------------------------------------------------------------ QUARTERS
def qtabs(q):
    return [("Plan", f"q{q}:plan"), ("Milestones", f"q{q}:miles"), ("Review", f"q{q}:review")]


def qnav(q, kind):
    prev = (f"Q{q - 1}", f"q{q - 1}:{kind}") if q > 1 else None
    nxt = (f"Q{q + 1}", f"q{q + 1}:{kind}") if q < 4 else None
    return prev, nxt


def week_cell(p, x, y, w, h, i, key, size=22):
    R(p, x, y, w, h, 1.4, DK, r=8)
    T(p, x + w / 2, y + h / 2 - 2, f"W{wlabel(i)}", size, "SB", INK, "c")
    ds = [d for d in week_days(i) if d.year == YEAR]
    T(p, x + w / 2, y + h / 2 + 20, short_date(ds[0]), 14, "S", MD, "c")
    p.link(x, y, w, h, key)


def draw_qplan(p, q):
    prev, nxt = qnav(q, "plan")
    chrome(p, cr_q(q), sub=f"{MON[3 * q - 3]} \u2013 {MON[3 * q - 1]}", tabs=qtabs(q), prev=prev, nxt=nxt)
    mw = (CW - 32) / 3
    for k in range(3):
        m = 3 * (q - 1) + k + 1
        chip(p, CX0 + k * (mw + 16), 206, mw, 70, MON[m - 1], f"m{m}:cal", 28, font="SB")
    T(p, CX0, 326, "Quarter theme:", 27, "SB")
    L(p, CX0 + 230, 330, CX1, 330, 1.5, LT)
    heading(p, CX0, 392, CW, "Objectives & key results")
    y = 414
    for o in range(3):
        T(p, CX0, y + 30, f"Objective {o + 1}", 24, "SB", MD)
        L(p, CX0 + 190, y + 32, CX1, y + 32, 1.5, DK)
        for k in range(3):
            yy = y + 32 + 44 * (k + 1)
            T(p, CX0 + 30, yy - 10, f"KR{k + 1}", 20, "S", MD)
            L(p, CX0 + 90, yy, CX1, yy, 1.3, LT)
        y += 32 + 44 * 3 + 30
    heading(p, CX0, y + 22, CW, "Weeks (tap to open)")
    ws = qweeks(q)
    n = len(ws)
    ww = (CW - 6 * (n - 1)) / n
    for k, i in enumerate(ws):
        week_cell(p, CX0 + k * (ww + 6), y + 46, ww, 72, i, f"w{i}:plan")
    y += 146
    cw_ = (CW - 40) / 2
    y1 = prompt(p, CX0, y, cw_, "Projects to move forward", 5, 44)
    y2 = prompt(p, CX0 + cw_ + 40, y, cw_, "Habits to build", 5, 44)
    prompt(p, CX0, max(y1, y2) - 6, CW, "Key dates & deadlines", 4, 42)


def draw_qmiles(p, q):
    prev, nxt = qnav(q, "miles")
    chrome(p, cr_q(q), sub="13-week milestone sheet", tabs=qtabs(q), prev=prev, nxt=nxt)
    ws = qweeks(q)
    n = len(ws)
    wcw = 60
    lw = CW - n * wcw
    y0, hh, rh = 208, 76, 80
    R(p, CX0, y0, CW, hh, 0, 0, fill=FT)
    T(p, CX0 + 16, y0 + 46, "Milestone", 22, "SB", DK)
    for k, i in enumerate(ws):
        x = CX0 + lw + k * wcw
        T(p, x + wcw / 2, y0 + 34, f"W{wlabel(i)}", 19, "SB", INK, "c")
        ds = [d for d in week_days(i) if d.year == YEAR]
        T(p, x + wcw / 2, y0 + 58, short_date(ds[0]), 12, "S", MD, "c")
        p.link(x, y0, wcw, hh, f"w{i}:plan")
    nrows = 12
    c = p.c
    c.setStrokeGray(0.55)
    c.setLineWidth(1.3)
    for r in range(nrows + 1):
        c.line(CX0, H - (y0 + hh + r * rh), CX1, H - (y0 + hh + r * rh))
    c.line(CX0, H - y0, CX1, H - y0)
    c.line(CX0, H - y0, CX0, H - (y0 + hh + nrows * rh))
    for k in range(n + 1):
        xx = CX0 + lw + k * wcw
        c.setStrokeGray(0.55 if k in (0, n) else 0.82)
        c.line(xx, H - y0, xx, H - (y0 + hh + nrows * rh))
    for r in range(nrows):
        T(p, CX0 + 14, y0 + hh + r * rh + 48, str(r + 1), 22, "SB", MD)
        L(p, CX0 + 52, y0 + hh + r * rh + 56, CX0 + lw - 14, y0 + hh + r * rh + 56, 1.3, LT)
    yb = y0 + hh + nrows * rh + 14
    T(p, CX0, yb + 18, "Shade the weeks a milestone is active; draw a diamond on its due week. Tap a week header to open it.",
      19, "S", MD)
    prompt(p, CX0, yb + 40, CW, "Dependencies, risks & decisions needed", 6, 46)


def draw_qreview(p, q):
    prev, nxt = qnav(q, "review")
    chrome(p, cr_q(q), sub="review & reset", tabs=qtabs(q), prev=prev,
           nxt=nxt if nxt else ("Year", "year:review"))
    by = grid(p, CX0, 208, [60, 480, 130, 582], 74, 3, ["#", "Objective", "Score 0-10", "What actually happened"])
    for r in range(3):
        T(p, CX0 + 30, by + r * 74 + 46, str(r + 1), 26, "SB", MD, "c")
    cw_ = (CW - 40) / 2
    xl, xr = CX0, CX0 + cw_ + 40
    y = 520
    y = prompt(p, xl, y, cw_, "Wins worth celebrating", 4, 46, numbered=True)
    y = prompt(p, xl, y, cw_, "Misses \u2014 and the real reason behind each", 4, 46)
    y = prompt(p, xl, y, cw_, "What did I learn about how I work?", 3, 46)
    y = prompt(p, xl, y, cw_, "What surprised me?", 3, 46)
    y = 520
    y = prompt(p, xr, y, cw_, "Habits that stuck / habits that slipped", 3, 46)
    y = prompt(p, xr, y, cw_, "People to thank or reconnect with", 2, 46)
    y = prompt(p, xr, y, cw_, "Adjust: what do I start, stop, continue?", 4, 46)
    y = prompt(p, xr, y, cw_, "Top 3 outcomes for next quarter", 3, 46, numbered=True)
    prompt(p, CX0, 1446, CW, "This quarter in one sentence:", 2, 50)


# ------------------------------------------------------------------ MONTHS
def mtabs(m):
    return [("Calendar", f"m{m}:cal"), ("Classic", f"m{m}:classic"), ("Plan", f"m{m}:plan"),
            ("Habits", f"m{m}:habits"), ("Review", f"m{m}:review")]


def mnav(m, kind):
    prev = (MON3[m - 2], f"m{m - 1}:{kind}") if m > 1 else None
    nxt = (MON3[m], f"m{m + 1}:{kind}") if m < 12 else None
    return prev, nxt


def month_weeks(m):
    return calendar.Calendar(0).monthdatescalendar(YEAR, m)


def draw_mcal(p, m):
    prev, nxt = mnav(m, "cal")
    chrome(p, cr_m(m), sub=f"Q{q_of(m)} \u00b7 compact with week numbers", tabs=mtabs(m), prev=prev, nxt=nxt)
    wnw = 84
    cw = (CW - wnw) / 7
    gy, rh = 252, 128
    T(p, CX0 + wnw / 2, gy - 14, "WK", 17, "SB", MD, "c")
    for k in range(7):
        T(p, CX0 + wnw + k * cw + cw / 2, gy - 14, WD3[k].upper(), 20, "SB", DK, "c")
    weeks = month_weeks(m)
    for r, wk in enumerate(weeks):
        y = gy + r * rh
        wi = widx(wk[0])
        R(p, CX0, y, wnw, rh, 1.2, MD, fill=FT)
        T(p, CX0 + wnw / 2, y + rh / 2 + 10, str(wlabel(wi)), 32, "SB", INK, "c")
        p.link(CX0, y, wnw, rh, f"w{wi}:plan")
        for k, d in enumerate(wk):
            x = CX0 + wnw + k * cw
            if d.month != m:
                R(p, x, y, cw, rh, 1.0, LT, fill=0.96)
                continue
            R(p, x, y, cw, rh, 1.2, MD, fill=WK if d.weekday() >= 5 else None)
            T(p, x + 10, y + 42, str(d.day), 32, "SB")
            p.link(x, y, 68, 60, f"d{dkey(d)}:plan")
            for j, (lab, kind) in enumerate((("N", "notes"), ("J", "journal"))):
                bx = x + cw - 94 + j * 46
                R(p, bx, y + 8, 40, 40, 1.2, DK, r=8)
                T(p, bx + 20, y + 35, lab, 20, "SB", DK, "c")
                p.link(bx, y + 8, 40, 40, f"d{dkey(d)}:{kind}")
    yb = gy + len(weeks) * rh + 40
    T(p, CX0, yb - 8, "Date = Plan \u00b7 N = Notes \u00b7 J = Journal \u00b7 week number opens that week", 20, "S", MD)
    cw_ = 600
    y = prompt(p, CX0, yb + 10, cw_, "Focus this month", 2, 50)
    y = prompt(p, CX0, y, cw_, "Top 3 priorities", 3, 50, numbered=True)
    prompt(p, CX0, y, cw_, "Key dates", int((1736 - y - 62 - 26) // 46), 46)
    prompt(p, CX0 + cw_ + 52, yb + 10, CW - cw_ - 52, "Notes", int((1736 - yb - 10 - 32 - 26) // 46), 46)


def draw_mclassic(p, m):
    prev, nxt = mnav(m, "classic")
    chrome(p, cr_m(m), sub=f"Q{q_of(m)} \u00b7 classic full-page spread", tabs=mtabs(m), prev=prev, nxt=nxt)
    weeks = month_weeks(m)
    n = len(weeks)
    cw = CW / 7
    gy = 252
    rh = (1722 - gy) / n
    for k in range(7):
        T(p, CX0 + k * cw + cw / 2, gy - 14, WD[k].upper(), 20, "SB", DK, "c")
    for r, wk in enumerate(weeks):
        for k, d in enumerate(wk):
            x, y = CX0 + k * cw, gy + r * rh
            if d.month != m:
                R(p, x, y, cw, rh, 1.0, LT, fill=0.96)
                continue
            R(p, x, y, cw, rh, 1.4, MD, fill=WK if d.weekday() >= 5 else None)
            T(p, x + 12, y + 46, str(d.day), 38, "SB")
            p.link(x, y, 76, 62, f"d{dkey(d)}:plan")
            for j, (lab, kind) in enumerate((("N", "notes"), ("J", "journal"))):
                bx = x + cw - 96 + j * 46
                R(p, bx, y + 10, 40, 40, 1.2, DK, r=8)
                T(p, bx + 20, y + 37, lab, 20, "SB", DK, "c")
                p.link(bx, y + 10, 40, 40, f"d{dkey(d)}:{kind}")


def draw_mplan(p, m):
    prev, nxt = mnav(m, "plan")
    chrome(p, cr_m(m), sub=f"Q{q_of(m)} \u00b7 monthly plan", tabs=mtabs(m), prev=prev, nxt=nxt)
    cw_ = 600
    xr = CX0 + 652
    y = prompt(p, CX0, 208, cw_, "Month theme", 1, 50)
    T(p, CX0, y + 10, "TOP PRIORITIES", 21, "SB", MD)
    y = checklist(p, CX0, y + 14, cw_, 5, 50)
    y = prompt(p, CX0, y + 10, cw_, "Goals in motion (see Annual goals)", 3, 46)
    heading(p, xr, 232, CW - 652, "Weekly focus")
    ws = [widx(wk[0]) for wk in month_weeks(m)]
    for k, i in enumerate(ws):
        yy = 258 + k * 92
        week_cell(p, xr, yy, 150, 70, i, f"w{i}:plan", 24)
        L(p, xr + 166, yy + 60, CX1, yy + 60, 1.3, LT)
        L(p, xr + 166, yy + 20, CX1, yy + 20, 1.3, LT)
    y0 = max(y, 258 + len(ws) * 92) + 8
    T(p, CX0, y0 + 20, "KEY DATES", 21, "SB", MD)
    by = grid(p, CX0, y0 + 32, [110, 490], 46, 8, None, sk=1.2)
    T(p, xr, y0 + 20, "TASKS & ERRANDS", 21, "SB", MD)
    checklist(p, xr, y0 + 34, CW - 652, 8, 46)
    prompt(p, CX0, y0 + 32 + 8 * 46 + 8, CW, "Notes", 5, 44)


def draw_mhabits(p, m):
    prev, nxt = mnav(m, "habits")
    chrome(p, cr_m(m), sub=f"Q{q_of(m)} \u00b7 habit tracker", tabs=mtabs(m), prev=prev, nxt=nxt)
    nd = calendar.monthrange(YEAR, m)[1]
    lw, tw = 290, 66
    cw = (CW - lw - tw) / nd
    y0, hh, rh, nr = 208, 72, 52, 17
    c = p.c
    for dd in range(1, nd + 1):
        d = dt.date(YEAR, m, dd)
        x = CX0 + lw + (dd - 1) * cw
        if d.weekday() >= 5:
            R(p, x, y0, cw, hh + nr * rh, 0, 0, fill=0.93)
        T(p, x + cw / 2, y0 + 30, str(dd), 17, "SB", DK, "c")
        T(p, x + cw / 2, y0 + 56, "MTWTFSS"[d.weekday()], 15, "S", MD, "c")
    R(p, CX0, y0, lw, hh, 0, 0, fill=FT)
    T(p, CX0 + 14, y0 + 46, "Habit", 22, "SB", DK)
    R(p, CX1 - tw, y0, tw, hh, 0, 0, fill=FT)
    T(p, CX1 - tw / 2, y0 + 46, "Total", 20, "SB", DK, "c")
    c.setStrokeGray(0.6)
    c.setLineWidth(1.2)
    for r in range(nr + 1):
        yy = y0 + hh + r * rh
        c.line(CX0, H - yy, CX1, H - yy)
    c.line(CX0, H - y0, CX1, H - y0)
    xs = [CX0, CX0 + lw] + [CX0 + lw + k * cw for k in range(1, nd + 1)] + [CX1]
    for xx in xs:
        c.line(xx, H - y0, xx, H - (y0 + hh + nr * rh))
    for r in range(nr):
        T(p, CX0 + 12, y0 + hh + r * rh + 34, str(r + 1), 20, "S", LT)
    y = y0 + hh + nr * rh + 22
    cw_ = (CW - 40) / 2
    y1 = prompt(p, CX0, y, cw_, "Which habit was easiest \u2014 and why?", 3, 46)
    prompt(p, CX0 + cw_ + 40, y, cw_, "Which habit needs a redesign?", 3, 46)
    prompt(p, CX0, y1 - 4, CW, "Streak to protect next month:", 1, 46)


def draw_mreview(p, m):
    prev, nxt = mnav(m, "review")
    chrome(p, cr_m(m), sub=f"Q{q_of(m)} \u00b7 monthly review", tabs=mtabs(m), prev=prev,
           nxt=nxt if nxt else ("Q4", "q4:review"))
    cw_ = (CW - 40) / 2
    xl, xr = CX0, CX0 + cw_ + 40
    y = 208
    y = prompt(p, xl, y, cw_, "Wins this month", 4, 46, numbered=True)
    y = prompt(p, xl, y, cw_, "What drained me or went off track?", 3, 46)
    y = prompt(p, xl, y, cw_, "What did I learn?", 3, 46)
    y = prompt(p, xl, y, cw_, "What am I proud of that nobody saw?", 2, 46)
    T(p, xl, y + 6, "NUMBERS", 21, "SB", MD)
    field(p, xl, y + 46, cw_, "Habits completed (%):")
    field(p, xl, y + 96, cw_, "Workouts:")
    field(p, xl, y + 146, cw_, "Spent vs. budget:")
    y = 208
    y = score_block(p, xr, y + 28, cw_, "Rate each life area (1-10)", AREAS, 52) + 26
    y = prompt(p, xr, y, cw_, "Start", 2, 46)
    y = prompt(p, xr, y, cw_, "Stop", 2, 46)
    y = prompt(p, xr, y, cw_, "Continue", 2, 46)
    prompt(p, xr, y, cw_, "Top 3 for next month", 3, 46, numbered=True)


# ------------------------------------------------------------------ WEEKS
def wtabs(i):
    return [("Plan", f"w{i}:plan"), ("Notes", f"w{i}:notes"), ("Review", f"w{i}:review")]


def wnav(i, kind):
    prev = (f"Wk {wlabel(i - 1)}", f"w{i - 1}:{kind}") if i > 0 else None
    nxt = (f"Wk {wlabel(i + 1)}", f"w{i + 1}:{kind}") if i < N_WEEKS - 1 else None
    return prev, nxt


def wsub(i):
    return f"Q{q_of(wmonth(i))} \u00b7 {MON[wmonth(i) - 1]}"


def draw_wplan(p, i):
    prev, nxt = wnav(i, "plan")
    chrome(p, cr_w(i), sub=wsub(i), tabs=wtabs(i), prev=prev, nxt=nxt)
    lw = 830
    y0, rh = 208, 218
    for k, d in enumerate(week_days(i)):
        y = y0 + k * rh
        inyear = d.year == YEAR
        wk = d.weekday() >= 5
        if wk:
            R(p, CX0, y, lw, rh, 0, 0, fill=0.95)
        L(p, CX0, y, CX0 + lw, y, 1.8, DK if inyear else LT)
        lab_ = f"{WD3[k]} {d.day}"
        T(p, CX0 + 12, y + 44, lab_, 32, "SB", INK if inyear else LT)
        T(p, CX0 + 12 + sw(lab_, 32, "SB") + 10, y + 44, MON3[d.month - 1], 22, "S", MD if inyear else LT)
        if inyear:
            for j, (lab, kind, cwid) in enumerate((("Plan", "plan", 88), ("Notes", "notes", 96), ("Journal", "journal", 110))):
                bx = CX0 + lw - 8 - 310 + [0, 96, 200][j]
                R(p, bx, y + 8, cwid, 46, 1.3, DK, r=8)
                T(p, bx + cwid / 2, y + 39, lab, 21, "S", INK, "c")
                p.link(bx, y + 8, cwid, 46, f"d{dkey(d)}:{kind}")
        else:
            T(p, CX0 + lw - 12, y + 40, "previous year" if d.year < YEAR else "next year", 20, "S", LT, "r")
        for ln in range(4):
            L(p, CX0 + 12, y + 90 + ln * 40, CX0 + lw - 12, y + 90 + ln * 40, 1.2, FT if inyear else FT)
    L(p, CX0, y0 + 7 * rh, CX0 + lw, y0 + 7 * rh, 1.8, DK)
    L(p, CX0, y0, CX0, y0 + 7 * rh, 1.8, DK)
    L(p, CX0 + lw, y0, CX0 + lw, y0 + 7 * rh, 1.8, DK)
    xr, rw = CX0 + lw + 40, CW - lw - 40
    y = prompt(p, xr, 208, rw, "Weekly focus", 3, 46)
    T(p, xr, y + 6, "MUST-DO", 21, "SB", MD)
    y = checklist(p, xr, y + 12, rw, 7, 48)
    y = prompt(p, xr, y + 8, rw, "Appointments", 5, 44)
    y = prompt(p, xr, y, rw, "Grateful for", 3, 44)
    prompt(p, xr, y, rw, "Next week prep", 2, 44)


def draw_wnotes(p, i):
    prev, nxt = wnav(i, "notes")
    chrome(p, cr_w(i), sub=wsub(i), tabs=wtabs(i), prev=prev, nxt=nxt)
    ds = week_days(i)
    cw = (CW - 6 * 8) / 7
    for k, d in enumerate(ds):
        if d.year == YEAR:
            chip(p, CX0 + k * (cw + 8), TOP + 8, cw, 46, f"{WD3[k]} {d.day}", f"d{dkey(d)}:plan", 21)
        else:
            R(p, CX0 + k * (cw + 8), TOP + 8, cw, 46, 1.0, FT, r=12)
            T(p, CX0 + k * (cw + 8) + cw / 2, TOP + 38, f"{WD3[k]} {d.day}", 21, "S", LT, "c")
    p.c.doForm("dots")


def draw_wreview(p, i):
    prev, nxt = wnav(i, "review")
    chrome(p, cr_w(i), sub=wsub(i), tabs=wtabs(i), prev=prev,
           nxt=nxt)
    cw_ = (CW - 40) / 2
    xl, xr = CX0, CX0 + cw_ + 40
    y = 208
    y = prompt(p, xl, y, cw_, "My 3 biggest wins this week", 3, 46, numbered=True)
    y = prompt(p, xl, y, cw_, "What didn't go as planned \u2014 and why?", 3, 46)
    y = prompt(p, xl, y, cw_, "What did I learn?", 3, 46)
    y = prompt(p, xl, y, cw_, "Who did I help, or who helped me?", 2, 46)
    y = prompt(p, xl, y, cw_, "What drained my energy? What gave me energy?", 3, 46)
    y = 208
    y = score_block(p, xr, y + 28, cw_, "Rate the week (1-10)", ["Energy", "Focus", "Progress", "Balance"], 54) + 24
    T(p, xr, y + 6, "NUMBERS", 21, "SB", MD)
    field(p, xr, y + 46, cw_, "Workouts:")
    field(p, xr, y + 94, cw_, "Deep-work hours:")
    field(p, xr, y + 142, cw_, "Spent:")
    y += 170
    y = prompt(p, xr, y, cw_, "Top 3 for next week", 3, 46, numbered=True)
    y = prompt(p, xr, y, cw_, "One thing to stop, one to start", 2, 46)
    prompt(p, xr, y, cw_, "Grateful for", 2, 46)


# ------------------------------------------------------------------ DAYS
JOURNAL_PROMPTS = [
    "What would make today a good day, even if everything else goes sideways?",
    "Which conversation am I avoiding, and what is the first sentence I could say?",
    "What is one thing I know now that I wish I had known a year ago?",
    "Where did I spend my energy this week that I would not spend again?",
    "Describe a small moment from the last 24 hours that deserves to be remembered.",
    "What am I pretending not to know?",
    "Who made my life easier recently, and have I told them?",
    "What does 'enough' look like for me right now?",
    "Which commitment am I keeping out of habit rather than choice?",
    "What would I attempt if I were certain I would be fine either way?",
    "What did I learn from the last time something didn't work?",
    "How do I want to feel at the end of today, and what would help?",
    "Which part of my body or mind needs attention that I keep postponing?",
    "What is one thing I can finish today that would lighten the week?",
    "What am I most curious about lately?",
    "Where am I being harder on myself than I would be on a friend?",
    "What is one boundary I should hold more kindly and more firmly?",
    "What did I do today that my future self will thank me for?",
    "Which of my habits is quietly working? Which is quietly costing me?",
    "What would a calmer version of me do next?",
    "What am I waiting for permission to do?",
    "Which relationship deserves more of my attention this month?",
    "What is the smallest next step on the thing I keep avoiding?",
    "What was the hardest decision I made recently, and what did it teach me?",
    "What do I want to be known for in my work, and is my week reflecting that?",
    "What am I grateful for that I usually take for granted?",
    "What is draining me that I could change, delegate or drop?",
    "When did I feel most like myself in the last few days?",
    "What belief about myself is worth questioning?",
    "What would make tomorrow easier if I did it tonight?",
    "What is a problem I have solved before that I can borrow from?",
    "What did I say yes to that I should have declined?",
    "What does rest look like for me, and when did I last have it?",
    "What am I proud of this week that is easy to overlook?",
    "If this month were a chapter, what would its title be?",
    "Who do I need to forgive, including myself?",
    "Which skill would pay off most if I practised it for 15 minutes a day?",
    "What is the one thing that, if done, makes everything else easier?",
    "What have I been tolerating that I no longer want to tolerate?",
    "What is one kind thing I can do for someone today?",
    "What is working in my routine that I should protect?",
    "What is a fear I can look at plainly for a minute?",
    "What did I notice today that I usually miss?",
    "How did I handle stress this week, and what would I try next time?",
    "What would I do with an extra hour every day?",
    "What question am I living with right now?",
    "Which of my goals still excites me, and which only obligates me?",
    "What is a recent mistake I can turn into a rule or a checklist?",
    "Who inspires me, and what exactly do I admire in them?",
    "What would I tell myself on the first day of this year?",
    "What is a risk worth taking soon?",
    "Where could I simplify?",
    "What do I want less of? What do I want more of?",
    "What is something I did well that I did not plan to?",
    "What am I learning about patience?",
    "How did I show up for the people around me this week?",
    "What would 'finished' look like for my biggest project?",
    "What is a place, person or practice that helps me reset?",
    "What can I let be imperfect today?",
    "What did today ask of me, and did I answer it?",
]


def dtabs(d):
    k = dkey(d)
    return [("Plan", f"d{k}:plan"), ("Notes", f"d{k}:notes"), ("Journal", f"d{k}:journal")]


def dnav(d, kind):
    i = (d - JAN1).days
    prev = nxt = None
    if i > 0:
        e = DAYS[i - 1]
        prev = (f"{WD3[e.weekday()]} {e.day}", f"d{dkey(e)}:{kind}")
    if i < 364:
        e = DAYS[i + 1]
        nxt = (f"{WD3[e.weekday()]} {e.day}", f"d{dkey(e)}:{kind}")
    return prev, nxt


def dsub(d):
    doy = (d - JAN1).days + 1
    return f"Day {doy} \u00b7 Week {wlabel(widx(d))} \u00b7 Q{q_of(d.month)}"


def draw_dplan(p, d):
    prev, nxt = dnav(d, "plan")
    chrome(p, cr_d(d), sub=dsub(d), tabs=dtabs(d), prev=prev, nxt=nxt)
    x, sw_ = CX0, 704
    T(p, x, TOP + 30, "SCHEDULE", 21, "SB", MD)
    y0, rh = 240, 83
    for k, h in enumerate(range(5, 23)):
        yy = y0 + k * rh
        L(p, x + 96, yy, x + sw_, yy, 1.5, MD)
        T(p, x + 84, yy + 30, hour12(h), 22, "S", DK, "r")
        L(p, x + 96, yy + rh / 2, x + sw_, yy + rh / 2, 1.0, FT, dash=(4, 5))
    L(p, x + 96, y0 + 18 * rh, x + sw_, y0 + 18 * rh, 1.5, MD)
    L(p, x + 96, y0, x + 96, y0 + 18 * rh, 1.5, MD)
    L(p, x + sw_, y0, x + sw_, y0 + 18 * rh, 1.5, MD)
    rx = CX0 + 744
    rw = CX1 - rx
    T(p, rx, TOP + 30, "TOP 3", 21, "SB", MD)
    y = checklist(p, rx, TOP + 40, rw, 3, 54, 30)
    T(p, rx, y + 40, "TASKS", 21, "SB", MD)
    y = checklist(p, rx, y + 48, rw, 11, 48, 28)
    T(p, rx, y + 38, "NOTES", 21, "SB", MD)
    y = lines(p, rx, y + 40, rw, 5, 44)
    y += 40
    T(p, rx, y, "WATER", 21, "SB", MD)
    for k in range(8):
        CIRC(p, rx + 118 + k * 48, y - 7, 17, 1.5, MD)
    y += 56
    for nm in ("MOOD", "ENERGY"):
        T(p, rx, y + 8, nm, 21, "SB", MD)
        for k in range(5):
            cx = rx + 130 + k * 66
            CIRC(p, cx, y, 22, 1.5, MD)
            T(p, cx, y + 7, str(k + 1), 19, "S", MD, "c")
        y += 58
    field(p, rx, y + 22, rw, "Sleep (hrs):")
    field(p, rx, y + 68, rw, "Highlight:")


def draw_dnotes(p, d):
    prev, nxt = dnav(d, "notes")
    chrome(p, cr_d(d), sub=dsub(d), tabs=dtabs(d), prev=prev, nxt=nxt)
    T(p, CX0, TOP + 42, "Topic:", 26, "SB")
    L(p, CX0 + 100, TOP + 46, CX1, TOP + 46, 1.5, LT)
    p.c.doForm("dots")


def draw_djournal(p, d):
    prev, nxt = dnav(d, "journal")
    chrome(p, cr_d(d), sub=dsub(d), tabs=dtabs(d), prev=prev, nxt=nxt)
    doy = (d - JAN1).days
    R(p, CX0, 208, CW, 128, 1.4, LT, fill=WK, r=14)
    T(p, CX0 + 22, 238, "TODAY'S PROMPT", 19, "SB", MD)
    wrap(p, CX0 + 22, 244, CW - 44, JOURNAL_PROMPTS[doy % len(JOURNAL_PROMPTS)], 29, INK, "SB", 1.25)
    y = prompt(p, CX0, 356, 700, "I'm grateful for\u2026", 3, 50, numbered=True)
    rx = CX0 + 744
    T(p, rx, 392, "MOOD", 21, "SB", MD)
    for k in range(5):
        cx = rx + 130 + k * 66
        CIRC(p, cx, 386, 22, 1.5, MD)
        T(p, cx, 393, str(k + 1), 19, "S", MD, "c")
    T(p, rx, 452, "ENERGY", 21, "SB", MD)
    for k in range(5):
        cx = rx + 130 + k * 66
        CIRC(p, cx, 446, 22, 1.5, MD)
        T(p, cx, 453, str(k + 1), 19, "S", MD, "c")
    field(p, rx, 512, CX1 - rx, "Sleep (hrs):")
    y = prompt(p, CX0, y - 2, CW, "Today's intention", 2, 50)
    T(p, CX0, y + 4, "FREE WRITE", 21, "SB", MD)
    y = lines(p, CX0, y + 8, CW, 8, 52)
    y += 20
    T(p, CX0, y + 2, "EVENING REFLECTION", 21, "SB", MD)
    y += 14
    y = prompt(p, CX0, y, CW, "What went well today?", 2, 46)
    y = prompt(p, CX0, y - 8, CW, "What did I learn?", 2, 46)
    prompt(p, CX0, y - 8, CW, "What will I do differently tomorrow?", 2, 46)


# ------------------------------------------------------------------ registration
def register():
    add("index", "2027 Planner", draw_index, tab=T_INDEX)
    add("year:glance", "2027 at a glance", draw_glance, tab=T_YEAR)
    add("year:goals", "2027 annual goals", draw_ygoals, tab=T_YEAR)
    add("year:review", "2027 annual review", draw_yreview, tab=T_YEAR)
    for q in range(1, 5):
        add(f"q{q}:plan", f"Q{q} 2027 \u00b7 Plan", partial(draw_qplan, q=q), tab=T_QTR, q=q)
        add(f"q{q}:miles", f"Q{q} 2027 \u00b7 Milestones", partial(draw_qmiles, q=q), tab=T_QTR, q=q)
        add(f"q{q}:review", f"Q{q} 2027 \u00b7 Review", partial(draw_qreview, q=q), tab=T_QTR, q=q)
    for m in range(1, 13):
        nm = MON[m - 1]
        add(f"m{m}:cal", f"{nm} 2027 \u00b7 Calendar", partial(draw_mcal, m=m), tab=T_MONTH, m=m)
        add(f"m{m}:classic", f"{nm} 2027 \u00b7 Classic", partial(draw_mclassic, m=m), tab=T_MONTH, m=m)
        add(f"m{m}:plan", f"{nm} 2027 \u00b7 Plan", partial(draw_mplan, m=m), tab=T_MONTH, m=m)
        add(f"m{m}:habits", f"{nm} 2027 \u00b7 Habits", partial(draw_mhabits, m=m), tab=T_MONTH, m=m)
        add(f"m{m}:review", f"{nm} 2027 \u00b7 Review", partial(draw_mreview, m=m), tab=T_MONTH, m=m)
    for i in range(N_WEEKS):
        base = f"Week {wlabel(i)} \u00b7 {week_range(i)} 2027"
        add(f"w{i}:plan", f"{base} \u00b7 Plan", partial(draw_wplan, i=i), tab=T_WEEK, w=i)
        add(f"w{i}:notes", f"{base} \u00b7 Notes", partial(draw_wnotes, i=i), tab=T_WEEK, w=i)
        add(f"w{i}:review", f"{base} \u00b7 Review", partial(draw_wreview, i=i), tab=T_WEEK, w=i)
    for d in DAYS:
        k = dkey(d)
        nm = f"{WD[d.weekday()]} {d.day} {MON[d.month - 1]} 2027"
        add(f"d{k}:plan", f"{nm} \u00b7 Plan", partial(draw_dplan, d=d), tab=T_DAY, d=d)
        add(f"d{k}:notes", f"{nm} \u00b7 Notes", partial(draw_dnotes, d=d), tab=T_DAY, d=d)
        add(f"d{k}:journal", f"{nm} \u00b7 Journal", partial(draw_djournal, d=d), tab=T_DAY, d=d)
