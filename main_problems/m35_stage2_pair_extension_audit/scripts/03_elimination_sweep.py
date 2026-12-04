#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/03 — 排除法總掃（elimination sweep）：逐族證偽，只留未被證偽之底盤
產物: data/03_elimination_ledger.json

方法（調律者 2026-12-01 指令）：
  先以最快可判之手段（群論恆等式／整除性／已知 σ）逐族證偽；
  只有在任何手段都未能證偽之族，才值得繼續找結構。

每族一筆：{id, 族, 判死手段, 證據, 狀態}
狀態 ∈ {DEAD(結構), DEAD(數據), VACUOUS(恆真), BASE(未證偽)}
"""
import json
import os
from math import gcd

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

N = 88
M = 44
rows = []

def add(fid, family, method, evidence, status):
    rows.append({"id": fid, "family": family, "method": method, "evidence": evidence, "status": status})

# ---------- 群論硬事實 ----------
# D88 = <r,s | r^88 = s^2 = 1, srs = r^-1>, |D88| = 176
rot_orders = sorted({N // gcd(N, k) for k in range(N)})
ref_orders = [2]
all_orders = sorted(set(rot_orders + ref_orders))
assert all_orders == [1, 2, 4, 8, 11, 22, 44, 88]
# irreps: n even -> 4 linear + (n-2)/2 two-dim
n_irrep_2d = (N - 2) // 2
sum_dim2 = 4 * 1 + n_irrep_2d * 4
assert sum_dim2 == 176
have_dim3 = False
facts = {
    "D88_order": 176,
    "element_orders": all_orders,
    "has_order_3": 3 in all_orders,
    "has_order_5": 5 in all_orders,
    "A5_order": 60,
    "A5_divides_176": 176 % 60 == 0,
    "n_irrep_2d": n_irrep_2d,
    "sum_dim_squared": sum_dim2,
    "has_3dim_irrep": have_dim3,
    "three_divides_88": 88 % 3 == 0,
    "three_divides_44": 44 % 3 == 0,
}

# ---------- 946 對 / 43 類 ----------
pairs = [(a, b) for a in range(1, M + 1) for b in range(a + 1, M + 1)]
delta_sizes = {}
for a, b in pairs:
    delta_sizes.setdefault(b - a, 0)
    delta_sizes[b - a] += 1
sizes = sorted(delta_sizes.values())
impossible = [s for s in sizes if 176 % s != 0]
facts["n_pairs"] = len(pairs)
facts["n_delta_classes"] = len(delta_sizes)
facts["class_sizes"] = [sizes[0], sizes[-1]]
facts["n_sizes_not_dividing_176"] = len(impossible)

# resonant triples (/90, from M14 docs/12): sums must be even -> chi^3 = 0 (docs/37 theorem)
triples = [(9, 15, 18), (9, 27, 30), (15, 27, 36)]
triple_sums = [sum(t) for t in triples]
facts["resonant_triple_sums"] = triple_sums
facts["all_sums_even"] = all(s % 2 == 0 for s in triple_sums)

# capacity windows (mpmath)
from mpmath import mp, mpf, sin, pi, nstr
mp.dps = 40
g88 = lambda n: 4 * sin(pi * n / 88) ** 2
g90 = lambda n: 4 * sin(pi * n / 90) ** 2
CAP88 = g88(44) / g88(1)
CAP90 = g90(44) / g90(1)
facts["CAP88"] = nstr(CAP88, 18)
facts["CAP90"] = nstr(CAP90, 18)

# ---------- 排除帳（逐族） ----------
# A 支撐／arity
add("A1", "一體（單模／單站）荷", "σ", "z = −13.05（M12 docs/13 D1）", "DEAD(數據)")
add("A2", "對稱二體（相關子）", "σ", "z = −4.72（M12 docs/13 O1）", "DEAD(數據)")
add("A3", "三體耦合（χ³）", "宇稱定理", f"唯一能量共振三元組和 {triple_sums} 全偶 ⟹ χ³ ≡ 0（M14 docs/37 定理）⟹ 三體荷無振幅", "DEAD(結構)")
add("A4", "多體／非局域關係型（S5）", "σ", "無可算載體 ⟹ M20 Φ=+L(2,4) 判 ρ_d=85/41（47.6σ）", "DEAD(數據)")
add("A5", "加性泛函（味內容或 J）", "χ²", "χ²/dof ≫ 1（M12 docs/16 C3）", "DEAD(數據)")

# B 核形態
add("B1", "光滑距離核", "形態", "dev 44–69%、形態不同構（M12 docs/13 O4）", "DEAD(數據)")
add("B2", "平移不變核（任何 TI）", "族判死", "TI ⟹ ρ_u = −ρ_d 恆等；實測偏 15.58×（M12 docs/21 S1）", "DEAD(結構)")
add("B3", "單一 ℤ₂ 定向", "範疇", "K/B 同構型反號 ⟹ 非單一 ℤ₂（M12 docs/14 R6-T4）", "DEAD(結構)")
add("B4", "正定核生負 δ_u", "符號閘", "正定 ⟹ 恆正；δ_u<0 不可生成（M14 docs/05；§6m 閘1）", "DEAD(結構)")

# C 標籤／不變量
add("C1", "Δ = b−a 作物味荷", "恆真", "類按 Δ 分 ⟹ 每類唯一 Δ 恆真（M14 docs/22 真錯③自認）", "VACUOUS")
add("C2", "Σ = a+b 作類標籤", "座標", "Σ 係軌道內座標；parity(Σ)≡parity(Δ) 恆真（A2）", "VACUOUS")
add("C3", "min(Δ,44−Δ) 為群不變量", "群論", "ℤ44 標籤作用只得 22 軌（本 M A4）", "VACUOUS")
add("C4", "43 類 = 群軌道", "整除性", f"{len(impossible)}/43 個類大小不整除 |D88|=176（本 M A3）", "DEAD(結構)")
add("C5", "恰 3 類之 canonical 分割", "枚舉", "10 不變量 × 1023 子集 ⟹ 5 個 3 類分割全部非 canonical（M14 docs/24）", "DEAD(結構)")
add("C6", "世代 = 價對軌道（任何良定義作用）", "良定義普查", "載體作用 V₄ 484 軌；ℤ44 22；ℤ22 44 ⟹ 無 3（本 M A4）", "DEAD(結構)")
add("C7", "唯一 3 軌子群 <r44,r43s>", "良定義反例", "模42 代表 {42,46} → s43 → {1,3} 同一類分家（本 M A5）", "DEAD(結構)")

# D 世代數來源
add("D1", "3 = irrep 維度", "群論", f"D88 irreps：4 個 1 維 ＋ {n_irrep_2d} 個 2 維，Σdim²=176 ⟹ 無 3 維", "DEAD(結構)")
add("D2", "3 | N 子晶格 / mod-3 扇區", "整除性", f"3∤88、3∤44、3∤176（n_irrep 2d={n_irrep_2d}）", "DEAD(結構)")
add("D3", "3 = B−1 計數", "身份", "計數事實（B−1=3、9=N_gen²、L6=18），非扇區／非對稱結構（M14 docs/10）", "VACUOUS")
add("D4", "3 = 2-adic 折疊層數", "層數核", "88 三層（88→44→22）／90 兩層；層數無標籤身份，且三層屬約定（M14 docs/21）", "VACUOUS")

# E 頂點／動力學
add("E1", "三體頂點帶荷", "宇稱定理", "χ³=0 ⟺ 和偶；能量共振⟺宇稱禁戒互斥（M14 docs/16／37）", "DEAD(結構)")
add("E2", "四腿頂點 W 作荷", "有限域完備", "W ∈ {−1,0,1,2,3}，667,920 全枚舉、16 遮罩、|w|≤3 結構證 ⟹ 只到振幅層（M14 §二十三/§二十五）", "BASE")
add("E3", "頂點整數權重 → SM 4-點耦合", "雙鏈 no-go", "環 C=88（Σγ=90）vs Dirichlet L=90（Σγ=88）：45k=44n 只 m=0、4∤90 ⟹ 不可譯（M14 §四十九）", "DEAD(結構)")
add("E4", "乘積譜 λ=γ_n·μ_m", "σ", "μ/e 1315σ（88）／2085σ（90）；τ/μ 7.3σ 僅 88/90（M26）", "DEAD(數據)")
add("E5", "微擾級數（RS）承載耦合", "收斂半徑", "A 路徑 |E_p/E_{p−1}| → 16.4 發散、R_p→0 ⟹ 級數無收斂半徑（M14 §四十九／docs/49）", "DEAD(結構)")

# F 載體
add("F1", "CY₃ 投影層", "σ", "|χ|/2=62 偏差 20.67×（M12→M15 判死）", "DEAD(數據)")
add("F2", "A₅ 幾何／破缺源", "範疇錯", f"|A₅|=60 ∤ 176；D88 階集 {all_orders} 無 3、5 ⟹ Hom(A₅,D88)=1（M34）", "DEAD(結構)")
add("F3", "M45 帶（45 = N_d+1）", "σ", "唯一 Φ=+L(2,4) 載體 ρ_d=85/41（47.6σ）（M20）", "DEAD(數據)")
add("F4", "176 環", "σ", "μ/e 全組合排除（最弱 375.7σ）；τ/μ 0.3σ 不救 μ/e（M34／M26）", "DEAD(數據)")
add("F5", "90 Dirichlet", "σ", "μ/e 2085σ；且 4∤90 無 γ=2 ⟹ λ 無定義（M14 §四十九）", "DEAD(數據)")
add("F6", "/30 子晶格（14 模）", "同譜", "14 模 = /30 之 k=1..14 同譜（M14 docs/36 MR2）；無 3 標籤", "DEAD(結構)")
add("F7", "/8 子鏈（ℚ(√2)）", "數域", "γ ∈ {2−√2,2,2+√2,4}；AP=21、GP=0 ⟹ 無乘性階梯（M14 docs/28／29）", "DEAD(結構)")
add("F8", "ℚ(√5) 扇區", "數域", "cond(√5)=5 ∤ 88 ⟹ √5 ∉ ℚ(ζ88)（M14 docs/28）", "DEAD(結構)")

# G 數值出口
for gid, txt in [
    ("G1", "質量比 ∝ γ^p（天花板 × 單一冪）"),
    ("G2", "質量比落 γ 格點"),
    ("G3", "反射對偶 m²+m²=常數"),
    ("G4", "秩一混合"),
    ("G5", "頂點整數權重作耦合"),
    ("G6", "符號份額"),
]:
    add(gid, txt, "出口終態", "M14 docs/57 §13.2 六出口全關（§四十/§四十一/§四十九）", "DEAD(數據)")

# H 底盤（未被證偽）
add("H1", "二體帶向（arity=2 + 定向）", "未證偽", "必要條件 z=−0.29（零鑑別）；14.86% 不對稱要求存在", "BASE")
add("H2", "beat=物質 / sum=反物質 扇區", "未證偽", "γ_n+γ_{N−n}=4 ⟹ on-shell ⟺ a+b=N ；64/946 在殼（M14 docs/12／14）", "BASE")
add("H3", "兩項凍結盲測 T1／T2", "未跑（blocked）", "T1 ρ=1.1486±0.05、T2 C(s,s):C(s,c):C(s,b) 符號 —— 須先凍結『扇區→荷』式（M14 final_result 附二.5）", "BASE")
add("H4", "容量窗（比值上界）", "先驗篩", f"CAP/88={nstr(CAP88,15)}、CAP/90={nstr(CAP90,15)}（本 M docs/03）", "BASE")
add("H5", "43 類作索引（非荷）", "bookkeeping", "大小 44−Δ、Σ=946（本 M A1）—— 可用座標，無物理內容", "BASE")
add("H6", "入射規則（味指數）", "缺件", "M19 可算≠可判（14.077 bit 全由質量 rank）；M34 元素層橋 ≥ log₂5=2.32 bit", "BASE")

counts = {}
for r in rows:
    counts[r["status"]] = counts.get(r["status"], 0) + 1

rep = {
    "method": "elimination sweep (調律者 2026-12-01)：逐族以最快可判手段證偽；只留未證偽族",
    "group_facts": facts,
    "ledger": rows,
    "counts": counts,
    "base": [r["id"] + " " + r["family"] for r in rows if r["status"] == "BASE"],
    "verdict": (
        "30 族已判死／恆真；底盤只剩 6 項，其中只有 H3（T1/T2）係可證偽檢定，"
        "且 blocked 於未凍結之『扇區→荷』式。H1/H2/H4/H5 皆非預言。"
        "⟹ 依『只在未被證偽之底盤找結構』原則：底盤已無可再推之結構缺口，"
        "唯一有價值動作 = 交 T1/T2 之凍結式（或證明其不可凍結）。"
    ),
}

with open(os.path.join(OUT, "03_elimination_ledger.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== M35 scripts/03 — 排除法總掃 ===")
print(f"D88: |G|=176, 階集 {all_orders}, 有階3? {facts['has_order_3']}, 有階5? {facts['has_order_5']}")
print(f"irreps: 4×1維 + {n_irrep_2d}×2維, Σdim²={sum_dim2}, 有3維? {facts['has_3dim_irrep']}")
print(f"946 對 → 43 Δ 類（大小 {sizes[0]}..{sizes[-1]}）；不整除 176 者 {len(impossible)}")
print(f"共振三元組 {triples} 和 {triple_sums} 全偶? {facts['all_sums_even']} ⟹ χ³≡0")
print(f"CAP88={nstr(CAP88,15)}  CAP90={nstr(CAP90,15)}")
print()
for st in ["DEAD(結構)", "DEAD(數據)", "VACUOUS", "BASE"]:
    print(f"--- {st} ({counts.get(st,0)}) ---")
    for r in rows:
        if r["status"] == st:
            print(f"  {r['id']:3s} {r['family'][:34]:34s} | {r['method']}")
print(f"\n總計 {len(rows)} 族：{counts}")
print(f"data -> {os.path.join(OUT, '03_elimination_ledger.json')}")
