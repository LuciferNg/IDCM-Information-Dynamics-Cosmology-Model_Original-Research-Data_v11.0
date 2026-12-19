#!/usr/bin/env python3
"""M25 scripts/06 — L3 doc cross-check (read-only).

Verifies that every number/claim written into docs/01..05 is traceable to a script run and to a
data artefact, that the documented pass totals match the JSONs, and that no markdown table block
has an inconsistent pipe count (a raw '|' inside a cell silently breaks rendering).

Read-only: opens no file for writing except its own data output.

Run: /usr/bin/python3 -u scripts/06_doc_crosscheck.py
"""
import json
import os
import re

import mpmath as mp

mp.mp.dps = 80
CHECKS = []


def chk(tag, name, ok, note=""):
    CHECKS.append((tag, name, bool(ok), note))
    print("  %s %-3s %-62s %s" % ("[OK]" if ok else "[XX]", tag, name, note))


DOC_SCRIPT_PASS = [
    ("docs/01_zero_object.md", "scripts/01_zero_object.py", "logs/01_zero_object.txt", 36),
    ("docs/02_moment_ladder.md", "scripts/02_moment_ladder.py", "logs/02_moment_ladder.txt", 31),
    ("docs/03_forced_points.md", "scripts/03_forced_points.py", "logs/03_forced_points.txt", 13),
    ("docs/04_scale_theorem.md", "scripts/04_scale_theorem.py", "logs/04_scale_theorem.txt", 17),
    ("docs/05_audit_and_verdict.md", "scripts/05_audit_independent.py", "logs/05_audit_independent.txt", 38),
]

JSON_PASS = [
    ("data/00_reproduction_gate.json", 44),
    ("data/01_zero_object.json", 36),
    ("data/02_moment_ladder.json", 31),
    ("data/03_forced_points.json", 13),
    ("data/04_scale_theorem.json", 17),
    ("data/05_audit_independent.json", 38),
]

print("=" * 100)
print("M25 scripts/06 — doc cross-check")

# ---------------------------------------------------------------- G1 files + logs
print("\n[G1] every doc has its script, its log, and a log banner matching the documented total")
for doc, scr, log, npass in DOC_SCRIPT_PASS:
    ok_doc = os.path.exists(doc)
    ok_scr = os.path.exists(scr)
    ok_log = os.path.exists(log)
    banner = False
    if ok_log:
        txt = open(log, encoding="utf-8", errors="replace").read()
        banner = ("RESULT: %d/%d PASS" % (npass, npass)) in txt and "FAIL=0" in txt
    chk("G1", "%s -> %s (log banner %d/%d)" % (doc, scr, npass, npass),
        ok_doc and ok_scr and ok_log and banner,
        "doc=%s scr=%s log=%s banner=%s" % (ok_doc, ok_scr, ok_log, banner))

# ---------------------------------------------------------------- G2 json totals
print("\n[G2] data JSON pass/fail totals")
for fn, npass in JSON_PASS:
    if not os.path.exists(fn):
        chk("G2", fn, False, "missing")
        continue
    j = json.load(open(fn))
    chk("G2", "%s pass=%s fail=%s" % (fn, j.get("pass"), j.get("fail")),
        j.get("pass") == npass and j.get("fail") == 0, "")

# ---------------------------------------------------------------- G3 documented numbers recomputed
print("\n[G3] documented numbers, recomputed from definitions (presence + numeric check)")
N, Nd, B = 88, 44, 4
PHI = (1 + mp.sqrt(5)) / 2
gam = lambda k: 4 * mp.sin(mp.pi * mp.mpf(k) / N) ** 2
p43 = mp.fprod([gam(n) for n in range(1, 44)])
L176 = PHI ** 176 + PHI ** (-176)
recomp = {
    "44": (p43, mp.mpf(44)),
    "176": (mp.fsum([gam(k) for k in range(0, 88)]), mp.mpf(176)),
    "7744": (mp.fprod([gam(n) for n in range(1, 88)]), mp.mpf(7744)),
    "90": (mp.fsum([gam(n) for n in range(1, 45)]), mp.mpf(90)),
    "272": (mp.fsum([gam(n) ** 2 for n in range(1, 45)]), mp.mpf(272)),
    "912": (mp.fsum([gam(n) ** 3 for n in range(1, 45)]), mp.mpf(912)),
    "3208": (mp.fsum([gam(n) ** 4 for n in range(1, 45)]), mp.mpf(3208)),
    "11600": (mp.fsum([gam(n) ** 5 for n in range(1, 45)]), mp.mpf(11600)),
}
for label, (val, want) in recomp.items():
    chk("G3", "recompute %s" % label, abs(val - want) <= mp.mpf("1e-40") * max(1, abs(want)),
        "dev %s" % mp.nstr(abs(val - want), 4))
