#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M55 scripts/10 — 全鏈審計（腳本存量、確定性、文檔覆蓋、數字漂移、斷鏈、註冊一致、殘留碼）

預註冊（跑前凍結，2026-12-19；審計腳本，不改任何上游結果）
--------------------------------------------------------------------------
[A] 存量：scripts/01–09 全在；每支有 log；計算腳本（01,02,03,04,06,08）另有 data JSON；
    註冊腳本（05,07,09）以 log ＋ register 事件為證（無 data JSON 屬設計）
[B] 確定性：每支計算腳本連跑兩次，stdout byte-identical
[C] RESULT 行（取**最後一條**）↔ data JSON total；pass == total
[D] 文檔覆蓋：9 支腳本全部被文檔引用（對照表在 docs/06 §7）；每份 docs/NN 至少引用一個 scripts/
[E] 數字漂移：docs 內數字 token（含指數，Unicode 減號歸一）↔ data 值，相對容差分級
[F] 斷鏈：md 內引用的 docs/scripts/data/logs 檔案全部存在
[G] 註冊一致：四件套 registry 塊 state/verdict ↔ register.jsonl 最後**帶 state 之**事件
[H] 殘留碼：殘留表首欄 = TZ1–TZ4；段內單字母＋數字僅外部引用；TR/ZZ/RP 雙字母碼出現

輸出：RESULT n/n PASS。
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from math import log as _log

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")
LOGS = os.path.join(ROOT, "logs")
REG = os.path.abspath(os.path.join(ROOT, "..", "..", "..", "problem_register"))
REG_JSONL = os.path.join(REG, "register.jsonl")

COMPUTE = ["01_dim_gate", "02_conservation_law", "03_identity_measurability",
           "04_closeout_audit", "06_vacuum_m0_sector_map", "08_receipts_verify",
           "12_ownership_check", "14_za2_internal", "16_za2_v11_digest"]
REGISTER = ["05_register_sync", "07_handoff_release", "09_receipts_send",
            "11_round_closeout_sync", "13_deliver", "15_zz10_deliver", "17_zz11_deliver"]

CHECKS = []


