#!/usr/bin/env python3
"""Independent link test: re-opens the FINISHED pdf and checks every link annotation."""
import collections
import json
import os
import re
import subprocess
import sys

import pikepdf

PDF = sys.argv[1]
MAN = sys.argv[2]
REPORT = sys.argv[3] if len(sys.argv) > 3 else None
W, H = 1404, 1872
fails = []
out = []


def log(s=""):
    print(s, flush=True)
    out.append(s)


def fail(msg):
    if len(fails) < 40:
        fails.append(msg)
    else:
        fails.append(None)


man = json.load(open(MAN))
keys = [p["key"] for p in man["pages"]]
sigs = [p["sig"] for p in man["pages"]]
kidx = {k: i for i, k in enumerate(keys)}
pdf = pikepdf.open(PDF)
N = len(pdf.pages)
log(f"pages in PDF: {N}")
if N != len(keys):
    fail(f"page count {N} != manifest {len(keys)}")

# page size
bad = [i for i, p in enumerate(pdf.pages) if [float(v) for v in p.MediaBox] != [0, 0, W, H]]
log(f"pages not exactly {W}x{H}: {len(bad)}")
if bad:
    fail(f"bad mediabox pages {bad[:5]}")

# fonts embedded
fo = subprocess.run(["pdffonts", PDF], capture_output=True, text=True).stdout.strip().splitlines()[2:]
emb = [l.split()[-5] for l in fo]
log(f"fonts: {len(fo)} ({', '.join(l.split()[0] for l in fo)}); embedded: {emb.count('yes')}/{len(fo)}")
if emb.count("yes") != len(fo):
    fail("a font is not embedded")

# text of each page
txt = subprocess.run(["pdftotext", "-enc", "UTF-8", PDF, "-"], capture_output=True).stdout.decode("utf-8")
ptxt = txt.split("\f")
if ptxt and ptxt[-1].strip() == "":
    ptxt = ptxt[:-1]
norm = lambda s: re.sub(r"\s+", " ", s)
ptxt = [norm(t) for t in ptxt]
log(f"text pages: {len(ptxt)}")
log(f"unique page titles: {len(set(sigs))} of {len(sigs)}")
if len(set(sigs)) != len(sigs):
    fail("duplicate page titles")
own_miss = [i for i in range(N) if norm(sigs[i]) not in ptxt[i]]
log(f"pages whose own title is missing from their text: {len(own_miss)}")
if own_miss:
    fail(f"own title missing e.g. {own_miss[:5]} {[sigs[i] for i in own_miss[:3]]}")

# annotations
objmap = {p.obj.objgen: i for i, p in enumerate(pdf.pages)}
total = 0
n_ext = 0
n_wrong = 0
n_sem = 0
small = 0
overlap = 0
dest_sets = []
src_dest = collections.defaultdict(set)
for i, pg in enumerate(pdf.pages):
    ml = man["links"][i]
    annots = pg.get("/Annots", [])
    if len(annots) != len(ml):
        fail(f"page {i}: {len(annots)} annots vs manifest {len(ml)}")
        dest_sets.append(set())
        continue
    rects = []
    dset = set()
    for a, (x, y, w, h, key) in zip(annots, ml):
        total += 1
        if a.get("/Subtype") != "/Link" or "/A" in a or "/URI" in a:
            n_ext += 1
            continue
        d = a.get("/Dest")
        if d is None or not isinstance(d, pikepdf.Array):
            n_wrong += 1
            fail(f"page {i}: link without page destination")
            continue
        t = objmap.get(d[0].objgen)
        if t is None or t != kidx[key]:
            n_wrong += 1
            fail(f"page {i}: link '{key}' -> page {t}, expected {kidx[key]}")
            continue
        r = [float(v) for v in a.Rect]
        exp = [x, H - (y + h), x + w, H - y]
        if any(abs(u - v) > 0.02 for u, v in zip(r, exp)):
            n_wrong += 1
            fail(f"page {i}: rect mismatch {r} vs {exp}")
        if r[0] < -0.01 or r[1] < -0.01 or r[2] > W + 0.01 or r[3] > H + 0.01:
            fail(f"page {i}: link outside page {r}")
        if (r[2] - r[0]) < 36 or (r[3] - r[1]) < 36:
            small += 1
            fail(f"page {i}: tap target too small {r[2]-r[0]:.0f}x{r[3]-r[1]:.0f} -> {key}")
        if norm(sigs[t]) not in ptxt[t]:
            n_sem += 1
            fail(f"page {i}: destination page {t} does not show its title '{sigs[t]}'")
        rects.append((r, key))
        dset.add(t)
    for a1 in range(len(rects)):
        r1 = rects[a1][0]
        for a2 in range(a1 + 1, len(rects)):
            r2 = rects[a2][0]
            ox = min(r1[2], r2[2]) - max(r1[0], r2[0])
            oy = min(r1[3], r2[3]) - max(r1[1], r2[1])
            if ox > 1 and oy > 1:
                overlap += 1
                fail(f"page {i}: overlapping links {rects[a1][1]} / {rects[a2][1]} ({ox:.0f}x{oy:.0f})")
    dest_sets.append(dset)
