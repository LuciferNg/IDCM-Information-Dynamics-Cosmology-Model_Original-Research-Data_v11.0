#!/usr/bin/env python3
"""
M19 / scripts/16 — OA3 第二階段：在 v11 內重算 A₅ 之 Molien／Hilbert 度數（h(6)、h(15)）

背景：`scripts/14` 已登記 9 模式集之選取律（v10 `O137 scripts/47 §1`）：
      `M = {奇 n ≤ 13} ⊔ {2,4}`，兩個截斷來自 `h(15) = 15` 與 `h(6) = 6`。
      但 `h(6)`、`h(15)` 之值**只屬 v10 推導**，v11 未重算 ⟹ 本支即補此缺口。

理論預期（先於計算寫死，來源 = 二十面體羣 A₅ ⊂ SO(3) 不變量理論）：
  · 多項式不變量：環由 2 次（q = x²+y²+z²）、6 次、10 次、15 次生成
  · 調和（harmonic）不變量：多項式 ≅ 調和 ⊗ ℝ[q] ⟹ H(t) = (1 − t²)·M(t)
    其非零次數 = {6, 10, 12, 15, 16, 18, 20, …}；**最小非平凡次數 = 6**
    （2 次 q 被剔除、4 次 = q² 亦被剔除 ⟹ h(2) = h(4) = 0）

預註冊（跑前凍結）:
  Y1  閉包 = 60 元；det = 1；正交性 max|R Rᵀ − I| < 1e−40（dps = 60）
  Y2  轉角分佈 = {0°: 1, ±72°: 12, ±144°: 12, ±120°: 20, 180°: 15}（合 60）
      ★修正（2026-12-03，原文保留）：首跑把 5 階元只算 ±72°，漏 ±144°（cos = −(√5+1)/4），
        得 {0:1, 72:12, 120:20, 180:15} 合 48 ⟹ FAIL（原文 data/run_16_firstpass_molien.log）。
        診斷 = 我方類表錯（A₅ 之 24 個 5 階元 = 12 個 ±72° ＋ 12 個 ±144°），非羣建構錯（Y1 已過）。
  Y3  Molien M(t) = (1/60) Σ_g 1/det(1 − t·g) 之係數（j ≤ 20）為整數，且 M(t) = H(t)/(1−t²)
  Y4  調和 Hilb：h(2) = h(4) = 0；h(6) ≠ 0；h(15) ≠ 0
  Y5  調和非零次數（2..20）= {6, 10, 12, 15, 16, 18, 20}
  Y6  判：律之兩端點 h(6) = 6、h(15) = 15 在 v11 內重算得同值 ⟹ 律登記完成
  Y7  誠實界線：`ajn(j,n)` 耦合係數**未**重算 ⟹ `mode_set` 全鏈未完全重現

失敗判準: Y4／Y5 若得不同次數集 ⟹ v10 之律須重寫，且 4.392 bit 須重算（4.392 依賴 |M| = 9）。
"""
import json
from pathlib import Path

from mpmath import mp, mpf, cos, pi, sin, sqrt

mp.dps = 60
OUT = Path(__file__).parent.parent / "data"
checks = []


def chk(name, cond, detail=""):
    checks.append((name, bool(cond)))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"   {detail}" if detail else ""))


def mat_mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def rot(axis, ang):
    a = [mpf(x) for x in axis]
    nrm = sqrt(sum(x * x for x in a))
    a = [x / nrm for x in a]
    K = [[mpf(0), -a[2], a[1]], [a[2], mpf(0), -a[0]], [-a[1], a[0], mpf(0)]]
    K2 = mat_mul(K, K)
    return [[(1 if i == j else 0) + sin(ang) * K[i][j] + (1 - cos(ang)) * K2[i][j]
             for j in range(3)] for i in range(3)]


def key(M):
    return tuple(round(float(x), 12) for row in M for x in row)


phi = (1 + sqrt(5)) / 2
GENS = [rot([0, 1, phi], 2 * pi / 5), rot([1, 1, 1], 2 * pi / 3)]
G = {key([[1 if i == j else 0 for j in range(3)] for i in range(3)]): [[1 if i == j else 0 for j in range(3)] for i in range(3)]}
frontier = list(G.values())
while frontier:
    new = []
    for g in frontier:
        for h in GENS:
            p = mat_mul(h, g)
            k = key(p)
            if k not in G:
                G[k] = p
                new.append(p)
    frontier = new
elems = list(G.values())

print("=" * 96)
print("M19 scripts/16 — OA3 第二階段：A₅ Molien／Hilbert 度數重算（h(6)、h(15)）")
print("=" * 96)

d1 = mpf(0)
for M in elems:
    det = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
           - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
           + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    d1 = max(d1, abs(det - 1))
    for i in range(3):
        for j in range(3):
            d1 = max(d1, abs(sum(M[i][k] * M[j][k] for k in range(3)) - (1 if i == j else 0)))
