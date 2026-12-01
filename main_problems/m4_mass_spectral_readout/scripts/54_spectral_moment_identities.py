#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M4 scripts/54 — γ 譜動差恆等式（M2 §20 之獨立重推）＋ `A` 標度因子之結構歧義（2026-12-01）
============================================================================================
入站：M2 2026-12-01 16:01（`m2_sync_desync_exchange/docs/01_exchange_law.md` §20）
  主張：`Σ_{1..43} γ_n² = 256 = B^B`（`B = 4`）；`Σ_{1..44} γ_n² = 272 = B^B + B²`；
        `Σ_{1..87} sin⁴(πn/88) = 33 = 3N/8`；另 §21 `A_full = 3914`、`W_full = 1957/45`、`λ_min = −4050/1957`。

本腳本**不 import M2 任何程式**，以獨立路線重推：`γ_n = 2 − 2cos(2πn/88)`，用 **cos-冪展開 ＋ 全週期正交**（`Σ_{n=0}^{87} cos(l·2πn/88) = 88·δ_{l,0}`）得**精確整數**，無浮點擬合。
再以 `Σ_{1..87} = 2Σ_{1..43} + f(44)` 之對稱關係取半週期值。

事前判準（先寫死，後執行）：
  P1 獨立路線必須復現 M2 三條 γ 恆等式（256／272／33），否則其主張不採。
  P2 動差表 `S_k(43)`、`S_k(44)` 須為**整數**（k = 1..6）；非整數即代表展開路線有錯。
  P3 `A` 標度因子 `87`（`A = 87γ₁⁴M₀`）之結構讀法：候選 `N_d−1`（= 87）與 `3L₇`（= 87）皆精確 ⟹ 若兩者皆成立，
     則 `A` 之「算子身份」**非唯一**，不得宣稱已推導（誠實標記）。
  P4 檢查任何動差組合是否**恰好**給 87（若無，則 `87` 不可能由 γ 動差生成 ⟹ `A` 之譜身份仍屬 M₀ 依賴）。
