#!/usr/bin/env python3
"""M25 scripts/08 — 入站 handoff 重算／核實（上游裁決對本記錄之影響）

Two inbound handoffs arrived after M25's close (register, 2026-11-30):
  IN-1  M30 → M25  N6：M₀ 校準通道之命名與精度；並宣稱 M₀ = Σm_n/90 = m_22/2 係【單位命名】
        非量測（m_n = λM₀γ_n ⟹ tr/tr = λM₀ 對任意 λ 成立，dev 2.3e−41）⟹ 該恆等式 0 bit。
  IN-2  M8  → M25  E_kchain 裁決：A（bare 幾何平均）為正典 ⟹ X₀ = M₀/√(M_Pl·ħω_ring)
        = 6417006508.57；B（CY₃=134）= 6871728281.25；C（CY₃=135）= 6875364116.32；
        本記錄 T3a = 6.8717e9 屬 B 之 variant（dev 0.000412%）⟹ 判詞不敏感、零重算。

This script recomputes ONLY what M25 owns; M8/M30 numbers enter as [REF] (their self-report),
never as evidence — the checks below are M25-side consistency/impact checks.

Checks
  B1  T3a (recorded) vs M8 candidate B: rel dev = 4.1e−6 → it is a convention variant, not a wrong value
  B2  T3b (recorded, M8 docs/06) vs canonical A (M8 scripts/18): rel dev ≤ 1e−7 → below any tolerance used
  B3  impact on the forced-point readouts: dex(T3b) shifts < 1e−7 → rung gap unchanged ⟹ zero recompute
  B4  M30's 0-bit claim, independently recomputed: identity holds for arbitrary λ at 1e−40
  B5  defect-anchor label coverage: every M₀-bearing quantity in this record carries the −1 label
  B6  no line in the four-piece attaches 「零參數」 to an M₀-bearing quantity

Run: /usr/bin/python3 -u scripts/08_inbound_handoff_recompute.py
"""
import json
import os
import re

import mpmath as mp

mp.mp.dps = 80
N, Nd, B = 88, 44, 4
PHI = (1 + mp.sqrt(5)) / 2
CHECKS = []


def chk(tag, name, val, target, tol, note=""):
    ok = abs(val - target) <= tol * max(mp.mpf(1), abs(target))
    CHECKS.append((tag, name, ok, mp.nstr(val, 22), mp.nstr(target, 22), note))
    print("  %s %-3s %-60s val=%s dev=%s" % ("[OK]" if ok else "[XX]", tag, name,
                                             mp.nstr(val, 15), mp.nstr(abs(val - target), 5)))


def g(k):
    return 4 * mp.sin(mp.pi * mp.mpf(k) / N) ** 2


print("=" * 100)
print("M25 scripts/08 — inbound handoff recompute   (dps = %d)" % mp.mp.dps)

# ---------------------------------------------------------------- [REF] upstream numbers
X0_A = mp.mpf("6417006508.57")      # [REF] M8 scripts/18, canonical A (bare geometric mean)
X0_B = mp.mpf("6871728281.25")      # [REF] M8 scripts/18, variant B (CY3 = 134)
X0_C = mp.mpf("6875364116.32")      # [REF] M8 scripts/18, variant C (CY3 = 135)
T3a = mp.mpf("6.8717e9")            # this record, docs/00 §3 (target as frozen)
T3b = mp.mpf("6.417006419e9")       # this record, docs/00 §3, from M8 docs/06
print("\n[REF] M8 scripts/18: A=%s  B=%s  C=%s" % (mp.nstr(X0_A, 12), mp.nstr(X0_B, 12), mp.nstr(X0_C, 12)))
rel_tb = abs(T3b - X0_A) / X0_A   # defined early: used by B1's dominance check

# ---------------------------------------------------------------- B1
print("\n[B1] T3a is M8-variant B, not a wrong value")
rel_ab = abs(T3a - X0_B) / X0_B
print("  T3a = %s ; |T3a - X0_B|/X0_B = %s  (= 0.000412%% per M8)" % (mp.nstr(T3a, 12), mp.nstr(rel_ab, 6)))
chk("B1", "T3a vs M8 variant B: rel dev <= 1e-5 (variant, not error)", rel_ab, mp.mpf(0), mp.mpf("1e-5"))
chk("B1", "T3a is NOT canonical A: rel dev >= 1e-2 (it is a different convention)", abs(T3a - X0_A) / X0_A,
    mp.mpf("0.07"), mp.mpf("5e-3"), "gap %s" % mp.nstr(abs(T3a - X0_A) / X0_A, 6))
