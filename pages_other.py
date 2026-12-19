"""Goals, projects, meetings, school, home, notes and lists pages."""
import math
from functools import partial

from planner_lib import *


def cr(*items):
    return [("Index", "index")] + list(items)


def seq_nav(prefix, n, lo, hi, fmt, kind=""):
    prev = (fmt(n - 1), f"{prefix}{n - 1}{kind}") if n > lo else None
    nxt = (fmt(n + 1), f"{prefix}{n + 1}{kind}") if n < hi else None
    return prev, nxt


def chip_group(p, x, y, w, title, items, per_row, h=60, size=24, gap=10):
    """Titled block of chips. items = [(label, key)]. Returns next y."""
    label(p, x, y + 20, title)
    y += 32
    cw = (w - gap * (per_row - 1)) / per_row
    for i, (lab, key) in enumerate(items):
        r, k = divmod(i, per_row)
        chip(p, x + k * (cw + gap), y + r * (h + gap), cw, h, lab, key, size)
    rows = math.ceil(len(items) / per_row)
    return y + rows * (h + gap) + 14


def contents_grid(p, n, cols, keyfmt, top=244, bottom=1732, fmt="{:03d}"):
    rows = math.ceil(n / cols)
    cw = CW / cols
    rh = (bottom - top) / rows
    c = p.c
    c.setStrokeGray(0.55)
    c.setLineWidth(1.2)
    for r in range(rows + 1):
        c.line(CX0, H - (top + r * rh), CX1, H - (top + r * rh))
    for k in range(cols + 1):
        c.line(CX0 + k * cw, H - top, CX0 + k * cw, H - (top + rows * rh))
    for k in range(n):
        r, cc = divmod(k, cols)
        x, y = CX0 + cc * cw, top + r * rh
        T(p, x + 10, y + 36, fmt.format(k + 1), 28, "SB")
        L(p, x + 10, y + rh - 18, x + cw - 10, y + rh - 18, 1.1, FT)
        p.link(x, y, cw, rh, keyfmt(k + 1))


# ================================================================== GOALS
GTABS = None


def draw_gmap(p):
    chrome(p, cr(("Goals", "goals:map")), sub="life areas \u00b7 12 goals \u00b7 someday")
    cx, cy, R0 = CX0 + CW / 2, 486, 215
    for k in range(1, 6):
        CIRC(p, cx, cy, R0 * k / 5, 1.3, LT if k < 5 else MD)
    for k in range(8):
        a = math.radians(90 - 45 * k)
        L(p, cx, cy, cx + R0 * math.cos(a), cy - R0 * math.sin(a), 1.3, LT)
    for k, nm in enumerate(AREAS):
        a = math.radians(90 - 45 * k - 22.5)
        lx, ly = cx + (R0 + 34) * math.cos(a), cy - (R0 + 34) * math.sin(a)
        al = "l" if math.cos(a) > 0.3 else ("r" if math.cos(a) < -0.3 else "c")
        T(p, lx, ly + 8, nm, 25, "SB", INK, al)
    wrap(p, CX0, 250, 250, "Shade each wedge outward: every ring is 2 points (centre 0, edge 10). Rate today, then again each quarter.",
         20, MD)
    wrap(p, CX1 - 250, 250, 250, "Look for the shortest wedge. That is where the next goal probably belongs.", 20, MD)
    y = 790
    label(p, CX0, y, "12 goal sheets (tap a number)")
    half = CW / 2 - 16
    for g in range(12):
        col, r = divmod(g, 6)
        x = CX0 + col * (half + 32)
        yy = y + 16 + r * 62
        chip(p, x, yy, 62, 50, f"{g + 1:02d}", f"goal:{g + 1}", 24, font="SB")
        L(p, x + 76, yy + 40, x + half, yy + 40, 1.3, LT)
    chip(p, CX0, y + 16 + 6 * 62 + 4, CW, 56, "Someday / maybe list  \u203a", "goals:someday", 26)
    y2 = y + 16 + 6 * 62 + 82
    by = grid(p, CX0, y2, [220, 110, 110, CW - 440], 48, 8, ["Life area", "Today", "Target", "One action that closes the gap"])
    for r, nm in enumerate(AREAS):
        T(p, CX0 + 12, by + r * 48 + 33, nm, 23)
    T(p, CX0, by + 8 * 48 + 36, "Biggest imbalance right now:", 24, "SB")
    L(p, CX0 + 330, by + 8 * 48 + 40, CX1, by + 8 * 48 + 40, 1.4, LT)


def draw_goal(p, n):
    prev, nxt = seq_nav("goal:", n, 1, 12, lambda k: f"Goal {k:02d}")
    chrome(p, cr(("Goals", "goals:map"), (f"Goal {n:02d}", f"goal:{n}")), sub="goal sheet",
           tabs=[("Map", "goals:map"), ("Someday", "goals:someday")], prev=prev, nxt=nxt)
    y = prompt(p, CX0, 202, CW, "My goal, in one clear sentence", 2, 50)
    label(p, CX0, y - 8, "Life area")
    colw = CW / 4
    for k, nm in enumerate(AREAS):
        r, cc = divmod(k, 4)
        CB(p, CX0 + cc * colw, y + 8 + r * 44, 26)
        T(p, CX0 + cc * colw + 38, y + 29 + r * 44, nm, 23)
    y += 104
    y = prompt(p, CX0, y, CW, "Why does this matter to me?", 3, 46)
    y = prompt(p, CX0, y, CW, "How will I know it's done? (measurable)", 2, 46)
    field(p, CX0, y + 22, CW / 2 - 20, "Deadline:")
    field(p, CX0 + CW / 2 + 20, y + 22, CW / 2 - 20, "Accountable to:")
    y += 50
    by = grid(p, CX0, y, [110, CW - 110 - 90, 90], 60, 4, ["Quarter", "Milestone", "Done"])
    for q in range(4):
        T(p, CX0 + 55, by + q * 60 + 40, f"Q{q + 1}", 26, "SB", DK, "c")
        p.link(CX0, by + q * 60, 110, 60, f"q{q + 1}:miles")
        CB(p, CX1 - 59, by + q * 60 + 16, 28)
    y = by + 4 * 60 + 24
    y = prompt(p, CX0, y, CW, "Habits and weekly actions that will get me there", 3, 44)
    y = prompt(p, CX0, y, CW, "Obstacles \u2014 and my if-then plan for each", 3, 44)
    T(p, CX0, y + 8, "PROGRESS", 21, "SB", MD)
    bw = (CW - 150) / 10
    for k in range(10):
        R(p, CX0 + 150 + k * bw, y - 14, bw - 6, 40, 1.5, MD, r=6)
        T(p, CX0 + 150 + k * bw + (bw - 6) / 2, y + 14, f"{(k + 1) * 10}%", 15, "S", MD, "c")


