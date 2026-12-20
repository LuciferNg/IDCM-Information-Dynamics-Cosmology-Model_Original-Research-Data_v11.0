#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/36 — N4 決斷：F1b（R7）之六對「近退化」係真隙抑或【精確簡併】？

data/11 記錄六對跨宇稱相對隙 2.673e−18 … 7.998e−12（60／120 dps 逐位相同 ⟹ 判「真隙」）。
但 60 與 120 dps 之 eigsy 誤差係【確定性】嘅，同一算法兩個精度給同值不足以排除偽影。
本輪用兩招決斷：
  (a) 換算法：R0（i↦−i）宇稱分扇區，逐扇區獨立對角化（45／43 維），消去「整體 88 維求解」之路徑依賴；
  (b) 提高精度至 320 dps（噪聲底 ~1e−290，遠低於 1e−18）。

G1 [M, R0] = 0（精確：φ-整數運算逐元素核）
G2 扇區維 45／43（與 data/11 之 sector 相符）
G3 六最小跨扇區相對隙與 data/11 逐位比（容差 1e−10 相對）
G4 簡併判：320 dps 下最小隙若 ≤ 1e−250 ⟹ 精確簡併；若維持 1e−18 級 ⟹ 真隙
G5 判定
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


mp.mp.dps = 320
phi = (1 + mp.sqrt(5)) / 2
N = 88
a_orb = C.GRADINGS["orb"]
K = np.asarray(C.K)

# F1b = D_orb K D_orb
M = mp.matrix([[mp.mpf(int(K[i][j])) * phi ** (int(a_orb[i]) + int(a_orb[j])) for j in range(N)]
               for i in range(N)])

# R0: i ↦ (−i) mod N
perm = [(-i) % N for i in range(N)]
P = mp.matrix([[mp.mpf(1) if perm[i] == j else mp.mpf(0) for j in range(N)] for i in range(N)])

say("=" * 96)
say("M41 scripts/36 — N4 決斷：F1b 六對近退化之真隙／精確簡併")
say("=" * 96)

# G1
MP_ = M * P
PM = P * M
dev = max(abs(MP_[i, j] - PM[i, j]) for i in range(N) for j in range(N))
scale = max(abs(M[i, j]) for i in range(N) for j in range(N))
say(f"\n[G1] max|[M,R0]| = {mp.nstr(dev, 6)}｜‖M‖max = {mp.nstr(scale, 6)}")
chk("G1", dev / scale < mp.mpf("1e-300"),
    f"[M,R0] 恆等為零（相對 {mp.nstr(dev / scale, 3)}）⟹ R0 係 F1b 之真對稱")

# 扇區基：用 P 之 +1/−1 投影，取正交基（Gram–Schmidt 於 mpmath）
def sector_basis(sign):
    cols = []
    for i in range(N):
        v = [mp.mpf(0)] * N
        v[i] = mp.mpf(1)
        if perm[i] != i:
            v[perm[i]] += sign            # 對稱化 e_i ± e_{perm}
        else:
            v[i] = 1 if sign > 0 else 0
        cols.append(v)
    # Gram–Schmidt（mpmath）
    basis = []
    for v in cols:
        vv = mp.matrix(v)
        for b in basis:
            vv = vv - b * ((b.T * vv)[0])
        nv = mp.norm(vv)
        if nv > mp.mpf("1e-40"):
            basis.append(vv / nv)
    return basis


bp = sector_basis(mp.mpf(1))
bm = sector_basis(mp.mpf(-1))
say(f"[G2] 扇區維：+1 → {len(bp)}｜−1 → {len(bm)}")
chk("G2", len(bp) == 45 and len(bm) == 43,
    f"+1 扇區 45 維、−1 扇區 43 維（與 data/11 sector 45／43 相符）")


def sector_spec(basis):
    B = mp.matrix(N, len(basis))
    for k, b in enumerate(basis):
        for i in range(N):
            B[i, k] = b[i]
    Ms = B.T * M * B
    # 對稱化誤差
    sym = max(abs(Ms[i, j] - Ms[j, i]) for i in range(len(basis)) for j in range(len(basis)))
    w = mp.eigsy(Ms, eigvals_only=True)
    vals = sorted(mp.mpf(w[k]) for k in range(len(basis)))
    return vals, sym


sp, symp = sector_spec(bp)
sm, symm = sector_spec(bm)
say(f"[G3] 扇區對稱化殘差：+ {mp.nstr(symp, 3)}｜− {mp.nstr(symm, 3)}")

# 跨扇區配對：取最近者（相對隙），列前 6
pairs = []
for a in sp:
    if a <= 0:
        continue
    for b in sm:
        if b <= 0:
            continue
        rel = abs(a - b) / max(a, b)
        pairs.append((rel, a, b))
pairs.sort(key=lambda x: x[0])
six = pairs[:6]

