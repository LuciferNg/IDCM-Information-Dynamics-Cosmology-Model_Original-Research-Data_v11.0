#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/11 — M₀ 之定性：缺陷錨（defect anchor），非公理

調律者 2026-11-28 裁示：
  ✗ 反對把 M₀ 標籤成「公理」（會把缺陷升格為前提 ⟹ 替零參數宣稱漂白）
  ✓ 只同意「退變成【理論缺陷性妥協錨點】」

本檔只落三件：
  (1') 定性四層表（事實／地位／宣稱／制度）
  (2') 標籤規格（dimensionful 預言 −1 defect anchor；附可升級性）
  (3 ) 禁區清單（A/D/C/ZK1 ＋ 乘子／幂律族）
並以機器核支撐「缺陷內容」之最锋利表述：M₀ 係由質量數據校準（M25），非獨立量測。
"""
import json, os, sys
import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
V11 = os.path.abspath(os.path.join(ROOT, "..", ".."))
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


def txt(p):
    return open(p, encoding="utf-8").read()


m25 = txt(os.path.join(V11, "main_problems/m25_m0_hadamard_zero_reconstruction/final_result.md"))
m6led = txt(os.path.join(V11, "main_problems/m6_scale_dof_theorem/docs/05_p_dof_ledger.md"))
d6 = json.load(open(os.path.join(DATA, "06_verdict.json")))
d10 = json.load(open(os.path.join(DATA, "10_cross_record_absorption.json")))

# ── 1'. 缺陷內容之機器核（校準，非量測）────────────────────────
chk("11.1 M25 載 M₀ = Σ_n m_n/90 = m_22/2（質量數據校準）",
    ("Σ_n m_n / 90" in m25) and ("m_22/2" in m25), "")
chk("11.2 M6 docs/05 總帳載 scale 軸 free（M₀/M_Pl = 4.3758064e20）",
    ("4.3758064e20" in m6led) and ("**free**" in m6led), "")
chk("11.3 事實層不變：dof(scale) = 1（計數，非地位）",
    d6["dof_dimensionful"] == 2, f"sector-local 1+1；跨扇區 1 缺陷")

# 缺陷之最鋒利表述（可審）
defect_statement = ("M₀ 只能由質量數據校準（M₀ = Σm_n/90 = m_22/2），不能由結構生成 ⟹ "
                    "質量譜在【絕對值】上係循環：用質量定 M₀，再用 M₀ 出質量。")
print("  缺陷表述：", defect_statement)

# ── 定性四層 ───────────────────────────────────────────────────
layers = [
    {"layer": "事實層", "content": "scale 軸自由；dof = 1（M6 docs/05）", "status": "不變（計數）"},
    {"layer": "地位層", "content": "該自由軸 = 理論缺陷（未閉合）；【非公理】", "status": "調律者裁示 2026-11-28"},
    {"layer": "宣稱層", "content": "dimensionful 預言扣 1 defect anchor；禁稱零參數；無量綱側維持 0-anchor",
     "status": "收緊"},
    {"layer": "制度層", "content": "缺陷保持 open（永不 close-as-axiom）｜已死路線 no-reattack｜重開只走指定閘",
     "status": "防重攻"},
]

# ── 2'. 標籤規格 ＋ M30 內 dimensionful 清單 ────────────────────
label_spec = {
    "dimensionful": "−1 defect anchor（M₀ 校準）｜若 M₀ 由結構生成則升為 0-anchor",
    "dimensionless": "0-anchor（不涉 M₀）",
    "ban": "禁寫『零參數』於任何含 M₀ 之量",
}
m30_dimensionful = [
    {"item": "N_O38 = M₀/(ħω_ring) = 1.8018823340071709e40", "label": "−1 defect anchor",
     "note": "無量綱但含 M₀ 校準 ⟹ 屬條件式；升格需 M₀ 閉合"},
    {"item": "M_Pl/M₀ = 4.37580677268e20", "label": "−1 defect anchor",
     "note": "同上；本身已係缺口定義"},
    {"item": "ρ_Λ^{1/4} = 2.246 meV", "label": "0-anchor",
     "note": "由 M_Pl 錨 + V_Λ 結構 ⟹ 不涉 M₀（C 路 sector 盲之另一面）"},
    {"item": "τ = 13.4701 Gyr / T_ring = 84.6349 Gyr", "label": "0-anchor",
     "note": "由 ω_ring 錨；對 M₀ 盲（D 路已證）"},
]
print("  標籤規格：", label_spec["dimensionful"])
for r in m30_dimensionful:
    print(f"    {r['label']:>16}  {r['item'][:52]}")

# ── 3. 禁區清單 ────────────────────────────────────────────────
forbid = [
    {"id": "A", "route": "N_O38 鏈譜算子身份", "basis": "種類耗盡 K1–K6；0/788；最近梯級 7.26%"},
    {"id": "D", "route": "時間錨作第二標度", "basis": "時間扇區 ∝1/ω_ring ⟹ 對 M₀ 盲（∂≡0）"},
    {"id": "C", "route": "真空能指數接駁 M₀", "basis": "Λ_eff 生成元 {M_Pl,V_Λ}；接駁需可調係數"},
    {"id": "ZK1", "route": "MERA／K_tree 細化遞歸", "basis": "R ≡ B − γ₁(176) ⟹ 自相似；整數深度全偏 ≥30%"},
    {"id": "FAM1", "route": "結構整數乘子補中（×44/88/90/176/421）", "basis": "0/870；最近 21.19%"},
    {"id": "FAM2", "route": "單底冪律／有理指數族", "basis": "§6.3 陷阱區（≥0.23%）⟹ 零信息量"},
    {"id": "FAM3", "route": "缺陷／阻挫類數版本（N = b^k）", "basis": "最小 |Δk| = 0.0586 vs 容差 6.7e−6（8,700×）"},
]
chk("11.4 禁區清單 7 條，每條附結構依據", len(forbid) == 7 and all(r["basis"] for r in forbid), "")
chk("11.5 四主路判死字串與 data/06、data/10 一致",
    d6["verdict"] == "falsified" and d10["verdict_rows"][0]["after"].startswith("🔴"), "")

# ── 4. 重開閘（只兩條；不變）───────────────────────────────────
reopen = [
    {"gate": "新算子種類", "criterion": "非測度（O210）／非標籤（M34 ≥2.32 bit）／非分類（|Δk|）／由結構強迫／dof=0 或明記 dof=1"},
    {"gate": "精度", "criterion": "N_O38 或 μ 精度 ≤1e−7，且落於某 K 族梯級 ±tol"},
]
chk("11.6 重開閘只兩條（防『開放問題』無限復活）", len(reopen) == 2, "")

out = {
    "status": "defect-anchor",
    "not_axiom": True,
    "defect_statement": defect_statement,
    "layers": layers,
    "label_spec": label_spec,
    "m30_dimensionful": m30_dimensionful,
    "forbid": forbid,
    "reopen": reopen,
    "policy": {"no_reattack": True, "stays_open": True, "never_close_as_axiom": True,
               "corpus_wide_scope": "他記錄引用時自行申報 −1 defect anchor；本記錄不改他人檔"},
    "pass": len(P), "fail": len(F), "failed": F,
}
json.dump(out, open(os.path.join(DATA, "11_defect_anchor.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/11 定性落檔：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
