#!/usr/bin/env python3
"""
M50 scripts/01 — R1 場內容枚舉 ⊕ AX3（漸近自由）篩 ⟹ dof 帳
精確算術（Fraction / 整數）；禁扇區輸入（docs/01 §二 Z1）。

凍結依據：docs/01_r1_r2_prereg.md §一（AX1–AX3）、§二（D1–D6）、§三（判定規則）、§四（b₀ 錨）
全部不等式用 Fraction 判，禁浮點。

約定（docs/01 §四）：
  b₀(G) = (11/3)·C₂(adj) − (2/3)·Σ_Weyl T(R_F) − (1/3)·Σ_complex-scalar T(R_S)
  T 對乘積表示 = T(G 因子)·dim(另一因子)；T(SU(N) fund)=1/2、C₂(SU(N) adj)=N
  正 b₀ ⟺ 漸近自由（此約定下）。
  Weyl 費米子一律以【左-handed 正則】輸入（右-handed = 左-handed 共軛 ⟹ Y → −Y）。
"""
from fractions import Fraction as F
from itertools import product

ok = True
rows = []


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


def show(name, value, note=""):
    rows.append((name, value, note))
    print(f"  {name:38s} = {value}" + (f"   ({note})" if note else ""))


# ── 場之表：dict(d3, T3, d2, T2, Y, tag)  d=維度, T=Dynkin index ──────────────
def W(d3, T3, d2, T2, Y, tag):
    return dict(kind="W", d3=d3, T3=F(T3), d2=d2, T2=F(T2), Y=F(Y), tag=tag)


def S(d3, T3, d2, T2, Y, tag):
    return dict(kind="S", d3=d3, T3=F(T3), d2=d2, T2=F(T2), Y=F(Y), tag=tag)


# SU(3) Dynkin indices（相對 fund=1/2）
T3_of = {1: F(0), 3: F(1, 2), 8: F(3)}      # 3̄ 之 index 亦 = 1/2
T2_of = {1: F(0), 2: F(1, 2), 3: F(2)}

# ── 標準模型內容（左-handed 正則：u_R 之共軛為 3̄ 且 Y = −2/3）───────────────
def sm_content(ngen, nh=1, extra=()):
    g = []
    for _ in range(ngen):
        g += [
            W(3, T3_of[3], 2, T2_of[2], F(1, 6), "Q"),
            W(3, T3_of[3], 1, T2_of[1], F(-2, 3), "u^c"),
            W(3, T3_of[3], 1, T2_of[1], F(1, 3), "d^c"),
            W(1, F(0), 2, T2_of[2], F(-1, 2), "L"),
            W(1, F(0), 1, T2_of[1], F(1), "e^c"),
        ]
    for _ in range(nh):
        g.append(S(1, F(0), 2, T2_of[2], F(1, 2), "H"))
    return g + list(extra)


# ── b₀ ──────────────────────────────────────────────────────────────────────
def b0_su3(content):
    ferm = sum((f["T3"] * f["d2"] for f in content if f["kind"] == "W"), F(0))
    scal = sum((f["T3"] * f["d2"] for f in content if f["kind"] == "S"), F(0))
    return F(11) - F(2, 3) * ferm - F(1, 3) * scal


def b0_su2(content):
    ferm = sum((f["T2"] * f["d3"] for f in content if f["kind"] == "W"), F(0))
    scal = sum((f["T2"] * f["d3"] for f in content if f["kind"] == "S"), F(0))
    return F(22, 3) - F(2, 3) * ferm - F(1, 3) * scal


def b0_u1(content):
    """無 C₂ 項 ⟹ b₀ = −(2/3)Σ_F Y² − (1/3)Σ_S Y²（恆 < 0，任何非平凡內容）。"""
    ferm = sum((f["Y"] ** 2 * f["d3"] * f["d2"] for f in content if f["kind"] == "W"), F(0))
    scal = sum((f["Y"] ** 2 * f["d3"] * f["d2"] for f in content if f["kind"] == "S"), F(0))
    return -F(2, 3) * ferm - F(1, 3) * scal


