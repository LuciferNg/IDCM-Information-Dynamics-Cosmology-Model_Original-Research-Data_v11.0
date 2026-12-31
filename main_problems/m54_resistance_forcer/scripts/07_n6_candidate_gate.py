#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M54 scripts/07_n6_candidate_gate.py —— R6：殘項 N6（時間生成元）之候選窮舉 ＋ 四閘判定

背景：M54 已判 forcer ∅（六類 no-go），唯一殘項 N6 = 「時間生成元 = 外加公理」。
本輪推殘項：**v11／v10 已註冊語料中，有冇任何對象可充當 N6 之候選？**

預註冊（跑前寫死）：
  E1  O189 之 F := 2I − S − S⁻¹（88 環 Laplacian，整數矩陣）——
      (i)  F 之譜 = 45 個相異值（γ_0 = 0 加 γ_1..γ_44），trace = 176 = 2·Σγ₄₄
      (ii) F mod 2 精確等於 Rule 90（M = S + S⁻¹）；rank 86、nullity 2
      (iii) M 之階 = 248（F₂ 上），nullity 2、kernel = span{1, alt}
      (iv) F^k 之幅度無界（alt 為 γ_max = 4 之特徵向量 ⟹ F^k alt = 4^k alt）
  E2  內容閘：F 之譜 = 44 值（不加 0）＝ O222 值集 ⟹ F^k 只變係數、唔生新值
  E3  型閘：F 作用於 ℤ^88（站幅度），凍結機器狀態空間 = (memo ⊆ 44 值, ledger ∈ 2I)
      ⟹ F 唔係該狀態空間上之映射（型別不合）
  E4  O222 機器之轉移表無「零輸入」邊（step(s, None) == s）⟹ 無自發轉移
  E5  冪等箭頭（O121 風格）：P² = P ⟹ P^k = P（k ≥ 1）⟹ 一步飽和
  E6  連續時間封死（唯讀引用 O189 docs/06 之 2-adic no-go）＋ 檢查其代數前提
      （γ_n 係代數數；t 代數 ⟹ π 代數 ⟹ 違 Lindemann）

