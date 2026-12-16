#!/usr/bin/env python3
"""第三輪（R9）：份額分子之「單層可分解性」 —— 三分割係唔係可能？

問題（M61 12-16 ② 之後浮出）：`Ω_m = 19 = 16 + 3` 之內部 16:3 分割有無模／層支撐？
三條候選身份喺 A₅ 同值：3 = B−1（= γ_max−1）／3 = 一個 3-維不可約之維度／3 = 二階群非平凡特徵標數。

判準（先凍結）：
  F1 若四個分子（41, 19, 16, 3）皆可寫成【同一層】原子之互斥子集和 ⟹ 三分割可能
  F2 若至少一個分子在同一層內無法分解，或子集互相重疊 ⟹ 三分割不可能（只可作份額恆等式）

層：
  層 A = A₅ 不可約之平方 {1, 9, 9, 16, 25}（Σ = 60）
  層 B = 階 4 群之非平凡特徵標數 = 3（文獻式，docs/11）
"""
from itertools import combinations
import mpmath as mp
mp.mp.dps = 25

PASS = FAIL = 0
def chk(name, ok, detail=""):
    global PASS, FAIL
    if ok: PASS += 1; print(f"  [PASS] {name}  {detail}")
    else:  FAIL += 1; print(f"  [FAIL] {name}  {detail}")

print("=" * 78)
print("§T1 層 A 原子之窮盡子集和（2⁵ = 32 個）")
ATOMS = [1, 9, 9, 16, 25]                     # 對應 d = 1, 3, 3′, 4, 5
subs = {}
for r in range(len(ATOMS) + 1):
    for idx in combinations(range(len(ATOMS)), r):
        s = sum(ATOMS[i] for i in idx)
        subs.setdefault(s, []).append(tuple(i for i in idx))
print(f"  可得和 = {sorted(subs)}")
for target in (41, 19, 16, 3):
    reps = subs.get(target, [])
    pretty = [[ATOMS[i] for i in t] for t in reps]
    print(f"  {target:3d} ⟹ {pretty if pretty else '【無分解】'}")

chk("41 可分解（唯一）= {16, 25}", subs.get(41) == [(3, 4)], f"{subs.get(41)}")
chk("19 可分解（唯一）= {1, 9, 9}", subs.get(19) == [(0, 1, 2)], f"{subs.get(19)}")
chk("16 可分解（唯一）= {16}", subs.get(16) == [(3,)], f"{subs.get(16)}")
chk("3 在層 A 內【無分解】", 3 not in subs, f"3 ∈ 可得和？{3 in subs}")

print("\n§T2 三分割之可能性（互斥覆蓋）")
t41, t19, t16 = set(subs[41][0]), set(subs[19][0]), set(subs[16][0])
print(f"  41 之原子集 = {t41} ；16 之原子集 = {t16} ⟹ 交集 {t41 & t16}")
chk("41 與 16 之原子集相交（非互斥）", bool(t41 & t16), f"{sorted(t41 & t16)}")
chk("3 無原子集 ⟹ 無法納入任何覆蓋", 3 not in subs, "")
chk("⟹ 三分割不可能（F2 成立）", bool(t41 & t16) and (3 not in subs), "只可作份額恆等式")

print("\n§T3 A₅ 專有性：切點 d = B = 4（B 為譜側輸入，非群側 max dim）")
B = 4
GROUPS = {
    "A₄":  [1, 1, 1, 3],
    "S₄":  [1, 1, 2, 3, 3],
    "A₅":  [1, 3, 3, 4, 5],
    "S₅":  [1, 1, 4, 4, 5, 5, 6],
    "A₆":  [1, 5, 5, 8, 8, 9, 10],
}
print(f"  {'群':4s} {'dims':22s} {'Σd':>4s} {'Σd²':>5s} {'<4':>4s} {'≥4':>5s} {'#3維':>5s}")
splits = {}
for g, ds in GROUPS.items():
    low = sum(d*d for d in ds if d < B); high = sum(d*d for d in ds if d >= B)
    splits[g] = (low, high)
    print(f"  {g:4s} {str(ds):22s} {sum(ds):4d} {sum(d*d for d in ds):5d} {low:4d} {high:5d} {sum(1 for d in ds if d == 3):5d}")

chk("只有 A₅ 之平方切分 = 19 : 41", splits["A₅"] == (19, 41),
    f"A₅ {splits['A₅']}；他群 {[(g, v) for g, v in splits.items() if g != 'A₅']}")
chk("Σd = 16 = B² 亦只有 A₅", [g for g, ds in GROUPS.items() if sum(ds) == B*B] == ["A₅"],
    f"{[g for g, ds in GROUPS.items() if sum(ds) == B*B]}")
print("  註：B = 4 係譜側固定輸入（γ_max），唔係群側 max dim ⟹")
print("      「3 = B−1」與「3 = 一個 3-維不可約」在本框架內【無分離自由度】，")
print("      兩者只可並存；判別只能靠「3 是否需要模身份」，而 §T1/T2 已答：層 A 內無 3。")
chk("切點必須取 d = B = 4 而非 d = max dim = 5",
    (sum(d*d for d in GROUPS["A₅"] if d < 5), sum(d*d for d in GROUPS["A₅"] if d >= 5)) == (35, 25),
    "d≥5 切法給 35 : 25 ≠ 19 : 41 ⟹ 排除 max-dim 讀法")

print("\n§T4 判詞")
print("  ① Ω_Λ=41、Ω_m=19、Ω_dm=16 皆為層 A（A₅ 平方）之互斥子集和 —— 但 16 ⊂ 41。")
print("  ② Ω_b=3 在層 A 內無分解；其唯一結構身份（B−1 = 階 4 群非平凡特徵標）屬層 B。")
print("  ③ ⟹ 三分帳跨層（A + B）且層 A 內已重疊 ⟹ 單層三分割不可能；表述只可為份額恆等式。")

print("\n" + "=" * 78)
print(f"SUMMARY PASS={PASS} FAIL={FAIL}")
raise SystemExit(0 if FAIL == 0 else 1)