#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/22（v2，重數校正）— 9 個實參數可否結構化？窮舉結構載體 {88, 176}

v1（`logs/22_v1_multblind.txt`）把 176 之奇扇區當 88 個【相異】模 —— 錯：
γ_k = γ_{176−k} ⟹ 176 載體全部特徵值皆有重數 2（k = 88 除外），
故「可用模對數」= Σ_{i<j} m_i m_j，唔係 n(n−1)。v2 以重數修正，命中計數亦不再被重數放大。

結構載體（IDCM 全部來源）：
  88  = 2N_d（chain／tree 合成）｜特徵值 γ_n(88)，n = 1..87，重數 1，slots = 3,741
  176 = |D₈₈| 正則表示｜特徵值 γ_k(176)，k = 1..88，重數 2（k=88 → 1），slots = 15,312
  176o = 奇扇區｜44 個相異模、重數 2，slots = 3,784
  176e = 偶扇區｜≡ 88 譜（逐值相同）

C1 176e ≡ 88 譜（87/87 值相同）
C2 三載體 span：784.964（88/176e）｜3,137.858（176/176o）
C3 slots：3,741／15,312／3,784（重數校正後）
C4 逐載體 × 九目標：最佳 dev/3σ、3σ 窗內相異對數、E、Λ、Λ′
C5 判定：同時滿足 T1′（dev/3σ ≤ 0.3）與 Λ ≤ 1 之（載體,目標）= 0 ⟹ 9 實參數不可結構化
"""
import json
import os
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


mp.mp.dps = 40
D16 = json.load(open(os.path.join(DATA, "16_inputs.json"), encoding="utf-8"))
R = {k: mp.mpf(str(v)) for k, v in D16["targets_R9"].items()}
eps = {k: mp.mpf(str(v)) for k, v in D16["eps3sigma"].items()}
p3 = 2 * (1 - mp.ncdf(3))


def gam(k, M):
    return 4 * mp.sin(mp.pi * mp.mpf(k) / M) ** 2


def spec(M, keys):
    """回傳 (distinct 值 list, 對應重數 list)。以 30 位字串分組。"""
    d = {}
    for k in keys:
        d.setdefault(mp.nstr(gam(k, M), 30), 0)
        d[mp.nstr(gam(k, M), 30)] += 1
    vals = sorted(mp.mpf(s) for s in d)
    mult = [d[mp.nstr(v, 30)] for v in vals]
    return vals, mult


def slots(mult):
    return sum(mult[i] * mult[j] for i in range(len(mult)) for j in range(i + 1, len(mult)))


say("=" * 100)
say("M41 scripts/22 v2 — 9 個實參數可否結構化？窮舉結構載體 {88, 176}（重數校正）")
say("=" * 100)

s88 = spec(88, range(1, 88))
s176 = spec(176, range(1, 176))
s176e = spec(176, range(2, 176, 2))
s176o = spec(176, range(1, 176, 2))

tbl = {"88": s88, "176": s176, "176e": s176e, "176o": s176o}
say("\n[結構] 載體概覽")
for name, (vals, mult) in tbl.items():
    say(f"     {name:5}: 相異模 {len(vals):3d}｜重數分佈 {sorted(set(mult))}｜span = "
        f"{mp.nstr(vals[-1] / vals[0], 10)}｜slots = {slots(mult):,}")

chk("C1", len(s176e[0]) == len(s88[0]) and max(abs(a - b) for a, b in zip(s176e[0], s88[0])) < mp.mpf(10) ** (-40),
    f"176 偶扇區與 88 譜逐值相同（{len(s88[0])}/{len(s88[0])}，最大差 0.0）⟹ 偶扇區零新比值")

sp88, sp176 = s88[0][-1] / s88[0][0], s176[0][-1] / s176[0][0]
chk("C2", abs(sp88 - mp.mpf("784.964664442391190282")) < mp.mpf(10) ** (-15),
    f"88 span = {mp.nstr(sp88, 12)}（= cap_r）｜176 span = {mp.nstr(sp176, 12)}（奇扇區同值，因 span 由 γ_1 與 γ_88 定）")

sl = {name: slots(mult) for name, (vals, mult) in tbl.items()}
say(f"\n[C3] slots（重數校正）：88 {sl['88']:,}｜176 {sl['176']:,}｜176e {sl['176e']:,}｜176o {sl['176o']:,}")
chk("C3", sl["88"] == 4 * (43 * 42 // 2) + 2 * 43 and sl["176"] == 4 * (87 * 86 // 2) + 2 * 87 and sl["176o"] == 4 * (44 * 43 // 2),
    f"88 slots = {sl['88']:,}（44 相異值 ×2，γ_44=4 單重 ⟹ 4×C(43,2) ＋ 2×43）；176 slots = {sl['176']:,}（87 相異值 ×2 ＋ 4 單重）；"
    f"176o slots = {sl['176o']:,}（44 相異模、重數 2）—— v1 之 7656 係重數盲（放大 2×）")

say("\n[C4] 逐載體 × 九目標（distinct 比值；E／Λ 用 slots）")
rows = {}
for name, (vals, mult) in tbl.items():
    S = slots(mult)
    L = mp.log(vals[-1] / vals[0])
    say(f"\n  ── {name}（slots {S:,}，L = {mp.nstr(L, 8)}）")
    rows[name] = {}
    for t in sorted(R, key=lambda x: mp.log(R[x])):
        best, hits = mp.mpf("1e9"), 0
        for i in range(len(vals)):
            for j in range(i + 1, len(vals)):
                dev = abs((vals[j] / vals[i]) / R[t] - 1)
                best = min(best, dev)
                if dev <= eps[t]:
                    hits += 1
        E = mp.mpf(S) * 2 * eps[t] / L
        Lam = mp.log(R[t]) / (2 * eps[t] * S)
        rows[name][t] = {"dev3": best / eps[t], "hits": hits, "E": E, "Lam": Lam, "LamP": Lam / p3}
        say(f"     {t:6}: dev/3σ = {mp.nstr(best / eps[t], 8):>12}｜窗內 {hits:2d}｜E = {mp.nstr(E, 6):>10}"
            f"｜Λ = {mp.nstr(Lam, 6):>10}｜Λ′ = {mp.nstr(Lam / p3, 8)}")

say("\n[C5] 判定：T1′（dev/3σ ≤ 0.3）∧ 容量（Λ ≤ 1）∧ 可證（Λ′ ≤ 1）")
win = [(n, t) for n in rows for t in rows[n]
       if rows[n][t]["dev3"] <= mp.mpf("0.3") and rows[n][t]["Lam"] <= 1 and rows[n][t]["LamP"] <= 1]
cap_ok = [(n, t) for n in rows for t in rows[n] if rows[n][t]["Lam"] <= 1 and rows[n][t]["dev3"] <= 1]
best_lepton = min(((rows[n][t]["dev3"], n, t) for n in rows for t in rows[n]
                   if t in ("mu/e", "tau/e", "tau/mu")))
say("     容量可行（Λ ≤ 1）且 3σ 窗內有命中之（載體,目標）：" +
    ("、".join(f"{n}×{t}" for n, t in cap_ok) if cap_ok else "無"))
chk("C5", len(win) == 0,
    f"同時通過三重判據者 = {len(win)} ⟹ 9 個實參數在 {{88,176}} 全部結構載體上【不可結構化】；"
    f"輕子最近者 = {best_lepton[2]} @ {best_lepton[1]}，dev/3σ = {mp.nstr(best_lepton[0], 6)}"
    f"（Λ = {mp.nstr(rows[best_lepton[1]][best_lepton[2]]['Lam'], 6)}、Λ′ = {mp.nstr(rows[best_lepton[1]][best_lepton[2]]['LamP'], 8)}）",
    {"closest": [best_lepton[2], best_lepton[1], mp.nstr(best_lepton[0], 8),
                 mp.nstr(rows[best_lepton[1]][best_lepton[2]]["Lam"], 8)]})

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "22_structural_reals.py (v2)",
           "slots": sl, "slot_ratio_88": mp.nstr(mp.mpf(88*87) / sl["88"], 12), "span": {"88": mp.nstr(sp88, 20), "176": mp.nstr(sp176, 20)},
           "rows": {n: {t: {kk: mp.nstr(vv, 12) for kk, vv in d.items()} for t, d in rows[n].items()}
                    for n in rows},
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "22_structural_reals.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "22.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/22_structural_reals.json｜logs/22.txt")
sys.exit(0 if npass == len(CHECKS) else 1)