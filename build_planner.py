#!/usr/bin/env python3
"""Build the 2027 reMarkable planner PDF (1404 x 1872 px, 1 pt = 1 px)."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pikepdf
from pikepdf import Array, Dictionary, Name, OutlineItem
from reportlab.pdfgen import canvas

import pages_other
import pages_time
from planner_lib import *

OUT = os.environ.get("PLANNER_OUT", "/mnt/user-data/outputs/Planner_2027_PaperPure.pdf")
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "_raw.pdf")
MANIFEST = os.path.join(HERE, "manifest.json")
EXPECTED_PAGES = 2451

pages_time.register()
pages_other.register()
assert len(pages) == EXPECTED_PAGES, len(pages)

t0 = time.time()
c = canvas.Canvas(RAW, pagesize=(W, H), pageCompression=1, initialFontName="S", initialFontSize=12)
c.setTitle("2027 Planner \u2013 reMarkable Paper Pure")
c.setSubject("Hyperlinked yearly planner, Monday start, 12-hour")
c.setCreator("planner generator")
make_forms(c)
all_links = []
for n, spec in enumerate(pages):
    p = Pg(c, n, spec)
    spec["fn"](p)
    c.showPage()
    all_links.append(p.links)
    if n % 250 == 0:
        print(f"  rendered {n}/{len(pages)}  {time.time() - t0:.0f}s", flush=True)
c.save()
print(f"rendered in {time.time() - t0:.0f}s", flush=True)

# ---- add link annotations (explicit page destinations)
t1 = time.time()
pdf = pikepdf.open(RAW)
pgs = pdf.pages
total = 0
for n, links in enumerate(all_links):
    arr = []
    for (x, y, w, h, key) in links:
        target = pgs[idx[key]].obj
        a = Dictionary(Type=Name.Annot, Subtype=Name.Link,
                       Rect=Array([x, H - (y + h), x + w, H - y]),
                       Border=Array([0, 0, 0]),
                       Dest=Array([target, Name.Fit]))
        arr.append(pdf.make_indirect(a))
    pgs[n].obj.Annots = Array(arr)
    total += len(arr)
print(f"{total} links added in {time.time() - t1:.0f}s", flush=True)

# ---- outline (reMarkable shows this as the table of contents)
def item(title, key):
    return OutlineItem(title, idx[key])


with pdf.open_outline() as ol:
    ol.root.append(item("Index", "index"))
    y = item(str(YEAR), "year:glance")
    y.children += [item("At a glance", "year:glance"), item("Annual goals", "year:goals"), item("Annual review", "year:review")]
    ol.root.append(y)
    qs = item("Quarters", "q1:plan")
    for q in range(1, 5):
        qi = item(f"Q{q}", f"q{q}:plan")
        qi.children += [item("Plan", f"q{q}:plan"), item("Milestones", f"q{q}:miles"), item("Review", f"q{q}:review")]
        qs.children.append(qi)
    ol.root.append(qs)
    ms = item("Months", "m1:cal")
    for m in range(1, 13):
        mi = item(MON[m - 1], f"m{m}:cal")
        mi.children += [item(t, f"m{m}:{k}") for t, k in
                        (("Calendar", "cal"), ("Classic", "classic"), ("Plan", "plan"), ("Habits", "habits"), ("Review", "review"))]
        ms.children.append(mi)
    ol.root.append(ms)
    ws = item("Weeks", "w0:plan")
    for i in range(N_WEEKS):
        wi = item(f"Week {wlabel(i)} \u00b7 {week_range(i)}", f"w{i}:plan")
        wi.children += [item("Plan", f"w{i}:plan"), item("Notes", f"w{i}:notes"), item("Review", f"w{i}:review")]
        ws.children.append(wi)
    ol.root.append(ws)
    ds = item("Days", f"d{dkey(JAN1)}:plan")
    for m in range(1, 13):
        mi = item(MON[m - 1], f"d{dkey(dt.date(YEAR, m, 1))}:plan")
        for d in DAYS:
            if d.month == m:
                mi.children.append(item(f"{WD3[d.weekday()]} {d.day}", f"d{dkey(d)}:plan"))
        ds.children.append(mi)
    ol.root.append(ds)
    for title, key in (("Goals", "goals:map"), ("Projects", "proj:index"), ("Meetings", "meet:index"), ("School", "school:hub"),
                       ("Home", "home:hub"), ("Notes", "notes:hub"), ("Lists", "lists:hub")):
        ol.root.append(item(title, key))

pdf.save(OUT, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
print(f"saved {OUT}  {os.path.getsize(OUT) / 1e6:.1f} MB  total {time.time() - t0:.0f}s", flush=True)

with open(MANIFEST, "w") as f:
    json.dump({"pages": [{"key": s["key"], "sig": s["sig"]} for s in pages], "links": all_links}, f)
os.remove(RAW)
