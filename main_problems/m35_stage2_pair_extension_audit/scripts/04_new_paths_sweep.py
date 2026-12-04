#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/04 — 未用路徑（N）＋ 非 IDCM 理論（X）之排除閘掃描
產物: data/04_new_paths_sweep.json

判準沿用 docs/06 之 FALSIFY-FIRST GATE：
  G1 可作用   G2 夠 bit（≥ log₂5 = 2.321928）   G3 可達（可達集於 3σ 非空）
另加 G0：是否已被既有記錄判死（禁重推）。
"""
import json
import os
from math import gcd, log2
from fractions import Fraction

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

NEED_BITS = log2(5)  # M34 floor
rows = []

def add(i, name, kind, g1, g2, g3, verdict, note):
    rows.append({"id": i, "name": name, "kind": kind, "G1": g1, "G2": g2, "G3": g3,
                 "verdict": verdict, "note": note})

# ---------- 共用群論事實 ----------
N = 88
orders = sorted({N // gcd(N, k) for k in range(N)} | {2})
n_irrep_2d = (N - 2) // 2
irrep_dims = [1, 1, 1, 1] + [2] * n_irrep_2d
assert sorted(set(irrep_dims)) == [1, 2]
facts = {
    "D88_orders": orders,
    "irrep_dims": sorted(set(irrep_dims)),
    "n_irreps": len(irrep_dims),
    "sum_dim_sq": sum(d * d for d in irrep_dims),
    "max_fusion_channels": max(irrep_dims),   # abelian anyon fusion multiplicity bound
    "need_bits": round(NEED_BITS, 6),
}

# ---------- N 系列：IDCM 內未用路徑 ----------
# N1 tree-layer index（K_tree 層號）作味
# 樹 B=4；88 站之層分配: N_d=44 chain 站, tree 分層 B^d
levels = []
cum = 1
d = 0
while cum < 4096:
    levels.append((d, cum))
    cum += 4 ** d
    d += 1
facts["tree_levels_until_4096"] = levels

add("N1", "K_tree 層號 d 作味指數（從未用）", "N",
    "✅（分層存在）", f"❌ 層數 {len(levels)}；log₂{len(levels)}={log2(len(levels)):.3f} < {NEED_BITS:.3f}",
    "❌ 層號無比值可達集", "DEAD",
    "層號係單調索引，與質量比無耦合；且 bit 不足")

# N2 orbifold S¹/ℤ2 holonomy（對合 n↔88−n 之不動點）
# 88-cycle / Z2: 不動點 = 位置 0 與 44（固定於反射）
fixed_points = [0, 44]
# orbifold Wilson line (trivial gauge structure) 取值 {0, 1/2}（即相位 {1, -1}）
wl_values = [Fraction(0), Fraction(1, 2)]
wl_bits = log2(len(wl_values)) * 1  # 每固定點 1 bit 之獨立選擇
facts["orbifold_fixed_points"] = fixed_points
facts["orbifold_wilson_values"] = [str(v) for v in wl_values]
facts["orbifold_bits"] = wl_bits
add("N2", "S¹/ℤ2 orbifold + 離散 Wilson line（從未用）", "N",
    "✅（對合真實存在；不動點 0、44）", f"⚠ 每固定點 1 bit；兩點最多 {2*wl_bits:.3f} bit < {NEED_BITS:.3f}",
    "❌ 無比值映射", "DEAD",
    f"容量短 {NEED_BITS - 2*wl_bits:.3f} bit；且 Wilson line 只給相位，唔給幅度")

# N3 部分序 / order-ideal 標籤（K_chain⊗K_tree 之 poset）
add("N3", "poset order-ideal 標籤（從未用）", "N",
    "✅", "✅（order ideals 數遠 >5）", "❌ 無觀測耦合；理想集與 γ 譜無關",
    "DEAD", "純組合計數，無物理通道")

# N4 MERA 遞歸深度／分形（ZK1）
add("N4", "MERA 遞歸深度 d_eff（ZK1；M30→M26 未承接）", "N",
    "⚠ 未建", "⚠ 未判", "⚠ 未判",
    "OPEN",
    "唯一未測之 IDCM 內路徑；但目標係 M₀ 標度，非味；須先證其能給比值譜")

# N5 同步／去同步交換（M2 互換律）
add("N5", "sync/desync 交換律作味源", "N",
    "✅（m/M₀ + E_sync = Σγ = 90 已證）", "❌ 交換律係恆等，0 bit", "❌",
    "DEAD", "恆等式（M2）；不可作標籤來源")

# N6 K_chain 以外之 180 鏈 / 176 環
add("N6", "m=180／176 鏈作味載體", "N",
    "✅", "✅（值集大）", "❌ μ/e 全排除（最弱 176 環 375.7σ）",
    "DEAD", "M34/M26 已判")

# N7 Hochschild／derivation 代數上同調（從未用）
add("N7", "算子代數上同調（derivation/Hochschild）作味", "N",
    "⚠ 未建", "⚠", "❌ 與 γ 譜無耦合（代數結構不帶質量標度）",
    "DEAD", "無標度耦合；且交換代數已證對角（單標籤定理）")

# N8 嵌入之 30 等價實現（已列 docs/08 L3）
add("N8", "88 格 30 等價實現（O182）", "N",
    "✅", f"✅ log₂30 = {log2(30):.6f}", "❌ CGB 空（P(8/8)=0，M34）",
    "DEAD", "容量有、可達無")

# ---------- X 系列：非 IDCM 理論 ----------
add("X1", "時鐘機制 clockwork（q^N 階梯）", "X",
    "✅（鏈結構同構）", "✅", "❌ 單一 q 不成立（見 q 表）",
    "DEAD", "q 跨代差 4.3×/2.2×；且幾何階梯已 13,592σ 排除")

add("X2", "分裂費米子 / 波函數重疊（split fermion、warped bulk mass）", "X",
    "✅（站位存在）", "✅", "❌ 需連續位置／bulk mass ⟹ 連續 dof（違零參數）",
    "DEAD", "連續輸入 = 自由參數；且站指派已 ill-posed")

add("X3", "Froggatt–Nielsen U(1)_FN", "X",
    "✅", "✅", "❌ 43 電荷 ⟹ dof = 42（違零參數）",
    "DEAD", "外部輸入量與類數同階")

add("X4", "模形式味模型（Γ_N modular flavour）", "X",
    "⚠ ℚ(ζ88) 存在但無 modulus τ", "✅（τ 可給任意比）", "❌ τ 係連續輸入 ⟹ dof≥1",
    "DEAD", "以 τ 換取擬合 = 自由參數；非零參數")

add("X5", "非阿貝爾任意子／拓撲序（融合通道 = 世代）", "X",
    f"❌ 融合多重度 ≤ max irrep dim = {max(irrep_dims)}", f"❌ < 3", "❌",
    "DEAD", "D88 全部 irrep 維度 ≤2（4×1 + 43×2）⟹ 冇 3 通道；與 D1 同源")

add("X6", "量子糾錯碼 / 全息碼（邏輯量子位標籤）", "X",
    "❌ 邏輯自由度 = irrep 多重度（同上）", "❌", "❌",
    "DEAD", "同上：群論封閉")

add("X7", "中微子無序假設（anarchy，隨機矩陣測度）", "X",
    "✅", "✅", "❌ 43 類為離散完備集，非隨機譜；且無 σ 級預言",
    "DEAD", "與 M14 分類結構不相容")

add("X8", "複合希格斯 partial compositing（味來自強動力學）", "X",
    "⚠ 需新 sector", "⚠", "❌ 新 sector = 新常數 ⟹ 違零參數",
    "DEAD", "引入新動力學部門 = 新增輸入")

add("X9", "Hosotani / 離散 Wilson line（orbifold 破缺）", "X",
    "⚠ 需 orbifold + 規範結構", f"⚠ 每固定點 1 bit ⟹ ≤2 bit < {NEED_BITS:.3f}", "❌ 只給相位",
    "DEAD", "與 N2 同容量上限；短 0.32 bit")

add("X10", "額外維度波函數重叠（ADD/RS 之 position-dependent Yukawa）", "X",
    "✅", "✅", "❌ 需連續 brane 位置 ⟹ dof",
    "DEAD", "同 X2")

# ---------- 時鐘 q 表（實算） ----------
m = {"u": 2.16, "d": 4.67, "s": 93.4, "c": 1270.0, "b": 4180.0, "t": 172690.0}
q_pairs = [("c", "u"), ("t", "c"), ("s", "d"), ("b", "s")]
q_table = []
for hi, lo in q_pairs:
    q = (m[hi] / m[lo]) ** 1.0  # 相鄰一代比值；clockwork 單步 q
    q_table.append({"pair": f"{hi}/{lo}", "ratio": round(q, 6), "q_if_single_step": round(q, 6)})
spread_up = (m["c"] / m["u"]) / (m["t"] / m["c"])
spread_down = (m["b"] / m["s"]) / (m["s"] / m["d"])
facts["clockwork_q_table"] = q_table
facts["clockwork_spread_up"] = round(spread_up, 4)
facts["clockwork_spread_down"] = round(spread_down, 4)

counts = {}
for r in rows:
    counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1

rep = {
    "gate": {"G1": "可作用", "G2": f"夠 bit ≥ log2(5)={NEED_BITS:.6f}", "G3": "可達（3σ）"},
    "group_facts": facts,
    "ledger": rows,
    "counts": counts,
    "verdict": (
        f"{len(rows)} 條新路徑／外部理論：DEAD {counts.get('DEAD',0)}、OPEN {counts.get('OPEN',0)}。"
        "外部理論全數在 G2 或 G3 或「連續輸入」上失敗；"
        "IDCM 內未用路徑僅 N4（MERA）未判，但其目標係 M₀ 標度而非味。"
        "★★ 兩條最似可行者（N2/X9 orbifold Wilson line）容量上限 2 bit < 2.321928 bit，結構性不足 0.32 bit。"
    ),
}

with open(os.path.join(OUT, "04_new_paths_sweep.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== M35 scripts/04 — 未用路徑（N）＋ 非 IDCM 理論（X）閘掃 ===")
print(f"need bits = log2(5) = {NEED_BITS:.6f}")
print(f"D88 irrep dims set = {facts['irrep_dims']}，最大融合通道 = {facts['max_fusion_channels']}")
print(f"orbifold 不動點 = {fixed_points}；Wilson 取值 {facts['orbifold_wilson_values']}；容量 = {2*wl_bits:.3f} bit (短 {NEED_BITS-2*wl_bits:.3f})")
print(f"clockwork q 表：{q_table}")
print(f"  上型跨代 q 比 = {spread_up:.2f}×；下型 = {spread_down:.2f}× ⟹ 單一 q 不成立")
print()
for r in rows:
    print(f"  {r['id']:3s} [{r['kind']}] {r['name'][:38]:38s} → {r['verdict']}")
print(f"\n總計 {len(rows)}：{counts}")
print(f"data -> {os.path.join(OUT,'04_new_paths_sweep.json')}")