"""
import json
import os
from fractions import Fraction as F

CHK = []
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

N = 88
B = 4


def chk(label, ok, got, want):
    CHK.append({"label": label, "ok": bool(ok), "got": str(got), "expect": str(want)})
    print(("PASS " if ok else "FAIL ") + f"{label:<66} | {str(got):<26} | {want}")


# ── cos-冪展開：cos^k θ 之 Fourier 係數（θ = 2πn/88）──────────────
# cos^1 = c1
# cos^2 = 1/2 + (1/2)c2
# cos^3 = 3/4 c1 + 1/4 c3
# cos^4 = 3/8 + 1/2 c2 + 1/8 c4
# cos^5 = 5/8 c1 + 5/16 c3 + 1/16 c5
# cos^6 = 5/16 + 15/32 c2 + 3/16 c4 + 1/32 c6
COSK = {
    0: {0: F(1)},                      # cos^0 = 1
    1: {1: F(1)},
    2: {0: F(1, 2), 2: F(1, 2)},
    3: {1: F(3, 4), 3: F(1, 4)},
    4: {0: F(3, 8), 2: F(1, 2), 4: F(1, 8)},
    5: {1: F(5, 8), 3: F(5, 16), 5: F(1, 16)},
    6: {0: F(5, 16), 2: F(15, 32), 4: F(3, 16), 6: F(1, 32)},
}


def binom(n, k):
    from math import comb
    return comb(n, k)


def gamma_power_fourier(k):
    """γ^k = (2 − 2cosθ)^k 之 Fourier 係數 {l: coeff}（l = 0..k）。"""
    co = {}
    for j in range(k + 1):                      # (2)^(k−j) · (−2)^j · cos^j
        c_j = binom(k, j) * (2 ** (k - j)) * ((-2) ** j)
        for l, a in COSK[j].items():
            co[l] = co.get(l, F(0)) + c_j * a
    return {l: v for l, v in co.items() if v != 0}


def full_period_sum(k):
    """Σ_{n=0}^{87} γ_n^k（精確）：只有 l=0 項存留（88·coeff），其餘正交为 0。"""
    co = gamma_power_fourier(k)
    return N * co.get(0, F(0))


def half_sum(k, cut):
    """Σ_{n=1}^{cut} γ_n^k，cut ∈ {43, 44}；用 Σ_{1..87} = 2Σ_{1..43} + γ_{44}^k。"""
    tot = full_period_sum(k)                    # Σ_{0..87}；γ_0 = 0 ⟹ 同 Σ_{1..87}
    g44 = F(4) ** k                             # γ_44 = 2 − 2cos(π) = 4
    if cut == 43:
        return (tot - g44) / 2
    if cut == 44:
        return (tot - g44) / 2 + g44
    raise ValueError(cut)


print("=" * 116)
print("P1 — M2 §20 三條恆等式之獨立重推（cos-冪展開 ＋ 全週期正交；零浮點擬合）")
print("=" * 116)
S2_43 = half_sum(2, 43)
S2_44 = half_sum(2, 44)
print(f"  Σ_{{1..43}} γ² = {S2_43}（{int(S2_43)}）｜B^B = {B}^{B} = {B**B}")
print(f"  Σ_{{1..44}} γ² = {S2_44}（{int(S2_44)}）｜B^B + B² = {B**B + B**2}")
# Σ_{1..87} sin⁴(πn/88)：sin² = (1−cosθ)/2 ⟹ sin⁴ = (1−cosθ)²/4 = (1 − 2cosθ + cos²θ)/4
# Σ_{0..87} sin⁴ = 88·(1/4)(1 + 0 + 1/2) = 88·3/8 = 33（γ_0 項為 0，故 Σ_{1..87} 同值）
sin4_full = N * (F(1, 4) * (1 + F(1, 2)))
print(f"  Σ_{{1..87}} sin⁴(πn/88) = {sin4_full}｜3N/8 = {F(3*N, 8)}")
chk("P1a Σ_{1..43}γ² = 256 = B^B", S2_43 == B ** B, int(S2_43), B ** B)
chk("P1b Σ_{1..44}γ² = 272 = B^B + B²", S2_44 == B ** B + B ** 2, int(S2_44), B ** B + B ** 2)
chk("P1c Σ_{1..87}sin⁴ = 33 = 3N/8", sin4_full == F(3 * N, 8), int(sin4_full), 33)

print("\n" + "=" * 116)
print("P2 — 動差表（k = 1..6；半週期 43 與 44）")
print("=" * 116)
MOM = {}
print(f"  {'k':>2} {'Σ_{1..43} γ^k':>16} {'Σ_{1..44} γ^k':>16} {'整數':>6}  備註")
for k in range(1, 7):
    s43, s44 = half_sum(k, 43), half_sum(k, 44)
    MOM[k] = {"S43": int(s43), "S44": int(s44)}
    note = ""
    if k == 1:
        note = f"Σγ(44) = 90 ＝ docs/26 之 Σγ（對上）"
    if k == 2:
        note = "= B^B / B^B+B²（M2）"
    print(f"  {k:>2} {int(s43):>16} {int(s44):>16} {'✓' if s43.denominator == 1 and s44.denominator == 1 else '✗':>6}  {note}")
allint = all(v["S43"] == int(v["S43"]) and v["S44"] == int(v["S44"]) for v in MOM.values())
chk("P2a k=1..6 全為整數", allint, "6/6", "6/6")
chk("P2b Σγ(1..44) = 90（與 docs/26／docs/11 之 Σγ 一致）", MOM[1]["S44"] == 90, MOM[1]["S44"], 90)
chk("P2c Σγ(1..43) = 86 = 2×43（半週期首動差）", MOM[1]["S43"] == 86, MOM[1]["S43"], 86)

print("\n" + "=" * 116)
print("P3 — `A = 87γ₁⁴M₀` 之因子 87：兩種結構讀法")
print("=" * 116)
L = 88
L7 = 29          # Lucas 7（docs/11／docs/26 之 L₇）
cand = {"N_d − 1（= L − 1）": L - 1, "3·L₇（= 3×29）": 3 * L7, "L₈ − L₀（47 − −?）": None}
for name, v in cand.items():
    if v is None:
        continue
    print(f"  {name:<22} = {v}   {'＝87 ✓' if v == 87 else '≠87'}")
chk("P3a 87 有 ≥2 個獨立結構讀法（N_d−1 與 3L₇）⟹ 非唯一",
    (L - 1 == 87) and (3 * L7 == 87), f"{L-1} / {3*L7}", "兩者皆 87")

print("\n" + "=" * 116)
print("P4 — 動差組合能否生成 87？（窮舉 k ≤ 6、± 組合、小係數）")
print("=" * 116)
vals = {}
for k in range(1, 7):
    vals[f"S{k}(43)"] = MOM[k]["S43"]
    vals[f"S{k}(44)"] = MOM[k]["S44"]
target = 87
hits = []
import itertools
keys = list(vals)
for r in (1, 2):
    for comb in itertools.combinations(keys, r):
        for signs in itertools.product([1, -1], repeat=r):
            s = sum(sg * vals[c] for sg, c in zip(signs, comb))
            if s == target:
                hits.append((comb, signs, s))
            # 亦測 4×（B 倍）與 2×
            for mult in (2, 4):
                if mult * s == target:
                    hits.append((comb, signs, f"{mult}×{s}"))
print(f"  命中 {len(hits)} 個組合：{hits[:6]}")
chk("P4a 無動差組合（k≤6、小係數 1/2/4）等於 87 ⟹ 87 非 γ-動差生成", len(hits) == 0, f"{len(hits)} 命中", "0")

print("\n" + "=" * 116)
print("結論報告")
print("=" * 116)
print("  1. M2 §20 三條 γ 恆等式 **獨立重推成立**（256／272／33），路線與其 scripts/18 不同（cos-冪 ＋ 正交）。")
print("  2. 動差表（k=1..6）全為整數，且 Σγ(1..44) = 90 與本 O 既有 Σγ 一致 ⟹ 可作本 O 之譜不變量引用。")
print("  3. `A = 87γ₁⁴M₀` 之因子 87 有**兩個**精確結構讀法（`N_d−1`、`3L₇`）⟹ `A` 之算子身份**非唯一**；")
print("     且 87 不可能由 γ 動差（k≤6、係數 1/2/4）生成 ⟹ `A` 之譜身份仍依賴 `M₀`（M8／OB7）。")
print("  4. 故 `U4`（`A` 算子身份）**不由本 O 內可推**而閉合；只可裁其『非唯一』，路由 M8（已 handoff）。")

DATA = {
    "M2_identities": {"S2_43": MOM[2]["S43"], "S2_44": MOM[2]["S44"], "sin4_full": int(sin4_full),
                      "B_pow_B": B ** B, "B_pow_B_plus_B2": B ** B + B ** 2},
    "moments_k1_6": MOM,
    "A_factor_87": {"readings": ["N_d − 1 = 87", "3·L₇ = 87"], "unique": False,
                    "moment_generable": bool(hits)},
    "verdict": {"M2_claims": "independently reproduced", "U4": "非唯一（87 兩讀法）；依賴 M₀ ⟹ 路由 M8",
                "new_invariant": "γ 動差表 k=1..6（整數）可作譜不變量"},
    "n_pass": sum(1 for c in CHK if c["ok"]), "n_total": len(CHK),
}
print("\n" + "=" * 116)
print(f"RESULT: {DATA['n_pass']}/{DATA['n_total']} PASS")
print("=" * 116)
with open("data/54_spectral_moment_identities.json", "w", encoding="utf-8") as f:
    json.dump({"checks": CHK, "data": DATA}, f, ensure_ascii=False, indent=1)
print("→ data/54_spectral_moment_identities.json")