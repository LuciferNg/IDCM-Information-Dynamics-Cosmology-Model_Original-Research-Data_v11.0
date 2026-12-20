#!/usr/bin/python3
"""M42 scripts/04 — R3: enumerate routes whose OUTPUT is a diffeo class.

Scans v11 main_problems and v10 open_problems_fresh + main_problems (read-only)
for the four-dimensional-differential-topology vocabulary, and prints:

  * how many distinct owning records mention it,
  * the matching lines, so each hit can be classified by hand as
      OWNER  (the record claims a diffeo-class output)   -> T1 would bind it
      MENTION(a record notes the notion, no claim)
      NEGATIVE (record explicitly says it did NOT verify it)

Classification is printed, not asserted: the counts are the machine result.
"""
import json
import os
import re
import datetime

V11 = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
SELF = "m42_four_dim_smooth_layer"

PATTERNS = {
    "diffeo": re.compile(r"微分同胚|diffeomorph"),
    "smooth_structure": re.compile(r"光滑結構|smooth structure"),
    "cobordism": re.compile(r"cobordism|配邊"),
    "homotopy4sphere": re.compile(r"同倫四維球|homotopy 4-sphere|homotopy four-sphere"),
}

docs = []
for root in (V11, V10):
    for dirpath, dirnames, filenames in os.walk(root):
        if ".git" in dirpath or "/data" in dirpath or "/logs" in dirpath:
            continue
        for fn in filenames:
            if fn.endswith(".md"):
                docs.append(os.path.join(dirpath, fn))

hits = []
for path in docs:
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        continue
    for line_no, line in enumerate(text.splitlines(), 1):
        for tag, rx in PATTERNS.items():
            if rx.search(line):
                hits.append({"tag": tag, "path": path, "line": line_no,
                             "text": line.strip()[:200]})

# group by owning folder
def owner(path):
    rel = path[len(V11) + 1:] if path.startswith(V11) else path[len(V10) + 1:]
    parts = rel.split(os.sep)
    if parts[0] == "main_problems":
        return parts[1]
    if parts[0] == "open_problems_fresh":
        return parts[1]
    return rel

by_owner = {}
for h in hits:
    by_owner.setdefault(owner(h["path"]), []).append(h)

print("scanned %d markdown files (v11 + v10)" % len(docs))
print("total vocabulary hits: %d" % len(hits))
print("")

external = {k: v for k, v in by_owner.items() if SELF not in k}
print("owners (excluding M42 itself): %d" % len(external))
for k in sorted(external):
    print("  %-45s %d hit(s)" % (k, len(external[k])))
    for h in external[k][:4]:
        print("      [%s] line %d: %s" % (h["tag"], h["line"], h["text"][:120]))
print("")

n_ext = sum(len(v) for v in external.values())
verdict = "OWNER-ROUTES = 0" if n_ext == 0 else "manual classification required"
print("machine result: %d hit(s) outside M42 -> %s" % (n_ext, verdict))
print("note: a hit is not an owning route; every line above must be read.")
print("      T1 binds only records that CLAIM a diffeo-class output.")

out = {"docs_scanned": len(docs), "total_hits": len(hits),
       "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
       "hits_outside_M42": n_ext,
       "owners_outside": len(external),
       "by_owner": {k: [{"tag": h["tag"], "line": h["line"], "text": h["text"]}
                        for h in v] for k, v in external.items()}}
DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "04_route_scan.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)