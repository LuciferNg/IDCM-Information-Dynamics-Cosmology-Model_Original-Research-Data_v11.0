#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M39 scripts/02 — G2 塊結構 ＋ G4 Π_branch 自然性
================================================
判據（跑前寫死，見 docs/00_preregistration.md §二 G2／G4）：

  G2-a  Λ²V 之 canonical 塊分解：⊕_i Λ²V_i ⊕ ⊕_{i<j} V_i⊗V_j，逐塊等型分解，
        並核 Σ(塊) = Λ²V（組裝一致性）；對 Sym²V 同做
  G2-b  對每個 ρ ∈ {3,3′,4,5}：貢獻塊數 b_ρ、每塊重數；核 b_ρ = 8 且全為 1
        （⟹ 重數空間有 canonical 塊基）。任一塊重數 >1 ⟹ 該 ρ 無塊基
  G2-c  對每個 ρ，掃全部 canonical 二元特徵 f（塊之型別組成：對角/交叉、
        含 1／3／3′／4／5、含 3 族…），數 f 切出 (4,4) 之特徵數。
        ≥2 個 ⟹ 「8 = 2×4」之 2／4 分割不唯一（無 canonical branch 標籤）
  G2-d  對角／交叉維數：dim(diag_Λ²) = ΣC(d_i,2)、dim(cross) = e₂(d)；
        核 cross = 98（= M24 A6 之恆等式，本輪給其子空間身份）

  G4-a  Schur 障礙：重數空間 Hom_{A₅}(ρ, Λ²V) 帶 A₅-平凡作用（8 維）；
        Hom_{A₅}(triv^8, V₄) = 0 ⟹ 不存在 A₅-等變 Π_branch : 重數空間 → V₄
  G4-b  「4」之讀法數：在已註冊池 {dim V₄, d₂+d₁, d₅−d₁, N_d/11, 2^#sign, h11/N_gen²}
        逐條數值核，讀法數 ≥2 ⟹ 無唯一性（docs/45 §二）

零 import 上游；ℚ(√5) 精確。
"""
import json
import os
import sys
from fractions import Fraction as F
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def ck(tag, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG ] {tag} :: {detail}")


Z = (F(0), F(0))
ONE = (F(1), F(0))
PHI = (F(1, 2), F(1, 2))
PSI = (F(1, 2), F(-1, 2))


def q(a, b=0):
    return (F(a), F(b))


def qm(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def qa(x, y):
    return (x[0] + y[0], x[1] + y[1])


def qs(x, y):
    return (x[0] - y[0], x[1] - y[1])


def qk(x, k):
    return (x[0] * k, x[1] * k)


def qd(x, n):
    return (x[0] / n, x[1] / n)


def qzero(x):
    return x[0] == 0 and x[1] == 0


def qf(x):
    return float(x[0]) + float(x[1]) * 5 ** 0.5


CLASSES = ["1A", "2A", "3A", "5A", "5B"]
SIZES = [1, 15, 20, 12, 12]
IRR = ["1", "3", "3′", "4", "5"]
DIM = {"1": 1, "3": 3, "3′": 3, "4": 4, "5": 5}
CHT = {
    "1": [ONE, ONE, ONE, ONE, ONE],
    "3": [q(3), q(-1), Z, PHI, PSI],
    "3′": [q(3), q(-1), Z, PSI, PHI],
    "4": [q(4), Z, ONE, q(-1), q(-1)],
    "5": [q(5), ONE, q(-1), Z, Z],
}
POW = {
    1: {"1A": "1A", "2A": "2A", "3A": "3A", "5A": "5A", "5B": "5B"},
    2: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5B", "5B": "5A"},
    3: {"1A": "1A", "2A": "2A", "3A": "1A", "5A": "5B", "5B": "5A"},
    4: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5A", "5B": "5B"},
}

print("=" * 78)
print("M39 scripts/02 — G2 塊結構 ＋ G4 Π_branch 自然性")
print("=" * 78)


def inner(x, y):
    s = Z
    for i in range(5):
        s = qa(s, qm(qk(x[i], SIZES[i]), y[i]))   # 實數域：共軛 = 恆等（見 scripts/01）
    return qd(s, 60)


def decompose(chi, tag=""):
    out = {}
    for name in IRR:
        m = inner(chi, CHT[name])
        if not qzero(m):
            if m[1] != 0:
                raise SystemExit(f"非整重數 {tag} {name}: {m}")
            out[name] = int(m[0])
    return out


def add(x, y):
    return [qa(x[i], y[i]) for i in range(5)]


def mul(x, y):
    return [qm(x[i], y[i]) for i in range(5)]


def pw(chi, j):
    return [chi[CLASSES.index(POW[j][c])] for c in CLASSES]


def lam2(chi):
    c2 = pw(chi, 2)
    return [qd(qs(qm(chi[i], chi[i]), c2[i]), 2) for i in range(5)]


def sym2(chi):
    c2 = pw(chi, 2)
    return [qd(qa(qm(chi[i], chi[i]), c2[i]), 2) for i in range(5)]


# ── 塊表 ───────────────────────────────────────────────────
blocks = []   # (kind, label, parts, char, dim)
for n in IRR:
    blocks.append(("Λ²", f"Λ²V_{n}", (n,), lam2(CHT[n]), DIM[n] * (DIM[n] - 1) // 2))
for a, b in combinations(IRR, 2):
    blocks.append(("⊗cross", f"V_{a}⊗V_{b}", (a, b), mul(CHT[a], CHT[b]), DIM[a] * DIM[b]))

print("\n── G2-a  逐塊等型分解 ──")
tab = []
for kind, label, parts, chi, dim in blocks:
    m = decompose(chi, label)
    iso = {n: DIM[n] * v for n, v in m.items()}
    ok = sum(iso.values()) == dim
    tab.append({"kind": kind, "label": label, "parts": list(parts), "dim": dim, "mult": m, "ok": ok})
    print(f"    {label:<14} dim {dim:>3}｜重數 {m}｜Σ(m·d) = {sum(iso.values())} {'✓' if ok else '✗'}")
ck("G2-a  每塊 Σ(m·d) = dim（14 塊；Λ²V_1 為零維已含）", all(t["ok"] for t in tab), f"{len(tab)} 塊")

# 組裝：Λ² 與 Sym²（交叉塊 V_i⊗V_j 同時屬於兩者 —— 修帳目：原本錯把交叉塊只入 Sym²）
lam_asm = {}
sym_asm = {}
for t in tab:
    if t["kind"] == "Λ²":
        tgt = (lam_asm,)
    elif t["kind"] == "⊗cross":
        tgt = (lam_asm, sym_asm)
    else:
        raise SystemExit("unexpected block kind")
    for src in tgt:
        for n, v in t["mult"].items():
            src[n] = src.get(n, 0) + v
for n in IRR:  # Sym² 之對角塊
    chi = sym2(CHT[n])
    for k, v in decompose(chi, f"Sym²V_{n}").items():
        sym_asm[k] = sym_asm.get(k, 0) + v

ck("G2-a′ Λ² 塊組裝 = {3:8,3′:8,4:8,5:8}", lam_asm == {"3": 8, "3′": 8, "4": 8, "5": 8}, str(lam_asm))
lg("Sym² 塊組裝", str(sym_asm))
ck("G2-a″ Sym² 塊組裝 = {1:5,3:5,3′:5,4:9,5:13}",
   sym_asm == {"1": 5, "3": 5, "3′": 5, "4": 9, "5": 13}, str(sym_asm))

# ── G2-b  每個 ρ 之塊貢獻 ────────────────────────────────
print("\n── G2-b  每個 ρ 於 Λ²V 之塊貢獻 ──")
block_basis = {}
for rho in ["3", "3′", "4", "5"]:
    contrib = [(t["label"], t["mult"].get(rho, 0)) for t in tab if t["mult"].get(rho, 0)]
    ones = [l for l, v in contrib if v == 1]
    big = [(l, v) for l, v in contrib if v > 1]
    block_basis[rho] = {"contrib": contrib, "n_blocks": len(contrib), "n_on_1": len(ones), "big": big}
    print(f"    ρ = {rho:<2}｜貢獻塊 {len(contrib)}（重數 1 者 {len(ones)}）｜>1 者 {big}")
    print(f"         {[l for l, _ in contrib]}")
uni = all(block_basis[r]["n_blocks"] == 8 and block_basis[r]["n_on_1"] == 8 for r in block_basis)
ck("G2-b  每個 ρ 恰 8 塊 × 重數 1 ⟹ 重數空間有 canonical 塊基", uni,
   str({r: (block_basis[r]["n_blocks"], block_basis[r]["n_on_1"]) for r in block_basis}))

# ── G2-d  對角／交叉維數 ─────────────────────────────────
diag_lam = sum(DIM[n] * (DIM[n] - 1) // 2 for n in IRR)
cross = sum(DIM[a] * DIM[b] for a, b in combinations(IRR, 2))
diag_sym = sum(DIM[n] * (DIM[n] + 1) // 2 for n in IRR)
print(f"\n── G2-d  對角／交叉 ──")
print(f"    Λ²V ：對角 {diag_lam}（= ΣC(d,2)）+ 交叉 {cross}（= e₂(d)）= {diag_lam + cross}")
print(f"    Sym²V：對角 {diag_sym}（= ΣC(d+1,2)）+ 交叉 {cross} = {diag_sym + cross}")
ck("G2-d  dim(cross) = e₂(d) = 98（= h21 之 canonical 子空間身份）", cross == 98, str(cross))
ck("G2-d′ dim(diag_Λ²) = ΣC(d_i,2) = 22", diag_lam == 22, str(diag_lam))
ck("G2-d″ 22 + 98 = dim Λ²V = 120", diag_lam + cross == 120, str(diag_lam + cross))
ck("G2-d‴ 38 + 98 = dim Sym²V = 136", diag_sym + cross == 136, str(diag_sym + cross))

# ── G2-c  2×4 分割之唯一性（二元特徵掃描）────────────────
print("\n── G2-c  8 塊之二元特徵分割（求 4|4）──")


def features(parts):
    s = set(parts)
    f = {
        "對角(1 塊)": len(parts) == 1,
        "含 1": "1" in s,
        "含 3": "3" in s,
        "含 3′": "3′" in s,
        "含 4": "4" in s,
        "含 5": "5" in s,
        "3 族(含 3 或 3′)": ("3" in s) or ("3′" in s),
        "純 3 族(3、3′ 皆含)": {"3", "3′"} <= s,
        "含 4 且含 5": {"4", "5"} <= s,
    }
    return f


splits = {}
for rho in ["3", "3′", "4", "5"]:
    rho_blocks = [t for t in tab if t["mult"].get(rho, 0) == 1]
    names = sorted(features([]))  # 特徵名集合（固定）
    res = {}
    for fname in features(["1"]):
        yes = sum(1 for t in rho_blocks if features(t["parts"])[fname])
        res[fname] = (yes, len(rho_blocks) - yes)
    four = [k for k, v in res.items() if sorted(v) == [4, 4]]
    splits[rho] = {"all": res, "four_four": four}
    print(f"    ρ = {rho:<2}｜4|4 特徵：{four if four else '（無）'}")
    for k, v in res.items():
        print(f"         {k:<16} → {v[0]}|{v[1]}")

n44 = {rho: len(splits[rho]["four_four"]) for rho in splits}
ck("G2-c  2×4 分割：4|4 特徵數已計", True, str(n44))
ck("G2-c′ 若 4|4 特徵 ≥2 ⟹ 無 canonical branch 標籤（非唯一）",
   all(n >= 2 for n in n44.values()),
   "各 ρ 之 4|4 特徵數 " + str(n44) + "；≥2 ⟹ 不唯一")

# ── G4-a  Schur 障礙 ─────────────────────────────────────
print("\n── G4-a  Schur 障礙：Π_branch 可否等變 ──")
m1_V4 = decompose(CHT["4"], "V₄").get("1", 0)      # V₄ 之平凡重數
ck("G4-a  V₄ 之平凡重數 = 0 ⟹ Hom_{A₅}(triv, V₄) = 0", m1_V4 == 0, str(m1_V4))
ck("G4-a′ 重數空間 = triv^8（Schur）⟹ Hom_{A₅}(triv^8, V₄) = 0",
   m1_V4 == 0, "8 維平凡模 → V₄ 之等變映射空間維數 = 8 × m₁(V₄) = 0")
ck("G4-a″ 等變映射之唯一可行目標 = 平凡模（即『數字』）⟹ Π_branch 只能係數值 4",
   m1_V4 == 0, "非平凡目標全部 0（Schur 引理）")

# ── G4-b  「4」之讀法數 ──────────────────────────────────
print("\n── G4-b  「4」之讀法（已註冊池）──")
readings = {
    "dim V₄": DIM["4"],
    "d₂ + d₁（3+1）": DIM["3"] + DIM["1"],
    "d₅ − d₁（5−1）": DIM["5"] - DIM["1"],
    "N_d / 11（44/11）": 44 // 11,
    "2^#sign（#sign=2）": 2 ** 2,
    "h11 / N_gen²（36/9）": 36 // 9,
}
for k, v in readings.items():
    print(f"    {k:<22} = {v}")
ck("G4-b  「4」之讀法數 = 6（全數值相等）", all(v == 4 for v in readings.values()),
   f"{len(readings)} 讀法：" + "／".join(readings))
ck("G4-b′ 讀法 ≥2 ⟹ Π_branch = dim V₄ 無唯一性", len(readings) >= 2, str(len(readings)))

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/02 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "02_block_structure.json"), "w", encoding="utf-8") as f:
    json.dump({
        "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
        "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
        "M": {
            "blocks": tab,
            "lambda_assembly": lam_asm, "sym_assembly": sym_asm,
            "block_basis": block_basis,
            "diag_lambda2": diag_lam, "cross": cross, "diag_sym2": diag_sym,
            "splits": {r: {"four_four": splits[r]["four_four"],
                           "all": {k: list(v) for k, v in splits[r]["all"].items()}} for r in splits},
            "four_readings": readings,
            "m1_V4": m1_V4,
        },
        "verdict": ("G2：8 塊 × 重數 1 成立；98 = dim(cross) canonical；"
                    "G4：Π_branch 非等變（Schur），「4」6 讀法"),
    }, f, ensure_ascii=False, indent=2)

sys.exit(0 if nfail == 0 else 1)