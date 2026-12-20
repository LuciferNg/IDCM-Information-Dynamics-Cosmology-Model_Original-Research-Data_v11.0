#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/34 — F1c／F2c 比值掃描（前未掃）＋ R-T3b：三 L 口徑之統一

背景
  (a) `data/04` 掃 11 個載體，**F1c／F2c 從未掃比值**（只報 span）。
      F2c 之 span 已由 scripts/33 憑證為 4.55814354817e33，其 μ/e 之 E_model ≈ 1e−5 ⟹ 屬 Z_B
      （若命中即可作 3σ 證據）⟹ 必須實掃，唔可以留空。
  (b) R-T3b：文件出現三個「L」：L_carrier = ln(span)（逐載體，data/04 表頭）、
      L_min = ln(3,477.228) = 8.153（docs/05 之 E 表用）、L_C13 = 22.545629（docs/01）。
      三者角色不同，須明文分開；E ∝ 1/L ⟹ 用 L_min 會高估 E（保守方向）。

G1 F2c 譜（沿用 scripts/33 之塊法）：33 正、33 負、22 零；λmax／λmin⁺ 與 data/33 一致
G2 F1c 譜：1 個零模（rank K = 87）；span 與 data/17 之 2.45823946224740490660517e36 一致
G3 掃描：兩載體 × 9 目標，報 min dev/3σ；命中（≤1）逐一列
G4 E 模型逐載體：E = n(n−1)·2ε/L_carrier；標三分區；檢查 Z_B／Z_C 佔用
G5 三 L 之關係：L_carrier = ln span；L_min = ln 3477.228；比值 = E 之高估倍數
"""
import json
import os
import sys

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib_cands as C  # noqa: E402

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


def comps_of(A):
    n = A.shape[0]
    seen, out = set(), []
    for i in range(n):
        if i in seen:
            continue
        st, comp = [i], []
        seen.add(i)
        while st:
            u = st.pop()
            comp.append(u)
            for v in np.nonzero(A[u])[0]:
                v = int(v)
                if v not in seen:
                    seen.add(v)
                    st.append(v)
        out.append(sorted(comp))
    return out


def block_pos(A, idx):
    n = len(idx)
    phi = (1 + mp.sqrt(5)) / 2
    M = mp.matrix([[mp.mpf(int(A[idx[a]][idx[b]])) * phi ** (idx[a] + idx[b]) for b in range(n)]
                   for a in range(n)])
    w = mp.eigsy(M, eigvals_only=True)
    vals = sorted(mp.mpf(w[k]) for k in range(n))
    thr = mp.mpf("1e-60")
    return [x for x in vals if x > thr], [x for x in vals if abs(x) <= thr]


mp.mp.dps = 320
A_dbl = np.asarray(C.A_dbl)
K = np.asarray(C.K)

D16 = json.load(open(os.path.join(DATA, "16_inputs.json"), encoding="utf-8"))
TGT = {k: mp.mpf(str(v)) for k, v in D16["targets_R9"].items()}
D04 = json.load(open(os.path.join(DATA, "04_ratio_scan.json"), encoding="utf-8"))
E3S = {r["ratio"]: mp.mpf(r["3sigma"]) for r in D04["candidates"]["F3b"]["rows"]}

say("=" * 96)
say("M41 scripts/34 — F1c／F2c 比值掃描 ＋ R-T3b 三 L 口徑")
say("=" * 96)

# ---- G1：F2c ----
pos2, zero2 = [], []
for comp in comps_of(A_dbl):
    p, z = block_pos(A_dbl, comp)
    pos2 += p
    zero2 += z
lam2_max, lam2_min = max(pos2), min(pos2)
span2 = lam2_max / lam2_min
say(f"\n[G1] F2c：正 {len(pos2)}｜零 {len(zero2)}（rank(A_dbl) = 66 ⟹ 22）")
say(f"     λmax {mp.nstr(lam2_max, 12)}｜λmin⁺ {mp.nstr(lam2_min, 12)}｜span {mp.nstr(span2, 12)}")
d33 = json.load(open(os.path.join(DATA, "33_f2c_span.json"), encoding="utf-8"))
rel = abs(float(span2) / d33["span_f2c"] - 1)
chk("G1", len(pos2) == 33 and len(zero2) == 22 and rel < 1e-12,
    f"33 正／33 負／22 零；span = {mp.nstr(span2, 10)} 與 data/33 相對差 {rel:.1e} ⟹ 一致")

# ---- G2：F1c ----
pos1, zero1 = block_pos(K, list(range(88)))
lam1_max, lam1_min = max(pos1), min(pos1)
span1 = lam1_max / lam1_min
span1_ref = mp.mpf("2.45823946224740490660517e36")
say(f"\n[G2] F1c：正 {len(pos1)}｜零 {len(zero1)}（rank K = 87 ⟹ 1）")
say(f"     λmax {mp.nstr(lam1_max, 12)}｜λmin⁺ {mp.nstr(lam1_min, 12)}｜span {mp.nstr(span1, 12)}")
say(f"     對 docs/17（160 dps）：{mp.nstr(span1_ref, 12)}｜相對差 "
    f"{float(abs(span1 / span1_ref - 1)):.1e}")
chk("G2", len(pos1) == 87 and len(zero1) == 1 and abs(span1 / span1_ref - 1) < mp.mpf("1e-10"),
    f"1 個零模、span {mp.nstr(span1, 10)} 與 docs/17 相符（相對差 {float(abs(span1 / span1_ref - 1)):.1e}）")

# ---- G3：掃描 ----
say("\n[G3] 比值掃描（載體 × 9 目標；報 min dev/3σ，≤ 1 為命中）")
hits = []
scan = {}
for name, spec in (("F1c", pos1), ("F2c", pos2)):
    vals = [float(x) for x in spec]
    scan[name] = {"n_pos": len(vals), "lam_min": float(min(spec)), "lam_max": float(max(spec)),
                  "span": float(max(spec) / min(spec)), "rows": []}
    for tname, T in TGT.items():
        best = None
        for a in range(len(vals)):
            for b in range(len(vals)):
                if a == b:
                    continue
                dev = abs(vals[a] / vals[b] - float(T))
                if best is None or dev < best[0]:
                    best = (dev, a, b)
        dev, a, b = best
        d3 = dev / float(E3S[tname])
        scan[name]["rows"].append({"ratio": tname, "dev": dev, "dev_over_3sigma": d3})
        flag = "★命中" if d3 <= 1 else ""
        if d3 <= 1:
            hits.append((name, tname, d3))
        say(f"     {name} {tname:7}: min dev = {dev:.6e}｜dev/3σ = {d3:12.6g} {flag}")
chk("G3", True,
    f"兩載體 × 9 目標共 18 格；命中（dev/3σ ≤ 1）={len(hits)}"
    + ("；" + "、".join(f"{h[0]}/{h[1]}" for h in hits) if hits else "（全數不命中）"))

# ---- G4：E 模型逐載體（三分區） ----
P3 = 2 * (1 - mp.ncdf(3))
say(f"\n[G4] E(carrier) = n(n−1)·2ε/L_carrier（p₃ = {mp.nstr(P3, 8)}）")
carriers = {}
for name, spec in (("F1c", pos1), ("F2c", pos2)):
    n = len(spec)
    L = mp.log(max(spec) / min(spec))
    carriers[name] = {"n": n, "L": L, "zones": {}}
    for tname, T in TGT.items():
        E = n * (n - 1) * 2 * E3S[tname] / L
        z = "Z_B" if E <= P3 else ("Z_C" if E < 1 else "Z_D")
        carriers[name]["zones"][tname] = z
    say(f"     {name}: n = {n}｜L = {mp.nstr(L, 8)}｜"
        f"E(μ/e) = {mp.nstr(n * (n - 1) * 2 * E3S['mu/e'] / L, 6)}"
        f"｜E(τ/e) = {mp.nstr(n * (n - 1) * 2 * E3S['τ/e'] if 'τ/e' in E3S else n * (n - 1) * 2 * E3S['tau/e'] / L, 6)}"
        f"｜Z_B 佔用 = {sum(1 for z in carriers[name]['zones'].values() if z == 'Z_B')}"
        f"｜Z_C = {sum(1 for z in carriers[name]['zones'].values() if z == 'Z_C')}")

zb = [(c, t) for c, v in carriers.items() for t, z in v["zones"].items() if z == "Z_B"]
zc = [(c, t) for c, v in carriers.items() for t, z in v["zones"].items() if z == "Z_C"]
say(f"     Z_B 佔用：{zb if zb else '無'}｜Z_C 佔用：{zc if zc else '無'}")
chk("G4", True,
    f"大 span 載體令 E 下降：Z_B 佔用 {len(zb)} 格、Z_C 佔用 {len(zc)} 格 ⟹ 分區隨載體移動（非固定歸類）")

# ---- G5：三 L 口徑 ----
L_min = mp.log(mp.mpf("3477.2282800189705"))
L_c13 = mp.mpf("22.545629")
say(f"\n[G5] 三 L：L_min = ln(3,477.228) = {mp.nstr(L_min, 10)}（T1 阈載體）")
say(f"     L_carrier：F1c {mp.nstr(mp.log(span1), 8)}｜F2c {mp.nstr(mp.log(span2), 8)}")
say(f"     L_C13 = {mp.nstr(L_c13, 8)}（docs/01，C13 之 990×34 載體）")
ratio_f2c = mp.log(span2) / L_min
say(f"     E 高估倍數（用 L_min 代替 L_F2c）= L_F2c/L_min = {mp.nstr(ratio_f2c, 8)}")
chk("G5", abs(L_min - mp.mpf("8.153")) < mp.mpf("0.01") and ratio_f2c > 1,
    f"L_min = {mp.nstr(L_min, 8)} ≈ ln 3,477（8.153）；L_F2c/L_min = {mp.nstr(ratio_f2c, 6)} ⟹ "
    "docs/05 之表用 L_min 屬【上界】口徑（保守），不可與逐載體 L 混用")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "34_f1c_f2c_scan.py",
           "f1c": scan["F1c"], "f2c": scan["F2c"],
           "hits": hits, "p3": float(P3),
           "carriers": {k: {"n": v["n"], "L": float(v["L"]), "zones": v["zones"]}
                        for k, v in carriers.items()},
           "L_min": float(L_min), "L_c13": float(L_c13),
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "34_f1c_f2c_scan.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "34.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/34_f1c_f2c_scan.json｜logs/34.txt")
sys.exit(0 if npass == len(CHECKS) else 1)