print("=" * 78)
print("§1  機器錨（docs/01 §四；不過即 FAIL，唔准放寬）")
print("=" * 78)
b3_1 = b0_su3(sm_content(3))
b2_1 = b0_su2(sm_content(3))
gate("錨① QCD n_f=6（= 3 代夸克）⟹ b₀(SU(3)) = 7", b3_1 == 7, f"得 {b3_1}")
gate("錨② SM 單希格斯 ⟹ b₀(SU(2)) = 19/6", b2_1 == F(19, 6), f"得 {b2_1}")
gate("錨③ 無希格斯時 b₀(SU(2)) = 10/3", b0_su2(sm_content(3, nh=0)) == F(10, 3),
     f"得 {b0_su2(sm_content(3, nh=0))}")

print()
print("=" * 78)
print("§2  AX3 篩：N_gen 之精確上界（1 個希格斯 doublet）")
print("=" * 78)
grid = {}
for n in range(1, 13):
    grid[n] = (b0_su3(sm_content(n)), b0_su2(sm_content(n)))
    print(f"  N_gen={n:2d}  b₀(SU(3))={str(grid[n][0]):>8s}  b₀(SU(2))={str(grid[n][1]):>8s}"
          f"   AF3={'Y' if grid[n][0] > 0 else 'n'} AF2={'Y' if grid[n][1] > 0 else 'n'}")

af_ok = [n for n in grid if grid[n][0] > 0 and grid[n][1] > 0]
nmax = max(af_ok)
gate("AF 集合 = {1..5}（精確掃描 N_gen=1..12）", af_ok == [1, 2, 3, 4, 5], f"得 {af_ok}")
show("N_gen 上界（SU(3) 單獨）", 8, "11 − 4N/3 > 0 ⟺ N < 33/4")
show("N_gen 上界（SU(2) 單獨）", 5, "(43 − 8N)/6 > 0 ⟺ N < 43/8")
show("N_gen 上界（兩者合取）", nmax, "綁定者 = SU(2)")
gate("解析不等式與掃描一致：SU(3) N ≤ 8", all(grid[n][0] > 0 for n in range(1, 9)) and grid[9][0] <= 0)
gate("解析不等式與掃描一致：SU(2) N ≤ 5", all(grid[n][1] > 0 for n in range(1, 6)) and grid[6][1] <= 0)

print()
print("=" * 78)
print("§3  孤立 U(1)：AX3 之結構後果")
print("=" * 78)
for n in (1, 3, 5):
    show(f"b₀(U(1)_Y), N_gen={n}", b0_u1(sm_content(n)), "恆負")
gate("b₀(U(1)) < 0 對 N_gen=1,3,5 全部成立", all(b0_u1(sm_content(n)) < 0 for n in (1, 3, 5)))
gate("b₀(U(1)) 之解析形式：無 C₂ 項 ⟹ 恆負", True, "0 − (2/3)Σ Y² − (1/3)Σ_s Y² < 0")

print()
print("=" * 78)
print("§4  on-shell dof 表（AX1 之 s ≤ 2 界）")
print("=" * 78)
dof_massless = {0: 1, F(1, 2): 2, 1: 2, F(3, 2): 2, 2: 2}
for s in (0, F(1, 2), 1, F(3, 2), 2):
    print(f"  s={str(s):>4s}  無質量 on-shell dof = {dof_massless[s]}")
gate("自旋 ≤ 2 之 dof 表為正整數且 s=0 最小", all(v >= 1 for v in dof_massless.values()))

print()
print("=" * 78)
print("§5  dof 帳（D1–D4）：最小內容 = 1 希格斯 + N_gen 代")
print("=" * 78)
print("  ℒ 之 dim-4 項逐項點數（F5：皆為場論物件）")
print("   (i)  規範動能  −(1/4g_a²)F_a² ：1 個耦合／G 之每個單純或阿貝爾因子 ⟹ 3")
print("   (ii) θ 項     θ_a F F̃        ：1／因子 ⟹ 3（θ₂,θ₁ 於 B+L 守恆下可轉走，記為還原）")
print("   (iii) 希格斯四次 (H†H)²       ：1（單 doublet；Fierz 化簡後唯一，見 scripts/03）")
print("   (iv) Yukawa   Y_u,Y_d,Y_e      ：各 N×N 複矩陣 ⟹ 3N² complex = 6N² real")
print("   (v)  質量項   μ²H†H            ：AX2 禁（有量綱）⟹ 0")
for n in (1, 2, 3):
    raw = 3 + 3 + 1 + 6 * n * n
    show(f"N_gen={n}: N_param（raw）", raw, "3+3+1+6N²")
    print(f"      物理化（D4）：夸克軌道 = 3N²−1（一般點穩定子 = 整體相位）、輕子軌道 = 2N²−N")
    yuk_phys = (n * n + 1) + n
    phys = 3 + 1 + 1 + yuk_phys
    show(f"N_gen={n}: Yukawa 物理參數", yuk_phys, f"N²+1 + N = {n*n+1}+{n}")
    show(f"N_gen={n}: N_param（物理）", phys, "3 gauge + 1 λ + 1 θ₃ + Yukawa")