def draw_someday(p):
    chrome(p, cr(("Goals", "goals:map"), ("Someday", "goals:someday")), sub="ideas that aren't ready yet",
           tabs=[("Map", "goals:map"), ("Someday", "goals:someday")], prev=("Goal 12", "goal:12"))
    by = grid(p, CX0, 206, [70, 760, 250, 172], 52, 28, ["\u2610", "Someday / maybe", "Category", "Revisit"])
    for r in range(28):
        CB(p, CX0 + 22, by + r * 52 + 12, 28)


# ================================================================== PROJECTS
def ptabs(n):
    return [("Overview", f"proj:{n}:ov")] + [(f"Notes {k}", f"proj:{n}:n{k}") for k in range(1, 5)]


def draw_pindex(p):
    chrome(p, cr(("Projects", "proj:index")), sub="24 projects")
    nw = (CW - 60 - 430 - 160) / 4
    colw = [60, 430, 160] + [nw] * 4
    rh = 61
    by = grid(p, CX0, 206, colw, rh, 24, ["#", "Project", "Overview", "Notes 1", "Notes 2", "Notes 3", "Notes 4"], hh=44)
    for r in range(24):
        y = by + r * rh
        T(p, CX0 + 30, y + 40, str(r + 1), 24, "SB", MD, "c")
        chip(p, CX0 + 60 + 430 + 8, y + 8, 144, 45, "Open", f"proj:{r + 1}:ov", 22, font="SB")
        for k in range(4):
            chip(p, CX0 + 650 + k * nw + 8, y + 8, nw - 16, 45, f"N{k + 1}", f"proj:{r + 1}:n{k + 1}", 22)


def draw_pov(p, n):
    prev, nxt = seq_nav("proj:", n, 1, 24, lambda k: f"Project {k}", ":ov")
    chrome(p, cr(("Projects", "proj:index"), (f"Project {n:02d}", f"proj:{n}:ov")), sub="overview", tabs=ptabs(n),
           prev=prev, nxt=nxt)
    field(p, CX0, 238, CW, "Project:", 28)
    y = prompt(p, CX0, 260, CW, "Outcome \u2014 what does 'done' look like?", 2, 48)
    field(p, CX0, y + 18, 520, "Deadline:")
    field(p, CX0 + 560, y + 18, CW - 560, "Stakeholders:")
    y += 40
    T(p, CX0, y + 22, "STATUS", 21, "SB", MD)
    for k, nm in enumerate(["Not started", "Active", "Blocked", "Done"]):
        x = CX0 + 130 + k * 250
        CB(p, x, y + 2, 28)
        T(p, x + 40, y + 25, nm, 24)
    y += 56
    by = grid(p, CX0, y, [60, CW - 60 - 200 - 90, 200, 90], 54, 6, ["#", "Milestone", "Due", "Done"])
    for r in range(6):
        T(p, CX0 + 30, by + r * 54 + 36, str(r + 1), 22, "SB", MD, "c")
        CB(p, CX1 - 59, by + r * 54 + 13, 28)
    y = by + 6 * 54 + 26
    T(p, CX0, y, "TASKS", 21, "SB", MD)
    half = CW / 2 - 20
    checklist(p, CX0, y + 6, half, 8, 46)
    y2 = checklist(p, CX0 + half + 40, y + 6, half, 8, 46)
    y = prompt(p, CX0, y2 + 8, CW, "Resources & links", 2, 44)
    y = prompt(p, CX0, y, CW, "Risks & open questions", 2, 44)
    prompt(p, CX0, y, CW, "Next action", 1, 44)


def draw_pnotes(p, n, k):
    prev = (f"Notes {k - 1}", f"proj:{n}:n{k - 1}") if k > 1 else ("Overview", f"proj:{n}:ov")
    nxt = (f"Notes {k + 1}", f"proj:{n}:n{k + 1}") if k < 4 else None
    chrome(p, cr(("Projects", "proj:index"), (f"Project {n:02d}", f"proj:{n}:ov"), (f"Notes {k}", p.spec["key"])),
           sub="dot grid", tabs=ptabs(n), prev=prev, nxt=nxt)
    T(p, CX0, TOP + 42, "Topic:", 26, "SB")
    L(p, CX0 + 100, TOP + 46, CX1, TOP + 46, 1.5, LT)
    p.c.doForm("dots")


# ================================================================== MEETINGS
def draw_mindex(p):
    chrome(p, cr(("Meetings", "meet:index")), sub="150 pages \u00b7 tap a number")
    T(p, CX0, 230, "Jot the topic in each box so you can find it later.", 22, "S", MD)
    contents_grid(p, 150, 10, lambda k: f"meet:{k}", top=244, bottom=1734)


def draw_meeting(p, n):
    prev, nxt = seq_nav("meet:", n, 1, 150, lambda k: f"No. {k:03d}")
    chrome(p, cr(("Meetings", "meet:index"), (f"No. {n:03d}", f"meet:{n}")), sub="agenda \u00b7 notes \u00b7 actions",
           tabs=[("Contents", "meet:index")], prev=prev, nxt=nxt)
    field(p, CX0, 234, CW, "Meeting:", 27)
    field(p, CX0, 290, 380, "Date:")
    field(p, CX0 + 410, 290, 330, "Time:")
    field(p, CX0 + 770, 290, CW - 770, "Where / link:")
    field(p, CX0, 346, CW, "Attendees:")
    L(p, CX0, 392, CX1, 392, 1.3, LT)
    lw, rw = 700, CW - 740
    xr = CX0 + 740
    y = prompt(p, CX0, 400, lw, "Agenda", 5, 44, numbered=True)
    y = prompt(p, CX0, y - 6, lw, "Discussion notes", 11, 44)
    y2 = prompt(p, xr, 400, rw, "Decisions made", 6, 44, numbered=True)
    y2 = prompt(p, xr, y2 - 6, rw, "Parking lot", 3, 44)
    y2 = prompt(p, xr, y2 - 6, rw, "Numbers, links, references", 4, 44)
    y0 = max(y, y2) - 4
    T(p, CX0, y0 + 16, "ACTION ITEMS", 21, "SB", MD)
    by = grid(p, CX0, y0 + 26, [70, CW - 70 - 250 - 230, 250, 230], 48, 5, ["\u2610", "Action", "Owner", "Due"], hh=42)
    for r in range(5):
        CB(p, CX0 + 21, by + r * 48 + 10, 28)
    field(p, CX0, by + 5 * 48 + 40, CW, "Next meeting:")


# ================================================================== SCHOOL
def scr(*items):
    return cr(("School", "school:hub"), *items)


def draw_shub(p):
    chrome(p, scr(), sub="timetables \u00b7 courses \u00b7 lectures")
    y = 212
    y = chip_group(p, CX0, y, CW, "Timetables", [(f"Semester {k}", f"school:tt{k}") for k in (1, 2)], 2)
    y = chip_group(p, CX0, y, CW, "Course sheets", [(f"Course {k}", f"school:course{k}") for k in range(1, 9)], 4)
    y = chip_group(p, CX0, y, CW, "Assignments", [(f"Page {k}", f"school:assign{k}") for k in range(1, 5)], 4)
    y = chip_group(p, CX0, y, CW, "Exams", [(f"Page {k}", f"school:exam{k}") for k in (1, 2)], 2)
    y = chip_group(p, CX0, y, CW, "Study plans", [(f"Course {k}", f"school:study{k}") for k in range(1, 9)], 4)
    y = chip_group(p, CX0, y, CW, "Grades", [(f"Semester {k}", f"school:grades{k}") for k in (1, 2)], 2)
    y = chip_group(p, CX0, y, CW, "Cornell lectures", [("Contents \u2014 100 lecture pages", "lec:index")], 1)
    y = prompt(p, CX0, y + 6, CW, "What I want from this term", 3, 44)
    prompt(p, CX0, y, CW, "Habits to protect while studying", 2, 44)


