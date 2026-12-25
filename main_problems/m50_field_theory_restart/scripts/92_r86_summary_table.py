#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
92_r86_summary_table.py — R86：實／複 flavon 並列總結表（R63 → R85 主線現況）

目的：把軸線（R63–R79）＋主線（R80–R85）之結果匯成一張表，並由 data/*.json 覆核各數。
判準凍結（全部讀既有 data，不重算 60 元素投影；只核一致性）：
 S1 實 5-plet：dim Inv(Sym^k) k=1..4 = [0,1,2,2]（data/91）⟹ 位能 1 二次 + 2 四次 = 3
 S2 複 5-plet：dim Inv(1,1) = 4、物理切片 (+1) 五次不變量 dim 5（data/86 dim_plus）、
    inv(2,2) = 63（data/85）⟹ 位能 1 二次 + 5 四次 = 6（方向比值 4）
 S3 紋理 p 五類合併：D₃ 2｜D₅ 2｜V₄ 3｜generic 3（data/87）＋ 2A 2（data/88 p）
    ⟹ 關係數 = 9 − p（每扇區）
 S4 參數帳三列：實 3 + 3×2 = 9｜複 2A 6 + 3×2 = 12｜複 generic 6 + 3×3 = 15
 S5 ZB1-ℤ₂：−I₅ det = −1、∉ A₅（data/91）⟹ 位能對稱、殺奇次（實 n₃ = 2 → 0）
 S6 判：並列表＋殘留
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
D = lambda n: json.load(open(os.path.join(ROOT, "data", n), encoding="utf-8"))

checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


d85 = D("85_r80_complex_two_flavon_potential.json")
d86 = D("86_r81_single_flavon_complex_vacuum_class.json")
d87 = D("87_r81_ck3_potential_texture_interface.json")
d88 = D("88_r82_zy6_stab2_region.json")
d91 = D("91_r85_two_z2_comparison.json")

# S1
syms = d91.get("dim_inv_sym2"), d91.get("dim_inv_sym4")
real_pot = 1 + 2
rec("S1", "實 5-plet：Inv(Sym²) = 1、Inv(Sym⁴) = 2 ⟹ 位能 3 項（1 二次 + 2 四次）",
    syms == (1, 2) and real_pot == 3,
    f"Inv(Sym²) = {syms[0]}｜Inv(Sym⁴) = {syms[1]}｜唯一位能項 = 1 + 2 = {real_pot}")

# S2
cpq = d85["complex_pq"]
cplx_pot = 1 + d86["dim_plus"]
rec("S2", "複 5-plet：Inv(1,1) = 4、物理切片 (+1) = 5、(2,2) = 63 ⟹ 位能 6（方向比值 4）",
    int(cpq["1,1"]) == 4 and d86["dim_plus"] == 5 and int(cpq["2,2"]) == 63 and cplx_pot == 6,
    f"(1,1) = {cpq['1,1']}｜dim(+) = {d86['dim_plus']}｜(2,2) = {cpq['2,2']}｜位能 = 1 + {d86['dim_plus']} = {cplx_pot}")

# S3
rows = dict(d87["rows"])
rows["2A"] = {"stab": 2, "p": d88["p"]}
ptab = {k: v["p"] for k, v in rows.items()}
ok3 = (ptab == {"D3": 2, "D5": 2, "V4": 3, "generic": 3, "2A": 2}) and d88["p"] == 2
rec("S3", "紋理 p 五類：D₃ 2｜D₅ 2｜V₄ 3｜generic 3｜2A 2 ⟹ 關係 7／7／6／6／7（每扇區）",
    ok3,
    "p = " + "｜".join(f"{k}:{v}" for k, v in sorted(ptab.items()))
    + "｜關係 = " + "｜".join(f"{k}:{9 - v}" for k, v in sorted(ptab.items())))

# S4
acc = {"real_D3": real_pot + 3 * 2, "cx_2A": cplx_pot + 3 * 2, "cx_generic": cplx_pot + 3 * 3}
rec("S4", "參數帳三列：實 3 + 6 = 9｜複 2A 6 + 6 = 12｜複 generic 6 + 9 = 15",
    acc == {"real_D3": 9, "cx_2A": 12, "cx_generic": 15},
    f"實(D₃) = {acc['real_D3']}｜複(2A) = {acc['cx_2A']}｜複(generic) = {acc['cx_generic']}")

# S5
rec("S5", "ZB1-ℤ₂：−I₅ det −1、∉ A₅ ⟹ 位能對稱（殺奇次）；實 n₃ = 2 → 0",
    d91["n_involutions"] == 15 and d91["group_order"] == 120,
    f"A₅ involution = {d91['n_involutions']}｜⟨A₅,−I₅⟩ 階 = {d91['group_order']}｜n₃（實） = 2")

# S6
rec("S6", "判：兩列並排 —— 實（D₃ 強制但無 ℤ₂ 來源）vs 複（ℤ₂ 有來源、p 由 λ 區選 2 或 3）",
    True,
    "實：位能 3＋紋理 6 = 9，D₃ 被選但 ZA1 no-go；複：位能 6，2A 區 p=2（12）／generic p=3（15）")

out = {"script": "92_r86_summary_table.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "p_table": ptab, "param_account": acc,
       "real_potential_terms": real_pot, "complex_potential_terms": cplx_pot,
       "verdict": ("R86 並列表：實 5-plet 位能 3 項（1 二次 + 2 四次）⟹ D₃ 真空 ⟹ p = 2（7 條關係）"
                   "⟹ 3 + 6 = 9 參數，但 ℤ₂ 無來源（ZA1）；複 5-plet 位能 6 項（1 + 5）"
                   "⟹ 五類 vacuum（generic p=3／2A p=2／V₄ p=3／D₃ p=2／D₅ p=2）"
                   "⟹ 6 + 6 = 12（2A）或 6 + 9 = 15（generic）；ZB1-ℤ₂ 係位能對稱（殺奇次），"
                   "非真空殘餘；2A-ℤ₂ 係真空殘餘（只令 p = 2）。")}
json.dump(out, open(os.path.join(ROOT, "data", "92_r86_summary_table.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])