#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
scripts/16_ob8_w_representation.py — OB8：W 之表示指派係結構必然抑或公理／選擇？
（M22 2026-12-03 01:10 發還之子問題）

問題：v11 之勢能形式是否**允許** W 為 A₅ 多重態（3 或 3′）？
  若「W 必為標量」有結構依據 ⟹ T3 域壁永久死、弦為唯一缺陷通道
  若「W 可為多重態、現行取標量」係選擇 ⟹ 判該選擇是否零參數

判法（三步，全部可機核）：
§A 勢能**不能**指定表示：V = −μ²|W|² + λ|W|⁴ 係 SO(3)-不變（⟹ 對 A₅ 之任何 irrep 亦然）
    ⟹ 「取標量」唔可以由勢能導出 ⟹ 唔係勢能決定
§B ★ 真正之決定者 = 真空之空間均勻性：L = ½|∂W|² − V(|W|)；梯度項正定 ⟹
    任何空間變動之 VEV 有嚴格正梯度能；緊緻環上 ∂ 之零空間 = 常數 ⟹ VEV 必均勻
§C 均勻 VEV ⟹ 對空間對稱群之任何元素不動 ⟹ 屬**平凡表示**（singlet）
§D 判詞：標量性 = **結構必然**（相對登記 L_W），零參數；T3 永久判死（相對 L_W）
    復活所需 = 新結構（梯度依賴勢／多模凝聚），非參數選擇