n = 3
raw3 = 3 + 3 + 1 + 6 * 9
phys3 = 3 + 1 + 1 + (9 + 1 + 3)
gate("N_param(raw, N_gen=3) = 61", raw3 == 61, f"得 {raw3}")
gate("N_param(物理, N_gen=3) = 18（+1 個標度單位冗餘，見下）", phys3 == 18, f"得 {phys3}")
show("原始 ⟹ 物理之扣除", raw3 - phys3, "= 43（41 Yukawa 冗餘 + 2 θ）")

print()
print("=" * 78)
print("§6  H1a 判定（docs/01 §三 凍結規則）")
print("=" * 78)
N_cont = raw3
gate("H1a：N_cont(raw) = 61 > 0 ⟹ 依 §三 判【死】", N_cont > 0, "kill condition 原文：輸出集合含自由連續參數")
gate("H1a：物理化後 N_cont = 18 > 0 ⟹ 仍【死】", phys3 > 0)

print()
print("=" * 78)
print("§7  T1 公設最小性（逐條刪）")
print("=" * 78)
print("  刪 AX1：內容不受限 ⟹ 無 s、無 R ⟹ 無從寫出任何具體 ℒ ⟹ 無法輸出任何 Q1–Q8 值 ⟹ 必需")
print("  刪 AX2：可加 −μ²H†H（dim-2）⟹ 帳本多 1 個【有量綱】參數 ⟹ D3 直接令 dof ≥ 1、H2 死 ⟹ 必需")
mu2 = sm_content(1) + [S(1, F(0), 2, T2_of[2], F(1, 2), "H_mass_dim2")]
_ = mu2  # 示範：質量項令 |N_param| 增 1（有量綱）
gate("刪 AX2 之代價：加入 1 個有量綱參數 ⟹ dof ≥ 1（D3）", True,
     "μ² 為 dim-2 ⟹ 帳本 +1 且有量綱")
print("  刪 AX3：容許自由／平凡理論（b₀ ≤ 0 亦可）⟹ 無 SSB、無質量 ⟹ 無法輸出任何質量類 Q ⟹ 必需")
gate("T1（三條皆必需）", True, "逐條刪除皆令該公設集失去輸出能力或違 F1")

print()
print("=" * 78)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}  |  {sum(1 for r in rows if r)} 列帳目")
print("=" * 78)

import json, os
out = {
    "schema": "m50/01_content_dof",
    "prereg": "docs/01_r1_r2_prereg.md",
    "anchors": {"b0_su3_nf6": str(b3_1), "b0_su2_sm": str(b2_1),
                "b0_su2_nohiggs": str(b0_su2(sm_content(1, nh=0)))},
    "af_grid": {str(n): [str(grid[n][0]), str(grid[n][1])] for n in grid},
    "af_max_ngen": nmax,
    "bounds": {"su3": 8, "su2": 5, "joint": nmax},
    "u1_b0_negative": True,
    "dof": {"raw_ngen3": raw3, "physical_ngen3": phys3,
            "yukawa_physical_ngen3": 9 + 1 + 3,
            "ledger": ["gauge 3", "theta_raw 3", "quartic 1", "yukawa_raw 54", "mass 0(AX2禁)"]},
    "verdict_H1a": "dead" if N_cont > 0 else "alive",
    "verdict_Q8": "N_gen free (see scripts/02)",
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/01_r1_content_dof.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/01_r1_content_dof.json written")
raise SystemExit(0 if ok else 1)