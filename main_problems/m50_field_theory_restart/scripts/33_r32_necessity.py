#!/usr/bin/env python3
"""
M50 scripts/33 — R32：32 + 12 之強制性
問：為何載體要同時包含頂點型（32）與 4 維型（12）？32+12 是否僅為幾何巧合？
答之結構鏈（本輪驗）：
  ① 內容需 16 個 state（R23）
  ② 無冗餘副本（每個 irrep 至多一次）⟹ dim 16 之模組【唯一】= 全 irrep 各一（R27 B1）
  ③ 該模組含 4 ⟹ 4 之出現係【被逼出】，非可選
  ④ ⟹ 44 = Σd(d−1) 自動；32 / 12 之分裂係「頂點表示含哪些 irrep」之群論事實（R31）
判準依 docs/59_r32_prereg.md。
"""
from fractions import Fraction as Fr
import itertools
import json
import os

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


LAB = ["1", "3", "3'", "4", "5"]
DIMS = [1, 3, 3, 4, 5]
OUT = {"1": "1", "3": "3'", "3'": "3", "4": "4", "5": "5"}
VERT = {"1", "3", "3'", "5"}          # R31 機核：頂點表示所含 irrep
N = len(LAB)


def enumerate_mods(target, cap_mult):
    """所有『每 irrep 至多 cap_mult 次』且維數和 = target 之多重集"""
    out = []

    def rec(i, rem, cur):
        if i == N:
            if rem == 0:
                out.append(tuple(cur))
            return
        for m in range(cap_mult + 1):
            v = m * DIMS[i]
            if v <= rem:
                rec(i + 1, rem - v, cur + [m])
    rec(0, target, [])
    return out


print("=" * 84)
print("§W1  ① 內容 16 ＋ ② 無冗餘副本 ⟹ 模組唯一")
print("=" * 84)
mods1 = enumerate_mods(16, 1)
print(f"  每 irrep 至多一次、維數和 = 16 之多重集：{len(mods1)} 個")
for m in mods1:
    print("    " + " ⊕ ".join(f"{c}·{LAB[i]}" for i, c in enumerate(m) if c))
gate("W1.1 唯一 = 全 irrep 各一（{1,3,3',4,5}）", len(mods1) == 1)
full = mods1[0]
gate("W1.2 該模組包含 4（m_4 = 1）⟹ 4 之出現係被逼出", full[LAB.index("4")] == 1)

mods2 = enumerate_mods(16, 2)
print(f"\n  若放寬至【每 irrep 至多兩次】：{len(mods2)} 個解")
print(f"  ⟹ 「無冗餘副本」係承載條件（若放寬，唯一性即失）⟹ 該原則係假設，非定理")

print()
print("=" * 84)
print("§W2  模組之 Out(A₅) 穩定性（ℤ₂ 封閉）")
print("=" * 84)
stable = all(full[LAB.index(nm)] == full[LAB.index(OUT[nm])] for nm in LAB)
print(f"  m_i 與 m_Out(i) 逐對比較：{[(nm, OUT[nm], full[LAB.index(nm)], full[LAB.index(OUT[nm])]) for nm in LAB]}")
gate("W2.1 模組 Out-穩定（3 與 3' 同重數）⟹ 對 ℤ₂ 手性封閉", stable)

# 是否存在 dim 16、mult ≤ 1、Out-穩定 而不含 4 者？
alt = [m for m in mods1
       if all(m[LAB.index(nm)] == m[LAB.index(OUT[nm])] for nm in LAB)
       and m[LAB.index("4")] == 0]
print(f"  dim 16、mult ≤ 1、Out-穩定、且【不含 4】之模組：{len(alt)} 個")
gate("W2.2 ★ 不存在此類模組 ⟹ 在給定條件下 4 不可省", len(alt) == 0)

print()
print("=" * 84)
print("§W3  44 之自動性與 32/12 之來源")
print("=" * 84)
per = {nm: DIMS[LAB.index(nm)] * (DIMS[LAB.index(nm)] - 1) for nm in LAB}
tot44 = sum(full[i] * per[LAB[i]] for i in range(N))
v32 = sum(per[nm] for nm in LAB if nm in VERT and full[LAB.index(nm)] > 0)
print(f"  Σ m_i d_i(d_i−1) = {tot44}")
print(f"  其中頂點表示所含 irrep（{sorted(VERT)}）之部分 = {v32}")
print(f"  其餘（4 維）之部分 = {tot44 - v32}")
gate("W3.1 模組之 Σd(d−1) = 44（自動，非額外條件）", tot44 == 44)
gate("W3.2 分裂 32 + 12 = 44（32 來自頂點型 irrep，12 來自 4）", v32 == 32 and tot44 - v32 == 12)

print()
print("=" * 84)
print("§W4  對照：若內容只有 15 個 state（無 ν_R）")
print("=" * 84)
mods15 = enumerate_mods(15, 1)
print(f"  dim 15、mult ≤ 1 之解：{len(mods15)} 個")
for m in mods15:
    print("    " + " ⊕ ".join(f"{c}·{LAB[i]}" for i, c in enumerate(m) if c))
t15 = sum(mods15[0][i] * per[LAB[i]] for i in range(N))
gate("W4.1 dim 15 亦唯一（= 全取減平凡）且其 Σd(d−1) 亦 = 44", len(mods15) == 1 and t15 == 44,
     f"Σd(d−1) = {t15}")
print("  ⟹ 44 對【是否含平凡 irrep】不敏感（因 d(d−1) = 0 for d=1）⟹ 與 R23 之 44 = Σd² − Σd 一致")

print()
print("=" * 84)
print("§判詞")
print("=" * 84)
print("  ① 32 + 12 之『強制性』來源並非幾何，而係三條結構條件之合成：")
print("     (a) 內容 16 state（R23／R27）")
print("     (b) 無冗餘副本（每 irrep 至多一次）—— 此為原則（假設），非定理")
print("     (c) 上述 ⟹ 模組唯一 = 全 irrep 各一 ⟹ 4 被逼出（不可省，W2.2 機核）")
print("  ② 44 = Σd(d−1) 係模組之自動後果；32 / 12 之分裂係【頂點表示含哪些 irrep】之群論事實")
print("     ⟹ 32+12 唔係新假設，係兩件已證事實之交集")
print("  ③ 故此問題【關閉】：4 之出現由內容 size ＋ 無冗餘副本逼出；幾何只決定其可見性")
print("  ※ 敍述，不作 gate")

print()
print("=" * 84)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 84)

out = {
    "schema": "m50/33_r32_necessity",
    "prereg": "docs/59_r32_prereg.md",
    "dim16_mult1_solutions": len(mods1),
    "module": {LAB[i]: full[i] for i in range(N)},
    "out_stable": stable,
    "dim16_outstable_without_4": len(alt),
    "dim16_mult2_solutions": len(mods2),
    "sum_ddm1": tot44, "vertex_part": v32, "four_part": tot44 - v32,
    "dim15_mult1_solutions": len(mods15), "dim15_sum_ddm1": t15,
    "verdict": ("The 32+12 split of 44 is not an independent geometric coincidence: the content requires 16 states and "
                "with 'no redundant copies' the module is unique (all five irreps once), which forces the 4-dim irrep "
                "in (machine: no dim-16, multiplicity<=1, Out-stable module omits the 4). Hence 44 = sum d(d-1) is "
                "automatic and the 32/12 split is fixed by which irreps the icosahedral vertex representation carries."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/33_r32_necessity.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/33_r32_necessity.json written")
raise SystemExit(0 if ok else 1)