log(f"link annotations: {total}")
log(f"  external / non-internal: {n_ext}")
log(f"  wrong or missing destination: {n_wrong}")
log(f"  destination title mismatch: {n_sem}")
log(f"  tap targets under 36 px: {small}")
log(f"  overlapping link pairs: {overlap}")
if n_ext:
    fail("non-internal links found")
if total < 45000:
    fail(f"only {total} links")

# one-tap guarantees, computed from the PDF's own destinations
def pset(*ks):
    return {kidx[k] for k in ks}


import calendar, datetime as dt
miss = 0
for d0 in range(365):
    d = dt.date(2027, 1, 1) + dt.timedelta(d0)
    k = d.strftime("%Y%m%d")
    three = pset(f"d{k}:plan", f"d{k}:notes", f"d{k}:journal")
    for src in (f"m{d.month}:cal", f"m{d.month}:classic"):
        if not three <= dest_sets[kidx[src]]:
            miss += 1
    if kidx[f"d{k}:plan"] not in dest_sets[kidx["year:glance"]]:
        miss += 1
log(f"dates whose Plan/Notes/Journal are NOT one tap from both month calendars (or Plan from year view): {miss}")
if miss:
    fail("day pages not reachable from calendars")
for name, src, pref, n in (("notes", None, None, 600), ("meetings", "meet:index", "meet:", 150), ("lectures", "lec:index", "lec:", 100)):
    if name == "notes":
        ok = 0
        for b in ("dotted", "lined", "grid", "blank", "cornell"):
            tgt = {kidx[f"note:{b}:{i}"] for i in range(1, 121)}
            ok += len(tgt & dest_sets[kidx[f"nb:{b}:index"]])
    else:
        tgt = {kidx[f"{pref}{i}"] for i in range(1, n + 1)}
        ok = len(tgt & dest_sets[kidx[src]])
    log(f"{name}: {ok}/{n} pages one tap from their contents page")
    if ok != n:
        fail(f"{name} contents incomplete")
# sidebar: every page has the 13 tab links, first is Index
nside = 0
for i in range(N):
    if kidx["index"] not in dest_sets[i] and i != 0:
        nside += 1
log(f"pages without a link back to the Index: {nside - 0}")
if nside:
    fail("pages missing Index link")

# BFS from the index
dist = {0: 0}
q = collections.deque([0])
while q:
    u = q.popleft()
    for v in dest_sets[u]:
        if v not in dist:
            dist[v] = dist[u] + 1
            q.append(v)
log(f"pages reachable from the Index: {len(dist)}/{N}; max taps from Index: {max(dist.values())}")
if len(dist) != N:
    fail("unreachable pages")
hist = collections.Counter(dist.values())
log("  taps-from-index histogram: " + ", ".join(f"{k}: {hist[k]}" for k in sorted(hist)))

# composition
comp = collections.Counter()
for k in keys:
    if re.match(r"d\d{8}:", k): comp["day pages (" + k.split(":")[1] + ")"] += 1
    elif re.match(r"w\d+:", k): comp["week pages"] += 1
    elif re.match(r"m\d+:", k): comp["month pages"] += 1
    elif re.match(r"q\d:", k): comp["quarter pages"] += 1
    elif k.startswith("year:") or k == "index": comp["index + year pages"] += 1
    elif k.startswith("goal"): comp["goals"] += 1
    elif k.startswith("proj"): comp["projects"] += 1
    elif k.startswith("meet"): comp["meetings"] += 1
    elif k.startswith("school") or k.startswith("lec"): comp["school"] += 1
    elif k.startswith(("home", "shop", "meal")): comp["home"] += 1
    elif k.startswith(("note", "nb:")): comp["notes"] += 1
    elif k.startswith("lists"): comp["lists"] += 1
for k in sorted(comp):
    log(f"  {k}: {comp[k]}")

# date sanity
t = ptxt[kidx["d20270317:plan"]]
log("sanity: Wed 17 Mar page -> " + ("OK" if "Wednesday 17 March 2027" in t and "Week 11" in t else "WRONG"))
t = ptxt[kidx["d20270101:plan"]]
log("sanity: Fri 1 Jan page -> " + ("OK" if "Friday 1 January 2027" in t else "WRONG"))
t = ptxt[kidx["d20271231:plan"]]
log("sanity: Fri 31 Dec page -> " + ("OK" if "Friday 31 December 2027" in t and "Week 52" in t else "WRONG"))

real = [f for f in fails if f]
log("")
log("RESULT: " + ("PASS" if not fails else f"FAIL ({len(fails)} problems)"))
for f in real:
    log("  - " + f)
if REPORT:
    open(REPORT, "w").write("\n".join(out) + "\n")
sys.exit(1 if fails else 0)