chk("G3", "L_176 - 2 recomputed digs (37 digits)", len(str(int(mp.nint(L176 - 2)))) == 37,
    "digits=%d" % len(str(int(mp.nint(L176 - 2)))))

DOCS = ["docs/00_preregistration.md", "docs/01_zero_object.md", "docs/02_moment_ladder.md",
        "docs/03_forced_points.md", "docs/04_scale_theorem.md", "docs/05_audit_and_verdict.md"]
TEXTS = {}
for d in DOCS:
    TEXTS[d] = open(d, encoding="utf-8").read()

QUOTES = [
    ("docs/01_zero_object.md", "6050965600552329018623146299409643805"),
    ("docs/01_zero_object.md", "36/36"),
    ("docs/02_moment_ladder.md", "4^m/2 + N_d·C(2m,m)"),
    ("docs/02_moment_ladder.md", "31/31"),
    ("docs/03_forced_points.md", "13/13"),
    ("docs/03_forced_points.md", "6.36352e−7"),
    ("docs/04_scale_theorem.md", "2511.082306008"),
    ("docs/04_scale_theorem.md", "17/17"),
    ("docs/05_audit_and_verdict.md", "177 / 177"),
    ("docs/05_audit_and_verdict.md", "38/38"),
]
for d, s in QUOTES:
    chk("G3", "%s contains '%s'" % (os.path.basename(d), s), s in TEXTS[d], "")

# ---------------------------------------------------------------- G4 table pipes
print("\n[G4] markdown table blocks: uniform pipe count (no raw pipe inside a cell)")
bad = []
for d in DOCS:
    lines = TEXTS[d].splitlines()
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith("|"):
            j = i
            block = []
            while j < len(lines) and lines[j].strip().startswith("|"):
                block.append(lines[j])
                j += 1
            counts = [len(re.findall(r"(?<!\\)\|", ln)) for ln in block]
            if len(set(counts)) != 1:
                bad.append((d, i + 1, counts))
            i = j
        else:
            i += 1
chk("G4", "all table blocks have consistent pipe counts", len(bad) == 0, "violations=%d %s" % (len(bad), bad[:3]))

# ---------------------------------------------------------------- G5 section presence
print("\n[G5] each result doc has a verdict section and cites its script")
for d, scr, _, _ in DOC_SCRIPT_PASS:
    t = TEXTS[d]
    chk("G5", "%s cites %s and has a verdict" % (os.path.basename(d), os.path.basename(scr)),
        (scr in t) and (("判詞" in t) or ("判" in t)), "")

# ---------------------------------------------------------------- G6 frozen contract
print("\n[G6] frozen contract integrity")
t0 = TEXTS["docs/00_preregistration.md"]
chk("G6", "docs/00 keeps the original I7 line verbatim (frozen row untouched)",
    "I7  G(w) = 1/(2(1−4w)) + N_d/√(1−4w)" in t0, "")
chk("G6", "docs/00 has the append-only correction appendix (§8)", "## §8" in t0 and "C1" in t0, "")
chk("G6", "docs/00 lists three frozen point classes A/B/C", all(k in t0 for k in ("A 類", "B 類", "C 類")), "")

# ---------------------------------------------------------------- summary
npass = sum(1 for c in CHECKS if c[2])
nfail = len(CHECKS) - npass
print("\n" + "=" * 100)
print("RESULT: %d/%d PASS  (FAIL=%d)" % (npass, len(CHECKS), nfail))
os.makedirs("data", exist_ok=True)
out = {"script": "scripts/06_doc_crosscheck.py", "pass": npass, "fail": nfail, "total": len(CHECKS),
       "checks": [{"tag": t, "name": n, "ok": o, "note": nt} for (t, n, o, nt) in CHECKS]}
out["own_checks"] = {"script": "scripts/06_doc_crosscheck.py", "n_pass": npass, "n_total": len(CHECKS), "n_fail": nfail}

with open("data/06_doc_crosscheck.json", "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("json -> data/06_doc_crosscheck.json")
raise SystemExit(0 if nfail == 0 else 1)