def chk(tag, cond, detail=""):
    ok = bool(cond)
    CHECKS.append({"tag": tag, "pass": ok, "detail": detail})
    print(("  PASS  " if ok else "  FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def norm(s):
    return s.replace("\u2212", "-").replace("\u00a0", " ")


NUMTOK = re.compile(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")


def tokens(txt):
    out = []
    for m in NUMTOK.finditer(norm(txt)):
        try:
            out.append(float(m.group(0)))
        except ValueError:
            pass
    return out


print("=" * 78)
print("M55 scripts/10 — 全鏈審計")
print("=" * 78)

# ---------------------------------------------------------------- [A]
print("\n[A] 腳本／日誌／數據存量")
for s in COMPUTE + REGISTER:
    sp, lp = os.path.join(HERE, s + ".py"), os.path.join(LOGS, s + ".txt")
    chk("A.%s 腳本存在" % s, os.path.exists(sp),
        "%d bytes" % (os.path.getsize(sp) if os.path.exists(sp) else 0))
    chk("A.%s log 存在且非空" % s, os.path.exists(lp) and os.path.getsize(lp) > 200,
        "%d bytes" % (os.path.getsize(lp) if os.path.exists(lp) else 0))
for s in COMPUTE:
    chk("A.%s data JSON 存在" % s, os.path.exists(os.path.join(DATA, s + ".json")), "")
for s in REGISTER:
    chk("A.%s 註冊腳本無 data JSON（設計：結果在 register）" % s,
        not os.path.exists(os.path.join(DATA, s + ".json")), "")

# ---------------------------------------------------------------- [B][C]
print("\n[B] 確定性（連跑兩次 byte-identical）＋ [C] RESULT 對齊（取最後一條）")
totals = {}
for s in COMPUTE:
    outs = []
    for _ in range(2):
        r = subprocess.run([sys.executable, os.path.join(HERE, s + ".py")],
                           capture_output=True, text=True, cwd=ROOT,
                           env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        outs.append(r.stdout)
        if r.returncode != 0:
            print("   rc=%d for %s：%s" % (r.returncode, s, r.stderr[-300:]))
    chk("B.%s byte-identical" % s,
        hashlib.sha256(outs[0].encode()).hexdigest() == hashlib.sha256(outs[1].encode()).hexdigest(),
        hashlib.sha256(outs[0].encode()).hexdigest()[:12])
    ms = re.findall(r"RESULT: (\d+)/(\d+) PASS", outs[0])
    m = ms[-1] if ms else None
    chk("C.%s 最後 RESULT n/n" % s, m is not None and m[0] == m[1],
        ("RESULT: %s/%s PASS" % m) if m else "MISSING")
    if m:
        totals[s] = int(m[1])
        d = json.loads(rd(os.path.join(DATA, s + ".json")))
        chk("C.%s data total 對齊 (%d)" % (s, int(m[1])), d["total"] == int(m[1]),
            "json total=%d" % d["total"])
chk("C.總 計算腳本檢查數 = 276（199＋27＋23＋27）", sum(totals.values()) == 276,
    "sum=%d %s" % (sum(totals.values()), totals))

# ---------------------------------------------------------------- [D]
print("\n[D] 文檔覆蓋")
docs_txt = {fn: norm(rd(os.path.join(DOCS, fn)))
            for fn in sorted(os.listdir(DOCS)) if fn.endswith(".md")}
top_txt = "".join(norm(rd(os.path.join(ROOT, fn)))
                  for fn in ("README.md", "SESSION_START.md",
                             "01_problem_record.md", "final_result.md"))
all_txt = "\n".join(docs_txt.values()) + top_txt
for s in COMPUTE + REGISTER:
    chk("D.%s 被文檔引用" % s, (s + ".py") in all_txt, "")
for i, (fn, tx) in enumerate(sorted(docs_txt.items()), 1):
    chk("D.doc%d %s 引用 ≥1 個 scripts/" % (i, fn), "scripts/" in tx, "")

# ---------------------------------------------------------------- [E]
print("\n[E] 數字漂移（docs token ↔ data 值）")
J = {s: json.loads(rd(os.path.join(DATA, s + ".json"))) for s in COMPUTE}
D1, D2, D3 = J["01_dim_gate"], J["02_conservation_law"], J["03_identity_measurability"]
J6, J8 = J["06_vacuum_m0_sector_map"], J["08_receipts_verify"]

ROWS = [
    ("01_dim_gate.md", D1["numeric"]["mono_GeV4"], 1e-3, "mono"),
    ("01_dim_gate.md", D1["numeric"]["rho_Lambda_GeV4"], 1e-3, "rho_L"),
    ("01_dim_gate.md", D1["numeric"]["N_hierarchy"], 1e-4, "N"),
    ("01_dim_gate.md", D1["numeric"]["base_3Om(1-pi/44)^2"], 1e-6, "base"),
    ("01_dim_gate.md", D1["numeric"]["ratio_rho_over_mono"], 1e-4, "ratio"),
    ("01_dim_gate.md", D1["numeric"]["rho_over_MPl4"], 1e-3, "rho/Mpl4"),
    ("01_dim_gate.md", D1["numeric"]["pred_3Om(1-pi/44)^2/N^2"], 1e-3, "pred/N2"),
    ("01_dim_gate.md", D1["numeric"]["ratio_over_N"], 1e-6, "ratio/N"),
    ("01_dim_gate.md", D1["numeric"]["mplw2_over_rho"], 1e-3, "(Mplw)2/rho"),
    ("02_conservation_law.md", D2["tick"]["t_tick_Gyr"], 1e-5, "t_tick"),
    ("02_conservation_law.md", D2["tick"]["90_ticks_Gyr"], 1e-5, "90 ticks"),
    ("03_identity_measurability.md", D3["base"], 1e-6, "base(03)"),
    ("03_identity_measurability.md", abs(_log(D3["rho_Lambda"] / D3["mono"])), 1e-5, "ln rho/mono"),
    ("05_vacuum_m0_sector_map.md", J6["inputs"]["V_Lambda"], 1e-9, "V_Lambda"),
    ("05_vacuum_m0_sector_map.md", J6["N_pred_from_V"], 1e-5, "N_pred"),
    ("05_vacuum_m0_sector_map.md", J6["N_red"], 1e-5, "N_red"),
    ("05_vacuum_m0_sector_map.md", J6["N_unred"], 1e-5, "N_unred"),
    ("05_vacuum_m0_sector_map.md", J6["M0_GeV"], 1e-5, "M0"),
    ("05_vacuum_m0_sector_map.md", J6["ratio_N_unred_over_NO38"], 1e-6, "ratio N/N_O38"),
    ("05_vacuum_m0_sector_map.md", J6["M0_over_MPl_red"], 1e-5, "M0/MPl red"),
    ("06_receipts_round2.md", J8["M30"]["log10_MPl_over_M0"], 1e-7, "log10 MPl/M0"),
    ("06_receipts_round2.md", J8["M30"]["log10_sup_reach"], 1e-6, "log10 sup reach"),
    ("06_receipts_round2.md", J8["M30"]["gap_dex"], 1e-6, "gap dex"),
    ("06_receipts_round2.md", J8["M56"]["my_rel_residual_V"], 5e-2, "rel residual"),
]
for i, (doc, val, tol, label) in enumerate(ROWS, 1):
    tv = tokens(docs_txt.get(doc, ""))
    close = [t for t in tv if abs(t - val) / max(abs(val), 1e-300) < tol]
    chk("E.%02d %s 載 %s（%.6g）" % (i, doc, label, val), bool(close),
        "matched=%s（doc tokens=%d）" % ((close[0] if close else None), len(tv)))

# ---------------------------------------------------------------- [F]
print("\n[F] 斷鏈")
refs = set()
for txt in list(docs_txt.values()) + [top_txt]:
    refs |= set(re.findall(
        r"(?:docs|scripts|data|logs)/[0-9]{2}_[A-Za-z0-9_]+\.(?:md|py|json|txt)", txt))
missing = sorted(r for r in refs if not os.path.exists(os.path.join(ROOT, r)))
chk("F.1 全部 %d 個引用檔案存在" % len(refs), not missing, "missing=%s" % missing[:6])
chk("F.2 引用涵蓋 ≥3 類目錄", len({r.split("/")[0] for r in refs}) >= 3,
    str(sorted({r.split("/")[0] for r in refs})))

# ---------------------------------------------------------------- [G]
print("\n[G] 註冊一致")
ev = []
if os.path.exists(REG_JSONL):
    with open(REG_JSONL, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            if str(e.get("pid", "")).endswith("M55"):
                ev.append(e)
chk("G.1 M55 事件數 ≥ 12", len(ev) >= 12, "events=%d" % len(ev))
with_state = [e for e in ev if e.get("state")]
last = with_state[-1] if with_state else {}
state, verdict = str(last.get("state") or ""), str(last.get("verdict") or "")
chk("G.2 register 最後帶 state 事件 = closed/negative",
    state == "closed" and verdict == "negative",
    "%s/%s @ %s kind=%s" % (state, verdict, last.get("ts", "?"), last.get("kind")))
for fn in ("01_problem_record.md", "SESSION_START.md"):
    blk = re.search(r"<!--\s*registry(.*?)-->", rd(os.path.join(ROOT, fn)), re.S)
    txt = blk.group(1) if blk else ""
    chk("G.3 %s registry 塊 state=closed" % fn,
        re.search(r"state:\s*closed", txt) is not None, "")
    chk("G.4 %s registry 塊 verdict=negative" % fn,
        re.search(r"verdict:\s*negative", txt) is not None, "")
readme_txt = norm(rd(os.path.join(ROOT, "README.md")))
chk("G.5 README 標 closed + negative",
    ("closed" in readme_txt) and ("negative" in readme_txt), "")
chk("G.6 final_result 標 negative",
    "negative" in norm(rd(os.path.join(ROOT, "final_result.md"))), "")

# ---------------------------------------------------------------- [H]
print("\n[H] 殘留碼衛生")
doc4 = docs_txt.get("04_closeout.md", "")
m4 = re.search(r"##\s*§4\s*殘留.*?(?=\n##\s*§5)", doc4, re.S)
resid = m4.group(0) if m4 else ""
codes = []
for line in resid.splitlines():
    if not line.strip().startswith("|"):
        continue
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if cells and cells[0] and cells[0] != "碼" and not set(cells[0]) <= set(":- "):
        codes.append(cells[0].replace("**", ""))
chk("H.1 殘留表首欄 = TZ1–TZ4", codes == ["TZ1", "TZ2", "TZ3", "TZ4"], str(codes))
bad = sorted(set(re.findall(r"(?<![A-Za-z0-9])[A-Z]\d(?!\d)", resid)))
chk("H.2 殘留段單字母＋數字僅外部引用（M6/N6/H2/T1）", set(bad) <= {"M6", "N6", "H2", "T1"},
    str(bad))
for tag in ("TR1", "TR2", "TR6", "ZZ1", "ZZ4", "ZZ6", "RP1", "RP5"):
    chk("H.%s 雙字母碼 %s 出現" % (tag, tag), tag in all_txt, "")

n = len(CHECKS)
p = sum(1 for c in CHECKS if c["pass"])
out = {"script": "10_full_chain_audit", "checks": CHECKS, "pass": p, "total": n,
       "compute_totals": totals, "m55_register_events": len(ev),
       "register_last_state": {"state": state, "verdict": verdict, "ts": last.get("ts")}}
with open(os.path.join(DATA, "10_full_chain_audit.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("\nRESULT: %d/%d PASS" % (p, n))
if p != n:
    raise SystemExit(1)