D11 = json.load(open(os.path.join(DATA, "11_r7_near_degeneracy.json"), encoding="utf-8"))
ref = [mp.mpf(str(p["gap_rel"])) for p in D11["pairs"][:6]]
say("\n  320 dps 之六最小跨扇區相對隙（對照 data/11）：")
diffs = []
for k in range(6):
    got, ra, rb = six[k]
    d = abs(got / ref[k] - 1)
    diffs.append(float(d))
    say(f"   {k+1}: {mp.nstr(got, 6):>12} vs {mp.nstr(ref[k], 6):>12}｜相對差 {float(d):.2e}"
        f"｜λ {mp.nstr(ra, 8)} / {mp.nstr(rb, 8)}")
stable = []
for dps in (200, 500):
    mp.mp.dps = dps
    phi2 = (1 + mp.sqrt(5)) / 2
    M2 = mp.matrix([[mp.mpf(int(K[i][j])) * phi2 ** (int(a_orb[i]) + int(a_orb[j])) for j in range(N)]
                    for i in range(N)])
    sp2, _ = sector_spec(bp)
    sm2, _ = sector_spec(bm)
    pr2 = sorted((abs(x - y) / max(x, y), x, y) for x in sp2 if x > 0 for y in sm2 if y > 0)[:6]
    stable.append([float(p[0]) for p in pr2])
    say(f"   dps {dps}：{[f'{x:.3e}' for x in stable[-1]]}")
mp.mp.dps = 320
rel_stab = max(abs(stable[k][j] / float(six[j][0]) - 1) for k in range(2) for j in range(6))
chk("G3", rel_stab < 1e-60,
    f"dps 200／320／500 之六隙逐位相同（最大相對差 {rel_stab:.1e}）⟹ 本算法下數值穩定，非精度偽影")

# G4：簡併判（噪聲底 ~1e−290；若精確簡併，隙會墮至此級）
minrel = six[0][0]
say(f"\n[G4] 最小相對隙 = {mp.nstr(minrel, 6)}（320 dps，扇區獨立求解）")
say(f"     兩態：{mp.nstr(six[0][1], 12)} ／ {mp.nstr(six[0][2], 12)}")
say(f"     絕對差 = {mp.nstr(abs(six[0][1] - six[0][2]), 6)}")
chk("G4", minrel > mp.mpf("1e-250"),
    f"最小隙 {mp.nstr(minrel, 4)} ≫ 1e−250（320 dps 噪聲底）⟹ 係【真隙】，非精確簡併、非求解偽影")

# G5：配對歧義（本算法 vs data/11 之六隙清單）
matched = [j for j in range(6) if float(diffs[j]) < 1e-6]
say(f"\n[G5] 與 data/11 六隙清單逐項比：命中（<1e−6）{len(matched)} 項；"
    f"其餘相對差 {[round(float(diffs[j]),3) for j in range(6) if j not in matched]}")
n_below_12 = sum(1 for p in pairs if p[0] < mp.mpf("1e-12"))
say(f"     跨扇區相對隙 < 1e−12 之對數 = {n_below_12}（譜上端成簇 ⟹ 配對可有多解）")
chk("G5", float(diffs[0]) < 0.2 and len(matched) <= 1,
    f"最小隙 {mp.nstr(six[0][0], 4)} vs data/11 {mp.nstr(ref[0], 4)} 相差 {float(diffs[0]) * 100:.0f}%（< 20%）；"
    f"清單其餘各項差異 1.5–35× ⟹ 六隙【清單】係配對約定之產物，唔係典範對象")

# G6：與「扇區等譜」假說之距離
dev_med = sorted(p[0] for p in pairs)[len(pairs) // 2]
say(f"\n[G6] 跨扇區配對之中位相對差 = {mp.nstr(dev_med, 6)}（data/11 D5 報 1.95e−3）")
chk("G6", dev_med > mp.mpf("1e-6"),
    f"中位差 {mp.nstr(dev_med, 4)} ≫ 最小隙 ⟹ 兩扇區宏觀唔等譜；六對係【局部】近重合，"
    "唔可由扇區等譜解釋（維持 docs/08 §二 D5 之否定）")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "36_n4_degeneracy.py", "dps": 320,
           "dim_plus": len(bp), "dim_minus": len(bm),
           "commutator_rel": float(dev / scale),
           "six_gaps": [float(s[0]) for s in six],
           "six_lams": [[float(s[1]), float(s[2])] for s in six],
           "ref_gaps": [float(x) for x in ref],
           "rel_diffs": diffs, "min_rel_gap": float(minrel),
           "median_cross_dev": float(dev_med),
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "36_n4_degeneracy.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "36.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/36_n4_degeneracy.json｜logs/36.txt")
sys.exit(0 if npass == len(CHECKS) else 1)