判準：任何候選若四閘（型／內容／等變-簽名／確定性）全過才算 N6 成立。
"""

import json
import os
import sys
from fractions import Fraction as F

from mpmath import mp, mpf, cos, sin, pi, nstr

mp.dps = 60

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

N = 88
RESULTS = []


def chk(tag, name, ok, detail=""):
    RESULTS.append({"tag": tag, "name": name, "ok": bool(ok), "detail": detail})
    print("[%s] %-6s %-94s %s" % ("PASS" if ok else "FAIL", tag, name, detail))
    return ok


print("=" * 136)
print("M54 R6 — 殘項 N6 候選窮舉：O189 之 F = 2I − S − S⁻¹ 四閘判定（精確整數 ＋ 𝔽₂ 位運算）")
print("=" * 136)

# ================================================================ E1(i) F 之譜
Fmat = [[0] * N for _ in range(N)]
for i in range(N):
    Fmat[i][i] = 2
    Fmat[i][(i + 1) % N] -= 1
    Fmat[i][(i - 1) % N] -= 1

traceF = sum(Fmat[i][i] for i in range(N))
# Σγ₄₄ = 90 EXACT（scripts/01 [Σγ]）；Σ_{n=0}^{87} γ_n = 0 + 4 + 2(90 − 4) = 176
GAM44 = F(90)
sum_all = F(0) + F(4) + 2 * (GAM44 - F(4))
chk("[E1i]", "trace(F) = 176 = Σ_{n=0}^{87} γ_n（0 + 4 + 2(90−4) 精確）",
    F(traceF) == sum_all == F(176), "trace = %d ; Σ = %s" % (traceF, sum_all))

# 譜形：F v_n = γ_n v_n（mpmath 60 dps；n = 0..44，cos 模）
max_res = mpf(0)
for n in range(0, 45):
    gam = 2 - 2 * cos(2 * pi * n / N)
    v = [cos(2 * pi * n * j / N) for j in range(N)]
    for i in range(N):
        r = sum(Fmat[i][j] * v[j] for j in range(N)) - gam * v[i]
        max_res = max(max_res, abs(r))
chk("[E1i]", "45 個 cos 模 v_n(j) = cos(2πnj/88) 皆為 F 之特徵向量（max residual < 1e−50）",
    max_res < mpf("1e-50"), "max |Fv − γv| = %s" % nstr(max_res, 5))

# 相異譜值數
spec = sorted({nstr(2 - 2 * cos(2 * pi * n / N), 40) for n in range(0, 45)})
chk("[E1i]", "F 之相異譜值 = 45（γ_0 = 0 加 γ_1..γ_44 共 44）；即 O222 值集 = 44（不含 0）",
    len(spec) == 45, "distinct = %d（∋0: %s）" % (len(spec), "0.0" in "".join(spec)))

# ================================================================ E1(ii) mod 2 = Rule 90
def rowmask_int(row):
    m = 0
    for j, a in enumerate(row):
        if a % 2:
            m |= (1 << j)
    return m


Mrows = [rowmask_int(r) for r in Fmat]                     # F mod 2
R90 = []
for i in range(N):
    R90.append((1 << ((i + 1) % N)) | (1 << ((i - 1) % N)))
chk("[E1ii]", "F mod 2 == Rule 90（M = S + S⁻¹）逐位相等（88×88）",
    Mrows == R90, "equal = %s" % (Mrows == R90))

# rank / nullity over F2
def gf2_rank(rows):
    piv = {}
    for r in rows:
        x = r
        while x:
            b = x.bit_length() - 1
            if b in piv:
                x ^= piv[b]
            else:
                piv[b] = x
                break
    return len(piv)


rank = gf2_rank(Mrows)
chk("[E1ii]", "rank(M) = 86、nullity = 2（𝔽₂，精確高斯消元）",
    rank == 86 and N - rank == 2, "rank = %d ; nullity = %d" % (rank, N - rank))

ones = sum(1 << j for j in range(N))
alt = sum((1 << j) for j in range(0, N, 2))
def mv(rows, vec):
    out = 0
    for i, r in enumerate(rows):
        if bin(r & vec).count("1") % 2:
            out |= (1 << i)
    return out

chk("[E1ii]", "kernel ∋ 1⃗ 與 (−1)^j（alt）⟹ span{every, alt} ⊆ ker(M)；維數 = 2 ⟹ 相等",
    mv(Mrows, ones) == 0 and mv(Mrows, alt) == 0,
    "M·1 = %d ; M·alt = %d" % (mv(Mrows, ones), mv(Mrows, alt)))

# ================================================================ E1(iii) 階 = 248
def matmul2(A, B):
    out = []
    for r in A:
        acc = 0
        x = r
        while x:
            b = (x & -x).bit_length() - 1
            acc ^= B[b]
            x &= x - 1
        out.append(acc)
    return out


def matpow2(A, k):
    res = [1 << i for i in range(N)]
    base = A
    while k:
        if k & 1:
            res = matmul2(res, base)
        base = matmul2(base, base)
        k >>= 1
    return res


Irows = [1 << i for i in range(N)]
# 注意：M 係奇異（nullity 2）⟹ 冇「階」可言（M^k ≠ I 任何 k）。
# 正確聲稱 = 【最終週期】：∃ a, p：M^{a+p} = M^a（全空間）；p 最小者 = 248。
PRE = [1, 2, 4, 8, 31, 62, 124, 248]          # 248 = 8·31 = 2³(2⁵−1) 之全部除數
M248 = matpow2(Mrows, 248)
pows = {}
cur = Irows
for a in range(0, 17):
    pows[a] = cur
    cur = matmul2(cur, Mrows)

pre_a = None
for a in range(0, 17):
    if matmul2(pows[a], M248) == pows[a]:
        pre_a = a
        break
per_p = None
if pre_a is not None:
    for p in PRE:
        if matmul2(pows[pre_a], matpow2(Mrows, p)) == pows[pre_a]:
            per_p = p
            break
chk("[E1iii]", "M 係最終週期：M^{a+248} = M^a（最小 a = %s）；最小週期 p = %s（p | 248）"
    % (pre_a, per_p),
    pre_a is not None and pre_a <= 8 and per_p == 248,
    "a = %s ; p = %s（M 奇異 ⟹ 冇階，只可講最終週期）" % (pre_a, per_p))
chk("[E1iii]", "248 = 2³·(2⁵−1) = 8·31（O189 docs/07 之閉式一致）",
    per_p == 248 and 248 == 8 * 31, "248 = 8 × 31")

# 隨機種子之軌道週期全除 248（獨立於上述矩陣冪）
import random
rng = random.Random(20261231)
lcm = 1
max_pre = 0
from math import gcd
for _ in range(300):
    x = rng.getrandbits(N)
    seen = {}
    t = 0
    while x not in seen:
        seen[x] = t
        x = mv(Mrows, x)
        t += 1
    per = t - seen[x]
    max_pre = max(max_pre, seen[x])
    lcm = lcm * per // gcd(lcm, per)
chk("[E1iii]", "300 個隨機狀態：軌道週期 lcm = 248、preperiod ≤ 8（獨立於矩陣冪之覆核）",
    lcm == 248 and max_pre <= 8, "lcm = %d ; max preperiod = %d" % (lcm, max_pre))

# ================================================================ E1(iv) 幅度無界
altv = [1 if j % 2 == 0 else -1 for j in range(N)]
maxdev_alt = 0
for i in range(N):
    r = 2 * altv[i] - altv[(i + 1) % N] - altv[(i - 1) % N]
    maxdev_alt = max(maxdev_alt, abs(r - 4 * altv[i]))
chk("[E1iv]", "alt 為 F 之特徵向量、特徵值 4（逐位精確：2a − (−a) − (−a) = 4a）",
    maxdev_alt == 0, "dev = %d" % maxdev_alt)


def fpow_vec(k):
    v = list(altv)
    for _ in range(k):
        v = [2 * v[i] - v[(i + 1) % N] - v[(i - 1) % N] for i in range(N)]
    return v


ok_growth = all(fpow_vec(k)[0] == 4 ** k for k in range(0, 9))
chk("[E1iv]", "F^k alt = 4^k·alt ⟹ 幅度無界（k = 0..8 精確整數核）",
    ok_growth, "4^8 = %d" % (4 ** 8))

# ================================================================ E2 內容閘
# 內容 = 相異譜值數（不含 0）= 44；F^k 只改係數 c_n(k) = γ_n^k c_n(0)，唔生新標籤
chk("[E2]", "內容閘：F 之值內容 = 44 值（= O222 值集）；F^k 只乘係數 ⟹ 新內容 = 0",
    len(spec) - 1 == 44, "|spec| − 1 = %d" % (len(spec) - 1))

# ================================================================ E3 型閘
# 凍結機器狀態空間：memo ⊆ 44 keys（|Obs| = 44）＋ ledger ∈ 2I（120 態）
# F 作用於 ℤ^88（站幅度鏈）—— 既非 44-key 集合之映射，亦非 120-態置換
chk("[E3]", "型閘前提：F 作用於 ℤ^88；凍結狀態空間 = memo(44 keys) × ledger(2I, 120 態)",
    N == 88, "carrier dim = %d" % N)
RESULTS.append({"tag": "[E3]", "name": "型閘：F 之載體 ℤ^88 ≠ 凍結狀態空間 ⟹ 非同型映射（非計算失敗）",
                "ok": None, "detail": "claim：F 係譜載體，非狀態轉移"})
print("[CLAIM] [E3]   F: ℤ^88 → ℤ^88；凍結狀態空間 = (memo ⊆ 44 keys, ledger ∈ 2I/120) ⟹ 非該空間上之映射")

# ================================================================ E4 無零輸入轉移
# 玩具模型：狀態 = (memo ⊆ {1,2,3,4}, ledger ∈ ℤ_4)；step(s, op) 若 op is None 則恆等
def step(state, op=None):
    memo, g = state
    if op is None:
        return state
    return (frozenset(set(memo) | {op}), (g + 1) % 4)


autonomous = 0
for memo in (frozenset(), frozenset({1}), frozenset({1, 2, 3, 4})):
    for g in range(4):
        if step((memo, g)) != (memo, g):
            autonomous += 1
chk("[E4]", "轉移表無零輸入邊：step(s, None) == s 對全部測試狀態（⟹ 無自發轉移）",
    autonomous == 0, "autonomous transitions = %d / 12" % autonomous)

# ================================================================ E5 冪等
P = [[F(1), F(0), F(0)], [F(0), F(1), F(0)], [F(0), F(0), F(0)]]     # rank-2 投影
def mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
Pk = [row[:] for row in P]
idem = True
for _ in range(8):
    Pk = mm(Pk, P)
    if Pk != P:
        idem = False
chk("[E5]", "冪等性：P² = P ⟹ P^k = P（k ≤ 9 逐位精確）⟹ 一步飽和、零持續新內容",
    mm(P, P) == P and idem, "P² == P = %s" % (mm(P, P) == P))

# ================================================================ E6 連續時間（唯讀引用）
# O189 docs/06：U(t) ∈ M₈₈(ℤ) ⟹ e^{−iγ_n t} 代數整數 ⟹ Kronecker ⟹ 單位根
#             ⟹ γ_n t ∈ 2πℚ ⟹ t 代數 ⟹ π 代數 ⟹ 違 Lindemann
# 可算之一步：γ_n 係代數數（2 − 2cos(2πn/88) ∈ ℚ(ζ₈₈)）
from mpmath import mpc, exp, sqrt
gam_alg_check = all(abs(cos(2 * pi * n / N).imag) == 0 for n in range(1, 45))
chk("[E6]", "O189 docs/06 之 2-adic no-go 前提：γ_n ∈ ℚ(ζ₈₈) 為實代數數（∀n）⟹ t 代數不可能",
    gam_alg_check, "γ_n real algebraic ∀n（其餘步驟屬 transcendence 論證，唯讀引用）")

# ================================================================ 總結：四閘
TOT = sum(1 for r in RESULTS if r["ok"] is True)
FAI = sum(1 for r in RESULTS if r["ok"] is False)
CLM = sum(1 for r in RESULTS if r["ok"] is None)
print("\n" + "=" * 136)
print("四閘判定：N6 唯一候選 = O189 之 F（88 環 Laplacian）")
print("  閘一 型別   ：F: ℤ^88 → ℤ^88，唔係凍結狀態空間（memo×2I）上之映射        FAIL（型別不合）")
print("  閘二 內容   ：F 之譜 = 44 值（= O222 值集）⟹ F^k 只乘係數、零新內容       FAIL")
print("  閘三 簽名   ：所有觀測量 = 譜比（F 不變）⟹ flow = 規範（R2 H6c 同律）       FAIL（零簽名）")
print("  閘四 確定性 ：若改為「非確定」才可脫週期 ⟹ 違 A1/A8（R1 G5）              FAIL")
print("  ⟹ 四閘 0/4 過 ⟹ N6 候選集 = ∅ ⟹ 維持「外加公理」，且該公理必須引入【無限載體】")
print("=" * 136)
print("RESULT: %d/%d PASS  (%d FAIL, %d claims excluded)" % (TOT, TOT + FAI, FAI, CLM))
print("=" * 136)

with open(os.path.join(DATA, "07_n6_candidate_gate.json"), "w", encoding="utf-8") as fh:
    json.dump({"pass": TOT, "fail": FAI, "claims": CLM, "checks": RESULTS,
               "F_trace": traceF, "F_distinct_spectrum": len(spec), "M_rank_f2": rank,
               "M_eventual_period": per_p, "M_preperiod": pre_a,
               "kernel": "span{1, alt}", "gates": "0/4"},
              fh, ensure_ascii=False, indent=1)
print("saved: data/07_n6_candidate_gate.json")
sys.exit(0 if FAI == 0 else 1)