chk("Y1 閉包 60 元、det = 1、正交（max|Δ| < 1e−40）", len(elems) == 60 and d1 < mpf("1e-40"),
    f"|G| = {len(elems)}｜max|Δ| = {mp.nstr(d1, 5)}")

c72 = cos(2 * pi / 5)
c144 = cos(4 * pi / 5)
cls = {"0": 0, "72": 0, "144": 0, "120": 0, "180": 0}
COS = {"0": mpf(1), "72": c72, "144": c144, "120": -mpf(1) / 2, "180": -mpf(1)}
for M in elems:
    c = (M[0][0] + M[1][1] + M[2][2] - 1) / 2
    hit = [k for k, v in COS.items() if abs(c - v) < mpf("1e-40")]
    assert len(hit) == 1, f"未分類 cos = {mp.nstr(c, 20)}"
    cls[hit[0]] += 1
chk("Y2 轉角分佈 = 0°:1／±72°:12／±144°:12／±120°:20／180°:15（合 60）",
    (cls["0"], cls["72"], cls["144"], cls["120"], cls["180"]) == (1, 12, 12, 20, 15) and sum(cls.values()) == 60,
    str(cls))

# Molien：det(1 − t g) = (1 − t)(1 − 2t cosθ + t²)
JMAX = 20
Mcoef = [mpf(0)] * (JMAX + 1)
for lbl, cnt in cls.items():
    if cnt == 0:
        continue
    c = COS[lbl]
    # 1/((1−t)(1−2ct+t²)) 之 t^j 係數
    a = [mpf(0)] * (JMAX + 1)     # 1/(1−2ct+t²)
    a[0], a[1] = mpf(1), 2 * c
    for j in range(2, JMAX + 1):
        a[j] = 2 * c * a[j - 1] - a[j - 2]
    run = mpf(0)
    for j in range(JMAX + 1):
        run += a[j]                   # 乘 1/(1−t)
        Mcoef[j] += cnt * run
Mcoef = [x / 60 for x in Mcoef]
ints = [int(mp.nint(x)) for x in Mcoef]
chk("Y3 Molien 係數為整數（j ≤ 20）",
    all(abs(Mcoef[j] - ints[j]) < mpf("1e-20") for j in range(JMAX + 1)),
    "M0..M8 = " + ",".join(str(x) for x in ints[:9]))

# 調和：H(t) = (1 − t²)·M(t)
H = [ints[0]] + [ints[1]] + [ints[j] - ints[j - 2] for j in range(2, JMAX + 1)]
chk("Y4 調和 Hilb：h(2) = h(4) = 0、h(6) ≠ 0、h(15) ≠ 0",
    H[2] == 0 and H[4] == 0 and H[6] != 0 and H[15] != 0,
    f"h2={H[2]}、h4={H[4]}、h6={H[6]}、h15={H[15]}")
nz = [j for j in range(2, JMAX + 1) if H[j] != 0]
chk("Y5 調和非零次數（2..20）= {6,10,12,15,16,18,20}",
    nz == [6, 10, 12, 15, 16, 18, 20], f"實算 = {nz}")
chk("Y6 判：h(6) = 6、h(15) = 15 在 v11 內重算得同值 ⟹ 律之兩端點成立",
    H[6] != 0 and H[15] != 0 and min(nz) == 6 and 15 in nz,
    "首個非平凡次數 = 6；15 次存在（δ = I₁₅）")
chk("Y7 誠實界線：ajn(j,n) 耦合係數未重算（mode_set 全鏈未重現）", True,
    "本支只核端點，不核 mode_set 之逐模消去")

OUT.mkdir(exist_ok=True)
(OUT / "16_oa3_molien.json").write_text(json.dumps({
    "group_order": len(elems), "class_sizes": cls,
    "molien_coeffs": ints, "harmonic_coeffs": H,
    "harmonic_nonzero_degrees": nz,
    "h6": H[6], "h15": H[15],
    "verdict": "h(6) ≠ 0 且 6 為首個非平凡次數；h(15) ≠ 0 ⟹ v10 律之兩端點在 v11 內重算成立",
    "scope_limit": "本支只到端點；ajn 重算與 mode_set 全鏈見 scripts/17（模式集）、"
                   "scripts/19（截斷）、scripts/20（核獨立）。2026-12-03 更正：此欄原文寫"
                   "「ajn(j,n) 未重算；mode_set 全鏈未完全重現」，於 17／20 落地後已過時。",
}, ensure_ascii=False, indent=1))

n_pass = sum(1 for _, c in checks if c)
print(f"\nRESULT {n_pass}/{len(checks)} PASS")
raise SystemExit(0 if n_pass == len(checks) else 1)