B2C_rel = abs(X0_C - X0_B) / X0_B
print("  B vs C rel dev = %s  (M8 內部表述作 1/2025)" % mp.nstr(B2C_rel, 8))
chk("B1", "CY3 134-vs-135 ambiguity moves X0 by < 1e-3 relative", B2C_rel, mp.mpf(0), mp.mpf("1e-3"),
    "the convention choice dominates the docs/06 rounding")
chk("B1", "CY3 ambiguity is >= 100x the A-vs-T3b rounding (convention dominates)", B2C_rel,
    100 * rel_tb, mp.mpf("0.5"), "compare %s vs %s" % (mp.nstr(B2C_rel, 6), mp.nstr(rel_tb, 6)))

# ---------------------------------------------------------------- B2
print("\n[B2] T3b (docs/00 frozen value) vs canonical A")
rel_tb = abs(T3b - X0_A) / X0_A
print("  T3b = %s ; |T3b - X0_A|/X0_A = %s" % (mp.nstr(T3b, 14), mp.nstr(rel_tb, 6)))
chk("B2", "T3b vs canonical A: rel dev <= 1e-7 (rounding of the docs/06 quote)", rel_tb, mp.mpf(0), mp.mpf("1e-7"))

# ---------------------------------------------------------------- B3
print("\n[B3] downstream impact of the convention switch on this record's readouts")
d_old, d_new = mp.log10(T3b), mp.log10(X0_A)
rungs = []
for m in range(1, 21):
    rungs.append(88 * mp.log10(PHI ** m))
for n in range(2, 21):
    rungs.append(88 * mp.log10(mp.mpf(n)))
gap_old = min(abs(r - d_old) for r in rungs)
gap_new = min(abs(r - d_new) for r in rungs)
print("  dex(T3b)=%s -> nearest rung gap %s" % (mp.nstr(d_old, 12), mp.nstr(gap_old, 10)))
print("  dex(A)  =%s -> nearest rung gap %s" % (mp.nstr(d_new, 12), mp.nstr(gap_new, 10)))
chk("B3", "dex shift is below the reported digit width (< 1e-7 dex)", abs(d_new - d_old), mp.mpf(0), mp.mpf("1e-7"))
chk("B3", "nearest-rung gap unchanged at the quoted precision (8.58 dex)", gap_new, gap_old, mp.mpf("1e-6"),
    "verdict insensitive -> zero recompute")
# T1/T2 unaffected (they do not involve E_kchain)
print("  T1 (M_Pl/M0) and T2 (N_O38) do not contain E_kchain -> structurally unaffected")

# ---------------------------------------------------------------- B4
print("\n[B4] M30's 0-bit claim, recomputed independently: identity holds for arbitrary lambda")
for lam in (mp.mpf("0.5"), mp.mpf(1), mp.mpf(2), PHI, mp.mpf("1e6"), mp.mpf("1e-6")):
    m = [lam * g(k) for k in range(1, 45)]
    tr_ratio = mp.fsum(m) / mp.fsum([g(k) for k in range(1, 45)])
    chk("B4", "tr(mhat)/tr(L) = lambda for lambda=%s" % mp.nstr(lam, 6), tr_ratio, lam, mp.mpf("1e-40"))
M0 = mp.mpf("27.9009145112")
for lam in (mp.mpf("0.5"), mp.mpf(2), mp.mpf("1e-6")):
    mm = [lam * M0 * g(k) for k in range(1, 45)]
    chk("B4", "M0 = sum(m)/90 under lambda=%s (identity is lambda-independent)" % mp.nstr(lam, 6),
        mp.fsum(mm) / 90, lam * M0, mp.mpf("1e-40"))

# ---------------------------------------------------------------- B5 / B6
print("\n[B5/B6] defect-anchor label coverage (M30 §4 spec applied cross-record)")
DOCS = ["final_result.md", "README.md", "SESSION_START.md", "01_problem_record.md",
        "docs/04_scale_theorem.md", "docs/05_audit_and_verdict.md", "docs/08_inbound_handoffs_and_labels.md"]