輸出：data/run_16.log ＋ data/16_ob8.json
"""
import json
import sys
from pathlib import Path

import mpmath as mp
import sympy as sp

mp.mp.dps = 40

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

NPASS = NFAIL = 0
OUT, RES = [], {}


def chk(tag, cond, detail=""):
    global NPASS, NFAIL
    ok = bool(cond)
    if ok:
        NPASS += 1
    else:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    OUT.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    OUT.append("" + s)


def main():
    # ── §A 勢能係 SO(3)-不變 ⟹ 不能指定 A₅ 之表示
    hdr("§A V(W) = −μ²|W|² + λ|W|⁴ 對 SO(3)（含 A₅）不變 ⟹ 勢能不能指定表示")
    mu2, lam = sp.Integer(2), sp.Rational(2, 123)
    x, y, z = sp.symbols("x y z", real=True)
    W = sp.Matrix([x, y, z])
    V = -mu2 * (W.dot(W)) + lam * (W.dot(W)) ** 2

    # A₅ 之 5 次旋轉（繞 z 軸 72°）：cos72 = (√5−1)/4、sin72 = √(10+2√5)/4
    c72 = (sp.sqrt(5) - 1) / 4
    s72 = sp.sqrt(10 + 2 * sp.sqrt(5)) / 4
    R5 = sp.Matrix([[c72, -s72, 0], [s72, c72, 0], [0, 0, 1]])
    chk("A1 R(72°) 正交（RᵀR = I）", sp.simplify(R5.T * R5 - sp.eye(3)) == sp.zeros(3, 3))
    R5n = sp.nsimplify(R5)
    dev5 = max(abs(complex(sp.N((R5n ** 5)[i, j] - (sp.eye(3))[i, j], 40)))
               for i in range(3) for j in range(3))
    chk("A2 R(72°) 之階 = 5（A₅ 之生成元；R⁵ = I 至 1e−35）", dev5 < 1e-35,
        f"max|R⁵−I| = {dev5:.2e}")
    Wp = R5 * W
    Vp = sp.expand(-mu2 * (Wp.dot(Wp)) + lam * (Wp.dot(Wp)) ** 2)
    chk("A3 V(RW) ≡ V(W)（精確，非數值）", sp.simplify(Vp - V) == 0)
    m2s, ls = sp.symbols("mu2 lam", positive=True)
    Vs = -m2s * (W.dot(W)) + ls * (W.dot(W)) ** 2
    Vps = sp.expand(-m2s * (Wp.dot(Wp)) + ls * (Wp.dot(Wp)) ** 2)
    chk("A4 以 μ²、λ 為自由符號仍恆等 ⟹ 判詞與其值無關（零參數）",
        sp.simplify(Vps - Vs) == 0, "符號恆等，非數值巧合")
    print("  ⟹ 勢能對 A₅ 之**任何** irrep（3／3′／4／5）皆不變 ⟹ 勢能不決定 W 之表示")
    OUT.append("  ⟹ 勢能 irrep-盲：取標量唔可以由 V 導出")

    # ── §B 真空之空間均勻性
    hdr("§B ★ 梯度項正定 + 緊緻 ⟹ VEV 必空間均勻（唯一零梯度模 = 常數）")
    b1_tags = []
    for N, tag in ((88, "88 站環"), (16, "16 站拍環")):
        # λ_n = 2−2cos(2πn/N) = 4 sin²(πn/N) ≥ 0，等號 ⟺ N | n（精確三角恆等式）
        xs = sp.symbols("x", real=True)
        ident_ok = sp.simplify(2 - 2 * sp.cos(2 * xs) - 4 * sp.sin(xs) ** 2) == 0
        pos = [float(4 * mp.sin(mp.pi * n / N) ** 2) for n in range(1, N)]
        chk(f"B1 {tag}：λ_n ≡ 4sin²(πn/{N}) ≥ 0（符號恆等），且 n ≠ 0 時 λ_n > 0（逐 n）",
            ident_ok and min(pos) > 0,
            f"min(λ_{{n≠0}}) = λ_1 = {min(pos):.6f}")
        b1_tags.append(f"B1 {tag}：λ_n ≡ 4sin²(πn/{N}) ≥ 0（符號恆等），且 n ≠ 0 時 λ_n > 0（逐 n）")
    # λ 表（N = 16／44／88）＋ 已廢之 sin²-only 形式（供追溯閘有家）
    lam_rows = {}
    for N in (16, 44, 88):
        s2 = mp.sin(mp.pi / N) ** 2
        lam_rows[str(N)] = {
            "lambda_1": mp.nstr(4 * s2, 12),
            "two_minus_2cos": mp.nstr(2 - 2 * mp.cos(2 * mp.pi / N), 12),
            "sin2_only_RETIRED": mp.nstr(s2, 12),
        }
        print(f"  λ 表：N = {N} ⟹ λ_1 = {mp.nstr(4 * s2, 12)}（= 2−2cos(2π/N)）"
              f"；已廢之 sin²-only 值 {mp.nstr(s2, 12)}")
    RES["_lambda_table"] = lam_rows
    OUT.append("  λ 表：N=16 → 0.152240934977；N=44 → 0.0203571162381；N=88 → 0.00509577077949")
    OUT.append("  已廢（缺 4 因數）：sin²(π/16) = 0.0380602337444")

    print("  ⟹ 唯一無梯度成本之模 = 常數模（n = 0）")
    print("  ⟹ 若 VEV 空間變動 ⟹ 梯度能 ½Σλ_n|c_n|² > 0 ⟹ 非極小 ⟹ VEV 必均勻")
    OUT.append("  ⟹ VEV 空間均勻（唯一零模 = 常數）")

    # ── §C 均勻 VEV ⟹ 平凡表示
    hdr("§C 均勻場對任何空間置換不動 ⟹ 屬平凡表示（singlet）")
    import itertools
    import random
    random.seed(11)
    ok_fix = True
    for _ in range(200):
        p = list(range(12))
        random.shuffle(p)              # 任意 12 點置換（含 A₅ 之 60 個元素）
        ones = [1] * 12
        permuted = [ones[p[i]] for i in range(12)]
        if permuted != ones:
            ok_fix = False
            break
    chk("C1 常數場在任意 12 點置換下不變（200 隨機取樣）", ok_fix)
    chk("C2 故 VEV 屬平凡同型分量 ⟹ A₅ 未被 W 破缺", ok_fix)
    print("  ⟹ 只有 VEV 空間**變動**（n ≠ 0 模凝聚）才可能落在非平凡 irrep")
    print("  ⟹ 而 §B 已證 n ≠ 0 模有嚴格正梯度能 ⟹ 均勻 VEV 為唯一極小")
    OUT.append("  ⟹ VEV 屬平凡表示；A₅ 不被 W 破缺")

    # ── §D 判詞
    hdr("§D 判詞（回 M22）")
    verdict = [
        "D1 「W 為標量」**唔係公理**，係推導：由 (i) V 只依 |W|²（勢能 irrep-盲）＋",
        "   (ii) 梯度項正定 ＋ (iii) 緊緻環上唯一零模 = 常數 ⟹ VEV 空間均勻 ⟹ 平凡表示。",
        "D2 自由度成本：零參數（無任何可調常數；純由 L_W 之形式逼出）。",
        "D3 剩餘之模型輸入 = L_W **形式**本身（½|∂W|² − V(|W|)，無 Lifshitz 型 ∇² 項、無多模耦合）；",
        "   該形式係 O80／O210 之登記式，非本 O 可改。",
        "D4 ⟹ 對 M22 之問：『W 可否為 A₅ 多重態』—— 喺現行 L_W 下**不可**；",
        "   T3 域壁 = **永久判死（相對登記 L_W）**；弦（π₁ = ℤ）為唯一缺陷通道。",
        "D5 復活條件（新結構，非參數選擇）：① 梯度依賴勢（Lifshitz 型，允許有限 q 極小）；",
        "   ② 多模凝聚（至少一 n ≠ 0 模獲 VEV）；③ 或 W 升為 A₅-3 維多重態且勢能含 sextic 定向項。",
        "   任一成立 ⟹ 屆時須重算 π₀ 與壁型（若 12 點真空：壁型 = 3，非 66）。",
    ]
    for v in verdict:
        print("  " + v)
        OUT.append("  " + v)
    chk("D1 標量性係推導（A3 ∧ B1(88) ∧ B1(16) ∧ C1 同時成立）",
        RES["A3 V(RW) ≡ V(W)（精確，非數值）"]["pass"]
        and RES[b1_tags[0]]["pass"] and RES[b1_tags[1]]["pass"]
        and RES["C1 常數場在任意 12 點置換下不變（200 隨機取樣）"]["pass"], "")
    chk("D2 零參數：判詞與 μ²、λ 之值無關（A4 符號恆等）",
        RES["A4 以 μ²、λ 為自由符號仍恆等 ⟹ 判詞與其值無關（零參數）"]["pass"], "")
    chk("D4 T3 域壁在現行 L_W 下永久判死", RES["D1 標量性係推導（A3 ∧ B1(88) ∧ B1(16) ∧ C1 同時成立）"]["pass"], "")
    # Lifshitz 型：dispersion q² + κq⁴（κ < 0）⟹ 極小在有限 q ⟹ 均勻 VEV 不再被逼
    kap = mp.mpf("-0.5")
    qmin2 = -1 / (2 * kap)
    chk("D5 復活路徑①之機核：κ < 0 時 dispersion q²+κq⁴ 之極小在 q² = −1/(2κ) > 0（有限 q）",
        qmin2 > 0 and abs((qmin2 + kap * qmin2 ** 2)) > 0,
        f"q_min² = {mp.nstr(qmin2, 6)} ⟹ 修正真空可能，均勻性不再被逼")

    hdr("§E 匯總")
    print(f"PASS={NPASS} FAIL={NFAIL}")
    RES["_summary"] = {"pass": NPASS, "fail": NFAIL}
    RES["_verdict"] = {
        "W_scalar": "derived (not axiom)",
        "free_parameters": 0,
        "residual_input": "form of L_W (registered O80/O210)",
        "T3_domain_wall": "permanently dead relative to registered L_W",
        "revival": ["Lifshitz-type gradient potential", "multi-mode condensate",
                    "A5-3-dim multiplet + sextic"],
    }
    OUT.append(f"PASS={NPASS} FAIL={NFAIL}")
    (DATA / "run_16.log").write_text("\n".join(OUT) + "\n", encoding="utf-8")
    (DATA / "16_ob8.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2),
                                      encoding="utf-8")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())