def draw_tt(p, n):
    chrome(p, scr((f"Timetable {n}", p.spec["key"])), sub=f"semester {n}",
           tabs=[("Semester 1", "school:tt1"), ("Semester 2", "school:tt2")],
           prev=None if n == 1 else ("Sem 1", "school:tt1"), nxt=("Course 1", "school:course1") if n == 2 else ("Sem 2", "school:tt2"))
    field(p, CX0, 234, 600, "Semester dates:")
    field(p, CX0 + 640, 234, CW - 640, "Week type:")
    cols = [120] + [(CW - 120) / 6] * 6
    rh = 106
    by = grid(p, CX0, 252, cols, rh, 12, ["", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"], hh=46)
    for r, h in enumerate(range(7, 19)):
        T(p, CX0 + 108, by + r * rh + 30, hour12(h), 22, "S", DK, "r")
        L(p, CX0 + 120, by + r * rh + rh / 2, CX1, by + r * rh + rh / 2, 1, FT, dash=(4, 5))


def draw_course(p, n):
    prev, nxt = seq_nav("school:course", n, 1, 8, lambda k: f"Course {k}")
    chrome(p, scr((f"Course {n}", p.spec["key"])), sub="course sheet",
           tabs=[("Sheet", p.spec["key"]), ("Study plan", f"school:study{n}"), ("Lectures", "lec:index"),
                 ("Assignments", "school:assign1")], prev=prev, nxt=nxt)
    field(p, CX0, 236, CW, "Course:", 28)
    field(p, CX0, 290, 760, "Code:")
    field(p, CX0 + 800, 290, CW - 800, "Credits:")
    field(p, CX0, 344, 760, "Instructor:")
    field(p, CX0 + 800, 344, CW - 800, "Room:")
    field(p, CX0, 398, 760, "Email:")
    field(p, CX0 + 800, 398, CW - 800, "Office hrs:")
    field(p, CX0, 452, CW, "Lecture times:")
    T(p, CX0, 512, "GRADING", 21, "SB", MD)
    by = grid(p, CX0, 522, [70, 640, 270, 272], 50, 5, ["#", "Component", "Weight %", "Score"], hh=42)
    for r in range(5):
        T(p, CX0 + 35, by + r * 50 + 34, str(r + 1), 22, "SB", MD, "c")
    y = prompt(p, CX0, by + 5 * 50 + 22, CW, "Textbook, readings & resources", 2, 44)
    T(p, CX0, y + 4, "SYLLABUS TOPICS", 21, "SB", MD)
    half = CW / 2 - 20
    checklist(p, CX0, y + 10, half, 6, 46)
    y = checklist(p, CX0 + half + 40, y + 10, half, 6, 46)
    prompt(p, CX0, y + 6, CW, "Key dates & reminders", 3, 44)


def draw_assign(p, n):
    prev, nxt = seq_nav("school:assign", n, 1, 4, lambda k: f"Page {k}")
    chrome(p, scr((f"Assignments {n}", p.spec["key"])), sub=f"page {n} of 4", prev=prev,
           nxt=nxt if nxt else ("Exams 1", "school:exam1"))
    colw = [56, 230, 520, 170, 110, CW - 1086]
    by = grid(p, CX0, 206, colw, 58, 24, ["#", "Course", "Assignment", "Due", "Weight", "Status"], hh=46)
    for r in range(24):
        T(p, CX0 + 28, by + r * 58 + 38, str((n - 1) * 24 + r + 1), 21, "S", MD, "c")
        sx = CX0 + sum(colw[:5])
        CB(p, sx + 20, by + r * 58 + 15, 28)
        T(p, sx + 56, by + r * 58 + 36, "started", 15, "S", LT)
        CB(p, sx + 130, by + r * 58 + 15, 28)
        T(p, sx + 166, by + r * 58 + 36, "done", 15, "S", LT) if sx + 200 < CX1 else None


def draw_exam(p, n):
    prev, nxt = seq_nav("school:exam", n, 1, 2, lambda k: f"Page {k}")
    chrome(p, scr((f"Exams {n}", p.spec["key"])), sub=f"page {n} of 2", prev=prev if prev else ("Assign 4", "school:assign4"),
           nxt=nxt if nxt else ("Study 1", "school:study1"))
    colw = [230, 300, 170, 150, 190, CW - 1040]
    by = grid(p, CX0, 206, colw, 64, 10, ["Course", "Exam", "Date", "Time", "Room", "Weight"], hh=46)
    y = by + 10 * 64 + 28
    T(p, CX0, y, "STUDY CHECKLIST", 21, "SB", MD)
    half = CW / 2 - 20
    checklist(p, CX0, y + 6, half, 6, 46)
    y2 = checklist(p, CX0 + half + 40, y + 6, half, 6, 46)
    y = prompt(p, CX0, y2 + 10, CW, "Exam-day plan (what to bring, when to leave, how to start)", 3, 44)
    prompt(p, CX0, y, CW, "What I would change next time", 2, 44)


def draw_study(p, n):
    prev, nxt = seq_nav("school:study", n, 1, 8, lambda k: f"Course {k}")
    chrome(p, scr((f"Course {n}", f"school:course{n}")), sub="study plan",
           tabs=[("Sheet", f"school:course{n}"), ("Study plan", p.spec["key"]), ("Lectures", "lec:index"),
                 ("Assignments", "school:assign1")],
           prev=prev if prev else ("Exams 2", "school:exam2"), nxt=nxt if nxt else ("Grades 1", "school:grades1"))
    field(p, CX0, 236, CW, "Course / focus this week:", 26)
    cols = [150] + [(CW - 150) / 7] * 7
    by = grid(p, CX0, 258, cols, 100, 4, ["Block"] + WD3, hh=44)
    for r, nm in enumerate(["Morning", "Afternoon", "Evening", "Review"]):
        T(p, CX0 + 12, by + r * 100 + 56, nm, 21, "SB", DK)
    y = by + 4 * 100 + 28
    T(p, CX0, y, "TOPICS TO MASTER", 21, "SB", MD)
    half = CW / 2 - 20
    checklist(p, CX0, y + 6, half, 8, 44)
    y2 = checklist(p, CX0 + half + 40, y + 6, half, 8, 44)
    y = prompt(p, CX0, y2 + 8, CW, "Practice questions / past papers to do", 2, 44)
    prompt(p, CX0, y, CW, "Weak spots to fix first", 2, 44)


def draw_grades(p, n):
    prev, nxt = seq_nav("school:grades", n, 1, 2, lambda k: f"Sem {k}")
    chrome(p, scr((f"Grades {n}", p.spec["key"])), sub=f"semester {n}",
           prev=prev if prev else ("Study 8", "school:study8"), nxt=nxt if nxt else ("Lectures", "lec:index"))
    by = grid(p, CX0, 206, [70, 420, 160, 160, 160, CW - 970], 70, 10, ["#", "Course", "Credits", "Grade", "Points", "Notes"], hh=46)
    for r in range(10):
        T(p, CX0 + 35, by + r * 70 + 44, str(r + 1), 22, "SB", MD, "c")
    y = by + 10 * 70 + 40
    field(p, CX0, y, 580, "Semester GPA:", 28)
    field(p, CX0 + 640, y, CW - 640, "Cumulative GPA:", 28)
    y = prompt(p, CX0, y + 30, CW, "What went well this semester?", 3, 46)
    prompt(p, CX0, y, CW, "What will I do differently next semester?", 3, 46)


def draw_lec_index(p):
    chrome(p, scr(("Lectures", "lec:index")), sub="100 Cornell pages \u00b7 tap a number",
           prev=("Grades 2", "school:grades2"))
    T(p, CX0, 230, "Write the course and topic in each box.", 22, "S", MD)
    contents_grid(p, 100, 10, lambda k: f"lec:{k}", top=244, bottom=1734)


def cornell(p, row1, row2):
    """Cornell layout with two header rows (lists of (label, x_off, w))."""
    for lab, xo, w in row1:
        field(p, CX0 + xo, 236, w, lab, 25)
    for lab, xo, w in row2:
        field(p, CX0 + xo, 286, w, lab, 25)
    top, cue, summ = 312, 380, 1452
    R(p, CX0, top, CW, BOT - top, 1.8, DK)
    L(p, CX0 + cue, top, CX0 + cue, summ, 1.8, DK)
    L(p, CX0, summ, CX1, summ, 1.8, DK)
    label(p, CX0 + 14, top + 28, "Cues / questions", 18, MD)
    label(p, CX0 + cue + 14, top + 28, "Notes", 18, MD)
    label(p, CX0 + 14, summ + 28, "Summary", 18, MD)
    yy = top + 64
    while yy < summ - 10:
        L(p, CX0 + cue, yy, CX1, yy, 1.2, FT)
        yy += 52
    yy = summ + 64
    while yy < BOT - 10:
        L(p, CX0 + 10, yy, CX1 - 10, yy, 1.2, FT)
        yy += 52


def draw_lecture(p, n):
    prev, nxt = seq_nav("lec:", n, 1, 100, lambda k: f"No. {k:03d}")
    chrome(p, scr(("Lectures", "lec:index"), (f"No. {n:03d}", p.spec["key"])), sub="Cornell notes",
           tabs=[("Contents", "lec:index")], prev=prev, nxt=nxt)
    cornell(p, [("Course:", 0, 700), ("Date:", 760, CW - 760)], [("Topic:", 0, CW - 330)])
    T(p, CX1, 292, f"Lecture {n:03d}", 30, "SB", INK, "r")


# ================================================================== HOME
def hcr(*items):
    return cr(("Home", "home:hub"), *items)


def draw_hhub(p):
    chrome(p, hcr(), sub="shopping \u00b7 meals \u00b7 house \u00b7 people")
    y = 212
    y = chip_group(p, CX0, y, CW, "Shopping lists by aisle", [(f"{k:02d}", f"shop:{k}") for k in range(1, 21)], 10, 56)
    y = chip_group(p, CX0, y, CW, "Meal plans", [(MON3[k - 1], f"meal:{k}") for k in range(1, 13)], 6, 58)
    y = chip_group(p, CX0, y, CW, "Cleaning", [("Checklists", "home:clean1"), ("Room by room", "home:clean2")], 2, 58)
    y = chip_group(p, CX0, y, CW, "Maintenance", [("Home log", "home:maint1"), ("Car & equipment", "home:maint2")], 2, 58)
    y = chip_group(p, CX0, y, CW, "Packing", [("Packing list", "home:pack1"), ("Trip checklist", "home:pack2")], 2, 58)
    y = chip_group(p, CX0, y, CW, "Gifts", [("Gift tracker 1", "home:gifts1"), ("Gift tracker 2", "home:gifts2")], 2, 58)
    y = chip_group(p, CX0, y, CW, "Important dates", [("By month", "home:dates1"), ("Annual & renewals", "home:dates2")], 2, 58)
    chip_group(p, CX0, y, CW, "Contacts", [(f"Page {k}", f"home:contacts{k}") for k in range(1, 5)], 4, 58)


SHOP_CATS = ["Produce", "Bakery", "Dairy & eggs", "Meat & fish", "Frozen", "Pantry", "Snacks & drinks",
             "Household", "Personal care", "Other"]


def box_list(p, x, y, w, h, title, rows, cb=True):
    R(p, x, y, w, h, 1.6, DK, r=8)
    R(p, x, y, w, 40, 0, 0, fill=FT, r=8)
    T(p, x + 14, y + 29, title, 23, "SB")
    rh = (h - 40) / rows
    for r in range(rows):
        yy = y + 40 + r * rh
        if cb:
            CB(p, x + 14, yy + rh / 2 - 12, 24)
        L(p, x + (52 if cb else 14), yy + rh - 8, x + w - 14, yy + rh - 8, 1.1, FT)


def draw_shop(p, n):
    prev, nxt = seq_nav("shop:", n, 1, 20, lambda k: f"List {k:02d}")
    chrome(p, hcr((f"Shopping {n:02d}", p.spec["key"])), sub="by aisle", tabs=[("Home", "home:hub")], prev=prev, nxt=nxt)
    field(p, CX0, 234, 420, "Store:")
    field(p, CX0 + 450, 234, 380, "Date:")
    field(p, CX0 + 860, 234, CW - 860, "Budget:")
    bw = (CW - 24) / 2
    bh = (1736 - 258 - 4 * 10) / 5
    for k, nm in enumerate(SHOP_CATS):
        r, cc = divmod(k, 2)
        box_list(p, CX0 + cc * (bw + 24), 258 + r * (bh + 10), bw, bh, nm, 6)


def draw_meal(p, n):
    prev, nxt = seq_nav("meal:", n, 1, 12, lambda k: MON3[k - 1])
    chrome(p, hcr((f"Meal plan {MON3[n - 1]}", p.spec["key"])), sub=MON[n - 1], tabs=[("Home", "home:hub")], prev=prev, nxt=nxt)
    field(p, CX0, 234, 600, "Week of:")
    field(p, CX0 + 640, 234, CW - 640, "Budget:")
    cols = [120, 300, 300, 310, CW - 1030]
    by = grid(p, CX0, 252, cols, 112, 7, ["Day", "Breakfast", "Lunch", "Dinner", "Snacks"], hh=46)
    for r in range(7):
        T(p, CX0 + 60, by + r * 112 + 66, WD3[r], 27, "SB", INK, "c")
    y = by + 7 * 112 + 26
    half = CW / 2 - 20
    T(p, CX0, y, "PREP LIST", 21, "SB", MD)
    checklist(p, CX0, y + 6, half, 6, 46)
    y2 = prompt(p, CX0 + half + 40, y - 18, half, "Recipes to try", 5, 46)
    prompt(p, CX0, max(y2, y + 6 + 6 * 46) + 2, CW, "Notes & leftovers plan", 3, 44)


def draw_clean1(p):
    chrome(p, hcr(("Cleaning", p.spec["key"])), sub="checklists", tabs=[("Checklists", "home:clean1"), ("Room by room", "home:clean2")],
           nxt=("Rooms", "home:clean2"), prev=("Meal 12", "meal:12"))
    half = CW / 2 - 20
    blocks = [
        ("DAILY", ["Make the bed", "Wash dishes / load dishwasher", "Wipe kitchen counters", "Quick tidy of living areas",
                   "Take out trash if full", "Sweep high-traffic floors", "Reset the entryway", "One load of laundry"]),
        ("WEEKLY", ["Vacuum all floors", "Mop hard floors", "Clean bathrooms", "Change bed linen", "Dust surfaces",
                    "Wipe appliances", "Clean mirrors & glass", "Empty bins & recycling", "Water plants", "Plan next week's meals"]),
        ("MONTHLY", ["Clean the fridge", "Descale kettle & taps", "Wash windows (inside)", "Wipe doors & skirting",
                     "Declutter one drawer", "Wash bath mats & curtains", "Check pantry dates", "Clean AC filters"]),
        ("SEASONAL", ["Rotate wardrobe", "Deep-clean mattress", "Clean light fixtures & fans", "Clear storage space",
                      "Test smoke detectors", "Service AC / appliances", "Donate what's unused", "Review home insurance"]),
    ]
    for bi, (title, items) in enumerate(blocks):
        col, row = bi % 2, bi // 2
        x = CX0 + col * (half + 40)
        y = 214 + row * 760
        heading(p, x, y + 20, half, title, 26)
        for k in range(10):
            yy = y + 36 + k * 62
            CB(p, x, yy + 12, 28)
            if k < len(items):
                T(p, x + 44, yy + 34, items[k], 24)
            L(p, x + 44, yy + 50, x + half, yy + 50, 1.1, FT)


def draw_clean2(p):
    chrome(p, hcr(("Cleaning", p.spec["key"])), sub="room by room", tabs=[("Checklists", "home:clean1"), ("Room by room", "home:clean2")],
           prev=("Checklists", "home:clean1"), nxt=("Home log", "home:maint1"))
    cols = [260] + [(CW - 260) / 7] * 7
    by = grid(p, CX0, 210, cols, 96, 12, ["Room / task"] + WD3, hh=46)
    rooms = ["Kitchen", "Bathroom 1", "Bathroom 2", "Bedroom 1", "Bedroom 2", "Living room", "Entryway", "Laundry",
             "Balcony / outdoor", "Study / office", "", ""]
    for r, nm in enumerate(rooms):
        T(p, CX0 + 14, by + r * 96 + 58, nm, 24)
        for k in range(7):
            CB(p, CX0 + 260 + k * ((CW - 260) / 7) + ((CW - 260) / 7 - 30) / 2, by + r * 96 + 34, 30)


def log_table(p, title_cols, widths, rows, rh, top=206):
    return grid(p, CX0, top, widths, rh, rows, title_cols, hh=46)


def draw_maint(p, n):
    chrome(p, hcr(("Maintenance", p.spec["key"])), sub="home log" if n == 1 else "car & equipment",
           tabs=[("Home log", "home:maint1"), ("Car & equipment", "home:maint2")],
           prev=("Cleaning", "home:clean2") if n == 1 else ("Home log", "home:maint1"),
           nxt=("Car log", "home:maint2") if n == 1 else ("Packing", "home:pack1"))
    if n == 1:
        log_table(p, ["Date", "Area / item", "Work done", "Who", "Cost", "Next due"], [130, 260, 420, 190, 120, CW - 1120], 22, 64)
    else:
        log_table(p, ["Date", "Vehicle / equipment", "Service", "Mileage", "Cost", "Next due"], [130, 300, 380, 170, 120, CW - 1100], 22, 64)


def draw_pack(p, n):
    chrome(p, hcr(("Packing", p.spec["key"])), sub="packing list" if n == 1 else "trip checklist",
           tabs=[("Packing list", "home:pack1"), ("Trip checklist", "home:pack2")],
           prev=("Maintenance", "home:maint2") if n == 1 else ("Packing", "home:pack1"),
           nxt=("Checklist", "home:pack2") if n == 1 else ("Gifts", "home:gifts1"))
    if n == 1:
        field(p, CX0, 234, 640, "Trip:")
        field(p, CX0 + 680, 234, CW - 680, "Dates:")
        bw = (CW - 24) / 2
        cats = [("Clothes", 8), ("Toiletries", 8), ("Electronics & chargers", 8), ("Documents & money", 8), ("Health & medication", 6),
                ("Misc", 6)]
        ys = [258, 258 + 456 + 12, 258 + 2 * (456 + 12) - 120]
        hs = 456
        positions = [(0, 258, 456), (1, 258, 456), (0, 726, 456), (1, 726, 456), (0, 1194, 538), (1, 1194, 538)]
        for (nm, rows), (cc, y, h) in zip(cats, positions):
            box_list(p, CX0 + cc * (bw + 24), y, bw, min(h, 1736 - y), nm, rows + 2)
    else:
        heading(p, CX0, 232, CW, "Before you go", 26)
        items = ["Passport / ID valid for the trip", "Tickets & bookings saved offline", "Travel insurance", "Phone plan / data sorted",
                 "Currency & cards", "Pause mail & deliveries", "Water plants / arrange care", "Charge devices & power banks",
                 "Check in online", "Lock up & switch off appliances"]
        half = CW / 2 - 20
        for k, it in enumerate(items):
            col, r = divmod(k, 5)
            x = CX0 + col * (half + 40)
            yy = 252 + r * 56
            CB(p, x, yy + 12, 28)
            T(p, x + 44, yy + 34, it, 23)
            L(p, x + 44, yy + 48, x + half, yy + 48, 1.1, FT)
        by = grid(p, CX0, 580, [190, CW - 190 - 380, 380], 100, 9, ["Day", "Plan", "Stay / bookings"], hh=46)
        for r in range(9):
            T(p, CX0 + 14, by + r * 100 + 56, f"Day {r + 1}", 24, "SB", DK)


def draw_gifts(p, n):
    chrome(p, hcr(("Gifts", p.spec["key"])), sub=f"tracker {n} of 2", tabs=[("Tracker 1", "home:gifts1"), ("Tracker 2", "home:gifts2")],
           prev=("Packing", "home:pack2") if n == 1 else ("Tracker 1", "home:gifts1"),
           nxt=("Tracker 2", "home:gifts2") if n == 1 else ("Dates", "home:dates1"))
    colw = [230, 170, 130, 370, 110, 120, CW - 1130]
    by = grid(p, CX0, 206, colw, 62, 24, ["Person", "Occasion", "Date", "Idea", "Budget", "Bought", "Wrapped"], hh=46)
    for r in range(24):
        CB(p, CX0 + sum(colw[:5]) + 46, by + r * 62 + 17, 28)
        CB(p, CX0 + sum(colw[:6]) + (colw[6] - 28) / 2, by + r * 62 + 17, 28)


def draw_dates(p, n):
    chrome(p, hcr(("Dates", p.spec["key"])), sub="by month" if n == 1 else "annual events & renewals",
           tabs=[("By month", "home:dates1"), ("Annual", "home:dates2")],
           prev=("Gifts", "home:gifts2") if n == 1 else ("By month", "home:dates1"),
           nxt=("Annual", "home:dates2") if n == 1 else ("Contacts", "home:contacts1"))
    if n == 1:
        bw = (CW - 32) / 3
        bh = (1736 - 210 - 30) / 4
        for m in range(12):
            r, cc = divmod(m, 3)
            box_list(p, CX0 + cc * (bw + 16), 210 + r * (bh + 10), bw, bh, MON[m], 6, cb=False)
    else:
        log_table(p, ["Date", "Event / renewal", "Who / what", "Remind me"], [150, 470, 400, CW - 1020], 24, 58)


def draw_contacts(p, n):
    prev, nxt = seq_nav("home:contacts", n, 1, 4, lambda k: f"Page {k}")
    chrome(p, hcr(("Contacts", p.spec["key"])), sub=f"page {n} of 4", tabs=[(f"Page {k}", f"home:contacts{k}") for k in range(1, 5)],
           prev=prev if prev else ("Dates", "home:dates2"), nxt=nxt if nxt else ("Home", "home:hub"))
    log_table(p, ["Name", "Phone", "Email", "Address / notes"], [310, 250, 340, CW - 900], 24, 58)


# ================================================================== NOTES
NB = [("dotted", "Dotted"), ("lined", "Lined"), ("grid", "Grid"), ("blank", "Blank"), ("cornell", "Cornell")]
NB_NAME = dict(NB)
NB_N = 120


def draw_nhub(p):
    chrome(p, cr(("Notes", "notes:hub")), sub="600 pages \u00b7 5 notebooks")
    y = 212
    for b, nm in NB:
        R(p, CX0, y, CW, 262, 1.6, DK, r=14)
        # preview swatch
        px, py, pw, ph = CX0 + 22, y + 22, 190, 218
        R(p, px, py, pw, ph, 1.3, MD, fill=1.0, r=6)
        c = p.c
        if b == "dotted":
            c.setFillGray(0.45)
            for i in range(1, 5):
                for j in range(1, 6):
                    c.circle(px + i * pw / 5, H - (py + j * ph / 6), 2, stroke=0, fill=1)
        elif b == "lined":
            for j in range(1, 7):
                L(p, px + 10, py + j * ph / 7, px + pw - 10, py + j * ph / 7, 1.2, LT)
        elif b == "grid":
            for i in range(1, 5):
                L(p, px + i * pw / 5, py + 8, px + i * pw / 5, py + ph - 8, 1.1, LT)
            for j in range(1, 6):
                L(p, px + 8, py + j * ph / 6, px + pw - 8, py + j * ph / 6, 1.1, LT)
        elif b == "cornell":
            L(p, px + pw * 0.32, py + 8, px + pw * 0.32, py + ph * 0.78, 1.3, MD)
            L(p, px + 8, py + ph * 0.78, px + pw - 8, py + ph * 0.78, 1.3, MD)
        T(p, CX0 + 250, y + 100, f"{nm} notebook", 44, "SB")
        T(p, CX0 + 250, y + 146, f"120 pages  \u00b7  001 \u2013 120", 25, "S", MD)
        T(p, CX0 + 250, y + 190, "Tap for the tappable contents page \u203a", 23, "S", DK)
        p.link(CX0, y, CW, 262, f"nb:{b}:index")
        y += 280
    T(p, CX0, y + 14, "Every page links back to its contents, and the bottom bar jumps 10 pages at a time.", 22, "S", MD)


def draw_nindex(p, b):
    i = [x[0] for x in NB].index(b)
    chrome(p, cr(("Notes", "notes:hub"), (NB_NAME[b], p.spec["key"])), sub="120 pages \u00b7 tap a number",
           tabs=[(nm, f"nb:{bb}:index") for bb, nm in NB],
           prev=(NB[i - 1][1], f"nb:{NB[i - 1][0]}:index") if i > 0 else None,
           nxt=(NB[i + 1][1], f"nb:{NB[i + 1][0]}:index") if i < 4 else None)
    T(p, CX0, 230, "Jot a title in each box; tap the number to open the page.", 22, "S", MD)
    contents_grid(p, NB_N, 10, lambda k: f"note:{b}:{k}", top=244, bottom=1734)


def draw_note(p, b, n):
    nm = NB_NAME[b]
    prev, nxt = seq_nav(f"note:{b}:", n, 1, NB_N, lambda k: f"{k:03d}")
    tabs = []
    if n > 10:
        tabs.append(("\u2039 10", f"note:{b}:{n - 10}"))
    tabs.append(("Contents", f"nb:{b}:index"))
    if n <= NB_N - 10:
        tabs.append(("10 \u203a", f"note:{b}:{n + 10}"))
    chrome(p, cr(("Notes", "notes:hub"), (nm, f"nb:{b}:index"), (f"{n:03d}", p.spec["key"])), sub=f"{nm.lower()} notebook",
           tabs=tabs, prev=prev, nxt=nxt)
    if b == "cornell":
        cornell(p, [("Title:", 0, 780), ("Date:", 820, CW - 820)], [("Subject:", 0, CW)])
        return
    if b != "blank":
        T(p, CX0, TOP + 42, "Title:", 26, "SB")
        L(p, CX0 + 90, TOP + 46, CX0 + 860, TOP + 46, 1.5, LT)
        T(p, CX0 + 900, TOP + 42, "Date:", 26, "SB")
        L(p, CX0 + 990, TOP + 46, CX1, TOP + 46, 1.5, LT)
        p.c.doForm({"dotted": "dots", "lined": "lined", "grid": "grid"}[b])


# ================================================================== LISTS
def lcr(*items):
    return cr(("Lists", "lists:hub"), *items)


def draw_lhub(p):
    chrome(p, lcr(), sub="reading \u00b7 money \u00b7 ideas \u00b7 health")
    y = 212
    y = chip_group(p, CX0, y, CW, "Reading log", [(f"Page {k}", f"lists:read{k}") for k in range(1, 6)], 5, 56)
    y = chip_group(p, CX0, y, CW, "Monthly budgets", [(MON3[k - 1], f"lists:budget{k}") for k in range(1, 13)], 6, 56)
    y = chip_group(p, CX0, y, CW, "Ideas", [(f"Page {k}", f"lists:ideas{k}") for k in range(1, 7)], 6, 56)
    y = chip_group(p, CX0, y, CW, "Wins & lessons", [(f"Q{k}", f"lists:wins{k}") for k in range(1, 5)], 4, 56)
    y = chip_group(p, CX0, y, CW, "Subscriptions", [("Page 1", "lists:subs1"), ("Page 2", "lists:subs2")], 2, 56)
    y = chip_group(p, CX0, y, CW, "Workout log", [(MON3[k - 1], f"lists:workout{k}") for k in range(1, 13)], 6, 56)
    chip_group(p, CX0, y, CW, "Health log", [(MON3[k - 1], f"lists:health{k}") for k in range(1, 13)], 6, 56)


def draw_read(p, n):
    prev, nxt = seq_nav("lists:read", n, 1, 5, lambda k: f"Page {k}")
    chrome(p, lcr(("Reading log", p.spec["key"])), sub=f"page {n} of 5", tabs=[("Lists", "lists:hub")],
           prev=prev, nxt=nxt if nxt else ("Budget Jan", "lists:budget1"))
    colw = [56, 370, 250, 130, 130, 120, CW - 1056]
    by = grid(p, CX0, 206, colw, 64, 22, ["#", "Title", "Author", "Started", "Finished", "Rating", "Notes"], hh=46)
    for r in range(22):
        T(p, CX0 + 28, by + r * 64 + 40, str((n - 1) * 22 + r + 1), 20, "S", MD, "c")
    T(p, CX0, 1700, "Rating: 1-5. Use Notes for the one idea you want to keep.", 20, "S", MD)


BUDGET_CATS = ["Rent / mortgage", "Utilities", "Phone & internet", "Groceries", "Transport", "Insurance", "Healthcare",
               "Dining out", "Entertainment", "Shopping", "Education", "Subscriptions", "Travel", "Gifts & giving",
               "Debt payments", "Savings", "Investments", "Other"]


def draw_budget(p, m):
    prev, nxt = seq_nav("lists:budget", m, 1, 12, lambda k: MON3[k - 1])
    chrome(p, lcr((f"Budget {MON3[m - 1]}", p.spec["key"])), sub=MON[m - 1], tabs=[("Lists", "lists:hub")],
           prev=prev if prev else ("Reading 5", "lists:read5"), nxt=nxt if nxt else ("Ideas 1", "lists:ideas1"))
    T(p, CX0, 232, "INCOME", 21, "SB", MD)
    cw3 = [CW - 640, 320, 320]
    grid(p, CX0, 242, cw3, 46, 4, ["Source", "Planned", "Actual"], hh=42)
    T(p, CX0, 242 + 42 + 4 * 46 + 36, "EXPENSES", 21, "SB", MD)
    y = 242 + 42 + 4 * 46 + 46
    cw4 = [CW - 960, 320, 320, 320]
    by = grid(p, CX0, y, cw4, 50, len(BUDGET_CATS), ["Category", "Planned", "Actual", "Difference"], hh=42)
    for r, nm in enumerate(BUDGET_CATS):
        T(p, CX0 + 14, by + r * 50 + 34, nm, 23)
    y = by + len(BUDGET_CATS) * 50 + 44
    third = (CW - 40) / 3
    field(p, CX0, y, third, "Total income:", 23)
    field(p, CX0 + third + 20, y, third, "Total spent:", 23)
    field(p, CX0 + 2 * (third + 20), y, third, "Left over:", 23)
    prompt(p, CX0, y + 22, CW, "Notes & adjustments", 2, 42)


def draw_ideas(p, n):
    prev, nxt = seq_nav("lists:ideas", n, 1, 6, lambda k: f"Page {k}")
    chrome(p, lcr((f"Ideas {n}", p.spec["key"])), sub=f"page {n} of 6", tabs=[("Lists", "lists:hub")],
           prev=prev if prev else ("Budget Dec", "lists:budget12"), nxt=nxt if nxt else ("Wins Q1", "lists:wins1"))
    by = grid(p, CX0, 206, [60, 560, 360, CW - 980], 72, 20, ["#", "Idea", "Why it matters", "Next step"], hh=46)
    for r in range(20):
        T(p, CX0 + 30, by + r * 72 + 44, str((n - 1) * 20 + r + 1), 21, "S", MD, "c")


def draw_wins(p, q):
    prev, nxt = seq_nav("lists:wins", q, 1, 4, lambda k: f"Q{k}")
    chrome(p, lcr((f"Wins Q{q}", p.spec["key"])), sub=f"Q{q} 2027", tabs=[("Lists", "lists:hub")],
           prev=prev if prev else ("Ideas 6", "lists:ideas6"), nxt=nxt if nxt else ("Subs 1", "lists:subs1"))
    half = CW / 2 - 20
    for ci, ttl in enumerate(["Wins", "Lessons"]):
        x = CX0 + ci * (half + 40)
        heading(p, x, 232, half, ttl, 28)
        for k in range(27):
            yy = 252 + (k + 1) * 55
            L(p, x, yy, x + half, yy, 1.2, LT)
            T(p, x + 2, yy - 10, str(k + 1), 19, "S", LT)


def draw_subs(p, n):
    chrome(p, lcr((f"Subscriptions {n}", p.spec["key"])), sub=f"page {n} of 2", tabs=[("Lists", "lists:hub")],
           prev=("Wins Q4", "lists:wins4") if n == 1 else ("Subs 1", "lists:subs1"),
           nxt=("Subs 2", "lists:subs2") if n == 1 else ("Workout Jan", "lists:workout1"))
    colw = [380, 140, 130, 170, 250, CW - 1070]
    by = grid(p, CX0, 206, colw, 64, 22, ["Service", "Cost", "Cycle", "Renews", "Paid with", "Keep?"], hh=46)
    for r in range(22):
        CB(p, CX0 + sum(colw[:5]) + 30, by + r * 64 + 18, 28)
        T(p, CX0 + sum(colw[:5]) + 70, by + r * 64 + 40, "keep", 17, "S", LT)
        CB(p, CX0 + sum(colw[:5]) + 130, by + r * 64 + 18, 28) if colw[5] > 200 else None


def month_log(p, m, kind, headers, colw):
    nd = calendar.monthrange(YEAR, m)[1]
    rh = 46
    by = grid(p, CX0, 206, colw, rh, nd, headers, hh=46)
    for dd in range(1, nd + 1):
        d = dt.date(YEAR, m, dd)
        y = by + (dd - 1) * rh
        if d.weekday() >= 5:
            R(p, CX0, y, colw[0], rh, 0, 0, fill=0.93)
        T(p, CX0 + 10, y + 32, f"{WD3[d.weekday()]} {dd}", 21, "SB")
        p.link(CX0, y, colw[0], rh, f"d{dkey(d)}:plan")


def draw_workout(p, m):
    prev, nxt = seq_nav("lists:workout", m, 1, 12, lambda k: MON3[k - 1])
    chrome(p, lcr((f"Workout {MON3[m - 1]}", p.spec["key"])), sub=MON[m - 1], tabs=[("Lists", "lists:hub")],
           prev=prev if prev else ("Subs 2", "lists:subs2"), nxt=nxt if nxt else ("Health Jan", "lists:health1"))
    month_log(p, m, "w", ["Date", "Type", "Minutes", "Details (exercises, sets x reps, distance)", "Feel 1-5"],
              [120, 210, 130, CW - 120 - 210 - 130 - 150, 150])


def draw_health(p, m):
    prev, nxt = seq_nav("lists:health", m, 1, 12, lambda k: MON3[k - 1])
    chrome(p, lcr((f"Health {MON3[m - 1]}", p.spec["key"])), sub=MON[m - 1], tabs=[("Lists", "lists:hub")],
           prev=prev if prev else ("Workout Dec", "lists:workout12"), nxt=nxt if nxt else ("Lists", "lists:hub"))
    month_log(p, m, "h", ["Date", "Sleep (h)", "Water", "Steps", "Weight", "Mood", "Notes"],
              [120, 130, 120, 150, 140, 120, CW - 780])


# ================================================================== registration
def register():
    add("goals:map", "Goals \u00b7 Life areas map", draw_gmap, tab=T_GOALS)
    for n in range(1, 13):
        add(f"goal:{n}", f"Goal {n:02d} \u00b7 Sheet", partial(draw_goal, n=n), tab=T_GOALS)
    add("goals:someday", "Goals \u00b7 Someday list", draw_someday, tab=T_GOALS)

    add("proj:index", "Projects \u00b7 Index", draw_pindex, tab=T_PROJ)
    for n in range(1, 25):
        add(f"proj:{n}:ov", f"Project {n:02d} \u00b7 Overview", partial(draw_pov, n=n), tab=T_PROJ)
        for k in range(1, 5):
            add(f"proj:{n}:n{k}", f"Project {n:02d} \u00b7 Notes {k}", partial(draw_pnotes, n=n, k=k), tab=T_PROJ)

    add("meet:index", "Meetings \u00b7 Contents", draw_mindex, tab=T_MEET)
    for n in range(1, 151):
        add(f"meet:{n}", f"Meeting {n:03d}", partial(draw_meeting, n=n), tab=T_MEET)

    add("school:hub", "School \u00b7 Overview", draw_shub, tab=T_SCHOOL)
    for n in (1, 2):
        add(f"school:tt{n}", f"Timetable \u00b7 Semester {n}", partial(draw_tt, n=n), tab=T_SCHOOL)
    for n in range(1, 9):
        add(f"school:course{n}", f"Course {n} \u00b7 Sheet", partial(draw_course, n=n), tab=T_SCHOOL)
    for n in range(1, 5):
        add(f"school:assign{n}", f"Assignments \u00b7 Page {n}", partial(draw_assign, n=n), tab=T_SCHOOL)
    for n in (1, 2):
        add(f"school:exam{n}", f"Exams \u00b7 Page {n}", partial(draw_exam, n=n), tab=T_SCHOOL)
    for n in range(1, 9):
        add(f"school:study{n}", f"Study plan \u00b7 Course {n}", partial(draw_study, n=n), tab=T_SCHOOL)
    for n in (1, 2):
        add(f"school:grades{n}", f"Grades \u00b7 Semester {n}", partial(draw_grades, n=n), tab=T_SCHOOL)
    add("lec:index", "Lectures \u00b7 Contents", draw_lec_index, tab=T_SCHOOL)
    for n in range(1, 101):
        add(f"lec:{n}", f"Lecture {n:03d} \u00b7 Cornell", partial(draw_lecture, n=n), tab=T_SCHOOL)

    add("home:hub", "Home \u00b7 Overview", draw_hhub, tab=T_HOME)
    for n in range(1, 21):
        add(f"shop:{n}", f"Shopping list {n:02d}", partial(draw_shop, n=n), tab=T_HOME)
    for n in range(1, 13):
        add(f"meal:{n}", f"Meal plan {n:02d} \u00b7 {MON[n - 1]}", partial(draw_meal, n=n), tab=T_HOME)
    add("home:clean1", "Cleaning \u00b7 Checklists", draw_clean1, tab=T_HOME)
    add("home:clean2", "Cleaning \u00b7 Room by room", draw_clean2, tab=T_HOME)
    add("home:maint1", "Maintenance \u00b7 Home log", partial(draw_maint, n=1), tab=T_HOME)
    add("home:maint2", "Maintenance \u00b7 Car & equipment", partial(draw_maint, n=2), tab=T_HOME)
    add("home:pack1", "Packing \u00b7 Packing list", partial(draw_pack, n=1), tab=T_HOME)
    add("home:pack2", "Packing \u00b7 Trip checklist", partial(draw_pack, n=2), tab=T_HOME)
    add("home:gifts1", "Gifts \u00b7 Tracker 1", partial(draw_gifts, n=1), tab=T_HOME)
    add("home:gifts2", "Gifts \u00b7 Tracker 2", partial(draw_gifts, n=2), tab=T_HOME)
    add("home:dates1", "Important dates \u00b7 By month", partial(draw_dates, n=1), tab=T_HOME)
    add("home:dates2", "Important dates \u00b7 Annual & renewals", partial(draw_dates, n=2), tab=T_HOME)
    for n in range(1, 5):
        add(f"home:contacts{n}", f"Contacts \u00b7 Page {n}", partial(draw_contacts, n=n), tab=T_HOME)

    add("notes:hub", "Notes \u00b7 Five notebooks", draw_nhub, tab=T_NOTES)
    for b, nm in NB:
        add(f"nb:{b}:index", f"{nm} notebook \u00b7 Contents", partial(draw_nindex, b=b), tab=T_NOTES)
        for n in range(1, NB_N + 1):
            add(f"note:{b}:{n}", f"{nm} notebook \u00b7 {n:03d}", partial(draw_note, b=b, n=n), tab=T_NOTES)

    add("lists:hub", "Lists \u00b7 Overview", draw_lhub, tab=T_LISTS)
    for n in range(1, 6):
        add(f"lists:read{n}", f"Reading log \u00b7 Page {n}", partial(draw_read, n=n), tab=T_LISTS)
    for m in range(1, 13):
        add(f"lists:budget{m}", f"Budget \u00b7 {MON[m - 1]}", partial(draw_budget, m=m), tab=T_LISTS)
    for n in range(1, 7):
        add(f"lists:ideas{n}", f"Ideas \u00b7 Page {n}", partial(draw_ideas, n=n), tab=T_LISTS)
    for q in range(1, 5):
        add(f"lists:wins{q}", f"Wins & lessons \u00b7 Q{q}", partial(draw_wins, q=q), tab=T_LISTS)
    for n in (1, 2):
        add(f"lists:subs{n}", f"Subscriptions \u00b7 Page {n}", partial(draw_subs, n=n), tab=T_LISTS)
    for m in range(1, 13):
        add(f"lists:workout{m}", f"Workout log \u00b7 {MON[m - 1]}", partial(draw_workout, m=m), tab=T_LISTS)
    for m in range(1, 13):
        add(f"lists:health{m}", f"Health log \u00b7 {MON[m - 1]}", partial(draw_health, m=m), tab=T_LISTS)