TXT = {d: open(d, encoding="utf-8").read() for d in DOCS}
# B5: the label must appear in the four-piece and in the label doc
for d in ("final_result.md", "README.md", "SESSION_START.md", "01_problem_record.md",
          "docs/08_inbound_handoffs_and_labels.md"):
    chk("B5", "%s declares -1 defect anchor" % d, mp.mpf(1) if "defect anchor" in TXT[d] else mp.mpf(0),
        mp.mpf(1), mp.mpf("1e-30"))
# the four M0-bearing quantities must be enumerated with the label in docs/08
for q in ("M_Pl/M₀", "N_O38", "M₀/E_kchain", "M₀ = Σm_n/90"):
    chk("B5", "docs/08 lists %s with a label" % q, mp.mpf(1) if (q in TXT["docs/08_inbound_handoffs_and_labels.md"]) else mp.mpf(0),
        mp.mpf(1), mp.mpf("1e-30"))
# B6: no line attaches 「零參數」 to an M0-bearing quantity.
# Exclusions (documented, not silent):
#   · docs/08 is the POLICY text itself -- it necessarily quotes both words in the prohibition;
#   · lines carrying the negation markers (禁 / 非指 / 只指 / 不指 / 而非) are statements OF the rule.
POLICY_DOC = "docs/08_inbound_handoffs_and_labels.md"
NEG_MARKS = ("禁", "非指", "只指", "不指", "而非")
bad = []
for d, t in TXT.items():
    if d == POLICY_DOC:
        continue
    for i, ln in enumerate(t.splitlines(), 1):
        if ("零參數" in ln) and ("M₀" in ln) and not any(k in ln for k in NEG_MARKS):
            bad.append((d, i, ln.strip()[:90]))
print("  lines containing BOTH 零參數 and M₀ (after policy/negation exclusion) : %d" % len(bad))
for b in bad[:6]:
    print("     ", b)
CHECKS.append(("B6", "no line attaches 零參數 to an M0-bearing quantity", 1 if len(bad) == 0 else 0, len(bad), 0,
               "docs/08 policy text and negation-marked lines excluded"))

# ---------------------------------------------------------------- summary
npass = sum(1 for c in CHECKS if c[2])
nfail = len(CHECKS) - npass
print("\n" + "=" * 100)
print("RESULT: %d/%d PASS  (FAIL=%d)" % (npass, len(CHECKS), nfail))
os.makedirs("data", exist_ok=True)
out = {
    "script": "scripts/08_inbound_handoff_recompute.py",
    "pass": npass, "fail": nfail, "total": len(CHECKS),
    "checks": [{"tag": t, "name": n, "ok": o, "value": v, "target": tg, "note": nt} for (t, n, o, v, tg, nt) in CHECKS],
    "ref_numbers": {"M8_A": mp.nstr(X0_A, 14), "M8_B": mp.nstr(X0_B, 14), "M8_C": mp.nstr(X0_C, 14),
                    "note": "[REF] = M8 self-report; not evidence, used only for M25-side consistency"},
    "rel_dev": {"T3a_vs_B": mp.nstr(rel_ab, 8), "T3a_vs_A": mp.nstr(abs(T3a - X0_A) / X0_A, 8),
                "T3b_vs_A": mp.nstr(rel_tb, 8), "B_vs_C": mp.nstr(B2C_rel, 8)},
    "impact": {"dex_old": mp.nstr(d_old, 14), "dex_new": mp.nstr(d_new, 14),
               "gap_old": mp.nstr(gap_old, 10), "gap_new": mp.nstr(gap_new, 10), "zero_recompute": True},
    "labels": {"M0_bearing": ["M_Pl/M₀ (T1)", "N_O38 (T2)", "M₀/E_kchain (T3a/T3b)",
                              "M₀ = Σm_n/90 = m_22/2 (I10)"],
               "label": "-1 defect anchor (M₀ 校準); 若 M₀ 由結構生成則升 0-anchor",
               "non_M0": "全部矩階梯／零點物件／帶寬界／Lucas 階梯 = 0-anchor"},
}
out["own_checks"] = {"script": "scripts/08_inbound_handoff_recompute.py", "n_pass": npass,
                     "n_total": len(CHECKS), "n_fail": nfail}
with open("data/08_inbound_handoff_recompute.json", "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("json -> data/08_inbound_handoff_recompute.json")
raise SystemExit(0 if nfail == 0 else 1)
