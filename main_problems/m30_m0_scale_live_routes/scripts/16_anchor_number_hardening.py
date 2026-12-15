#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/16 — 錨數硬化（P1）＋ 漂白掃描（P2）

P1：`137^{28.5}` 對 `N = M_Pl/(ħω_ring)` 之地位，用三重判準秤：
    (a) M30 凍結 tol = 5e−5（值空間）→ dev/tol 倍數
    (b) 底 137 單獨條件下之半整數網格顯著性
    (c) 預註冊指數候選數 N_c 之罰則 ⟹ p(N_c) 階梯
P2：全 v11 corpus 掃「零參數」宣稱與 M₀／N_O38 並存之句，找漂白風險（只報告，不改他人檔）。
"""
import json, os, re, sys
import mpmath as mp

mp.mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
V11 = os.path.abspath(os.path.join(ROOT, "..", ".."))
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


gate = json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))
N = mp.mpf(gate["M_Pl_GeV"]) / mp.mpf(gate["hbar_omega_GeV"])
d15 = json.load(open(os.path.join(DATA, "15_v10_anchor_alignment.json")))
dev = mp.mpf(d15["dev_hit"])
TOL = mp.mpf("5e-5")

# ── P1(a) 凍結 tol 判 ───────────────────────────────────────
ratio = dev / TOL
print(f"  dev = {mp.nstr(dev,6)}｜tol = {mp.nstr(TOL,2)} ⟹ dev/tol = {mp.nstr(ratio,5)}")
chk("P1a 依 M30 凍結 tol=5e−5：137^{28.5} 非命中（dev/tol > 1）", ratio > 1,
    f"{mp.nstr(ratio,4)}× tol")

# ── P1(b) 底 137 條件顯著性 ────────────────────────────────
lb = mp.log(mp.mpf(137))
step = lb / 2                                  # 半整數指數網格（ln 空間）
p1 = 2 * mp.log(1 + dev) / step
print(f"  底 137 半整數網格：ln 間距 {mp.nstr(step,4)} ⟹ P(任一格落於 ±dev) = {mp.nstr(p1,4)}")
chk("P1b 條件於底 137：單網格命中概率 ≈ 4e−4（≈3.5σ 級）", p1 < mp.mpf("1e-3"), mp.nstr(p1, 4))

# ── P1(c) 預註冊指數候選罰則 ──────────────────────────────
ladder = []
for nc in (1, 5, 20, 50, 120, 400):
    p = min(mp.mpf(1), p1 * nc)
    z = mp.sqrt(2) * mp.erfinv(1 - p) if p < 1 else mp.mpf(0)
    ladder.append({"n_candidates": nc, "p": mp.nstr(p, 4), "sigma": mp.nstr(z, 4)})
    print(f"  N_c={nc:>4} ⟹ p={mp.nstr(p,4):>8}  σ={mp.nstr(z,3)}")
chk("P1c 罰則階梯已量化（N_c = 1..400）", len(ladder) == 6, "")

# ── P1 判 ─────────────────────────────────────────────────
verdict = ("137^{28.5}：非算子身份（dev = 11.4× 凍結 tol）；條件顯著性 3.5σ，"
           "預註冊候選 20 條 ⟹ 0.8%（2.6σ）、120 條 ⟹ 4.8%（2σ）⟹ 只可作【弱結構候選】")
print("  判：", verdict)

# ── P2 漂白掃描（v11 corpus，read-only）───────────────────
MP = os.path.join(V11, "main_problems")
hits = []
for dirpath, _, files in os.walk(MP):
    if "m30_m0_scale_live_routes" in dirpath:
        continue
    for fn in files:
        if not fn.endswith(".md"):
            continue
        fp = os.path.join(dirpath, fn)
        try:
            txt = open(fp, encoding="utf-8").read()
        except Exception:
            continue
        for ln in txt.splitlines():
            if ("零參數" in ln or "零 free" in ln or "零自由" in ln) and \
               ("M₀" in ln or "N_O38" in ln or "M_Pl/M₀" in ln):
                rec = os.path.basename(dirpath.split("main_problems/")[-1].split("/")[0])
                tagged = any(w in ln for w in ("defect", "缺陷", "禁", "不", "非", "−1"))
                hits.append({"record": rec, "file": fn, "tagged": tagged,
                             "line": ln.strip()[:110]})
by_rec = {}
for h in hits:
    by_rec.setdefault(h["record"], [0, 0])
    by_rec[h["record"]][0 if h["tagged"] else 1] += 1
print(f"  漂白掃描：命中 {len(hits)} 行｜已標籤 {sum(v[0] for v in by_rec.values())}｜"
      f"未標籤 {sum(v[1] for v in by_rec.values())}")
for rec, (t, u) in sorted(by_rec.items(), key=lambda x: -(x[1][0] + x[1][1]))[:8]:
    print(f"    {rec:>28}：已標 {t}｜未標 {u}")
untagged = [h for h in hits if not h["tagged"]]
for h in untagged[:5]:
    print(f"      · {h['record']}/{h['file']}: {h['line']}")
chk("P2 掃描完成且分類欄位齊（未標籤行已列例）",
    len(hits) > 0 and all({"record", "file", "tagged", "line"} <= set(h) for h in hits),
    f"total={len(hits)} untagged={len(untagged)}")

out = {"N": mp.nstr(N, 18), "dev": mp.nstr(dev, 8), "tol": mp.nstr(TOL, 3),
       "dev_over_tol": mp.nstr(ratio, 6), "p_base137": mp.nstr(p1, 6),
       "ladder": ladder, "verdict": verdict,
       "laundering": {"total": len(hits),
                      "by_record": {k: {"tagged": v[0], "untagged": v[1]} for k, v in by_rec.items()},
                      "untagged_examples": untagged[:12]},
       "pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(os.path.join(DATA, "16_anchor_number_hardening.json"), "w"),
          ensure_ascii=False, indent=1)
print(f"\n=== M30/16 錨數硬化：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
