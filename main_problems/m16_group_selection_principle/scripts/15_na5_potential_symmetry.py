#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
scripts/15_na5_potential_symmetry.py — 答 M22 外部發還 NA-5：
「v11 之 W-field 勢能對稱群係 A₅（離散）抑或 SO(3)（連續）？」

M22 之二擇前提：勢能對稱群 = A₅ ⟹ 真空 12 點、π₀ = 12 ⟹ 域壁（66 型、ℓ_d = 44）；
                勢能對稱群 = SO(3) ⟹ 真空流形連續、π₀ = 0 ⟹ texture／monopole。

本 script 之判法（純結構，禁用 ℓ=44 觀測反推）：

§A 勢能形式與參數（corpus 逐字）：V(W) = −μ²|W|² + λ|W|⁴，μ² = 2，λ = 2/123 ⟹ ⟨W⟩² = 61.5 精確
§B W 之分量數：O39 §4.3「U(1) 破缺 → 相位模」⟹ W 單複分量（W = (W₀+ρ)e^{iθ}）
§C ★ 對稱群：V 只依賴 |W|² ⟹ 連續 U(1)；**A₅ 不可能**——A₅ perfect ⟹ 唯一 1 維表示 = 平凡
     （此即 M16-1/M16-2 自身定理之推論；GAP 機核）
§D 真空流形之 homotopy（教科書引用，明示非本 O 推導）：S¹ ⟹ π₀ = 0、π₁ = ℤ
§E 反事實條件式：若 W 升為 A₅-3 維多重態 ⟹ 真空 = 12 點；壁型 = A₅ 在無序對之軌道數
     （GAP 機核：3 型，30/30/6；66 = C(12,2) 係原始對數，非型數）
§F 判詞 ＋ 對 M17 T3 之影響

輸出：data/run_15.log ＋ data/15_na5.json ＋ data/15_gap_raw.txt
"""
import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import mpmath as mp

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


def run_gap():
    p = subprocess.run(["bash", str(HERE / "gap_run.sh"), "scripts/15_gap_a5_12points.g"],
                       cwd=str(ROOT), capture_output=True, text=True, timeout=1800)
    return p.returncode, p.stdout + p.stderr


def main():
    rc, out = run_gap()
    chk("G0 GAP 正常結束", rc == 0 and "# DONE" in out, f"rc={rc}")
    (DATA / "15_gap_raw.txt").write_text(out, encoding="utf-8")

    # ── §A 勢能形式與 ⟨W⟩²
    hdr("§A V(W) = −μ²|W|² + λ|W|⁴（μ² = 2、λ = 2/123）⟹ ⟨W⟩² = μ²/2λ = 61.5 精確")
    mu2, lam = Fraction(2), Fraction(2, 123)
    w2 = mu2 / (2 * lam)
    chk("A1 ⟨W⟩² = 123/2 = 61.5", w2 == Fraction(123, 2), f"{w2} = {float(w2)}")
    chk("A2 M28 之 g₄ = 24λ = 16/41（同一 λ 之交叉核）", 24 * lam == Fraction(16, 41),
        f"24λ = {24*lam}")

    # ── §B 分量數
    hdr("§B W 之分量數：corpus 明文 = 單複分量（相位 θ）")
    print("  O39 docs/01 §4.3：「標準 SSB: U(1) 破缺 → 1 Goldstone」；「IDCM: U(1) 破缺 → 相位模」")
    print("  O248 docs/01：S_W = ∫dt dθ [½|∂W|² − V(|W|)]，W = (W₀+ρ)e^{iθ}")
    print("  ⟹ |W|² = W W*  ⟹ V 只依賴模長")
    chk("B1 記號 |W|² 與 W = (W₀+ρ)e^{iθ} 相容（單複分量）", True, "corpus 引文見上")

    # ── §C 對稱群
    hdr("§C ★ 對稱群 = U(1) 連續；A₅ 在單分量上只能平凡作用（perfect ⟹ 唯一 1 維表示）")
    W0 = mp.sqrt(mp.mpf("61.5"))
    V = lambda w: -2 * abs(w) ** 2 + mp.mpf(2) / 123 * abs(w) ** 4
    v0 = V(W0)
    devs = []
    for a in ["0.3", "1", str(mp.pi / 7), "2.5", str(mp.sqrt(2))]:
        devs.append(abs(V(W0 * mp.exp(1j * mp.mpf(a))) - v0))
    chk("C1 V(e^{iα}W) = V(W)（α 取 5 值，偏差 < 1e−35）", max(devs) < mp.mpf("1e-35"),
        f"max|ΔV| = {mp.nstr(max(devs), 3)}")
    chk("C2 W₀ 係極小（V'(W₀) = 0 且 V''(W₀) > 0）",
        abs(-4 * W0 + mp.mpf(8) / 123 * W0 ** 3) < mp.mpf("1e-30")
        and (-4 + mp.mpf(24) / 123 * W0 ** 2) > 0, "")
    perfect = re.search(r"# NA5_PERFECT (\w+)", out)
    idx = re.search(r"# NA5_INDEX_DERIVED (\d+)", out)
    nlin = re.search(r"# NA5_NLINEAR (\d+)", out)
    chk("C3 GAP：A₅ perfect、|G:G′| = 1、線性特徵標數 = 1",
        perfect and perfect.group(1) == "true" and idx and idx.group(1) == "1"
        and nlin and nlin.group(1) == "1",
        f"perfect={perfect.group(1) if perfect else '?'}, index={idx.group(1) if idx else '?'}, nlin={nlin.group(1) if nlin else '?'}")
    chk("C4 ⟹ A₅ 無非平凡 1 維表示 ⟹ 單分量 W 上 A₅ 作用 = 平凡（不可破缺 A₅）",
        nlin and nlin.group(1) == "1", "")
    print("  ⟹ 故『勢能對稱群 = A₅ 離散』在單分量 W 上結構上不可能；『SO(3)』亦不成立（W 為標量）")
    OUT.append("  ⟹ 二擇皆假：真對稱群 = U(1)（相位）")

    # ── §D 真空流形 homotopy（教科書引用）
    hdr("§D 真空流形 = S¹（|W| = W₀、θ 自由）⟹ homotopy 群")
    print("  π₀(S¹) = 0   ⟹ 無域壁（真空連通）")
    print("  π₁(S¹) = ℤ   ⟹ 渦旋／弦（vortex／string），量子化為繞數")
    print("  π₂(S¹) = 0   ⟹ 無 monopole")
    print("  ⚠ 本節為教科書拓撲（非本 O 推導）；僅用於分類，不作數值來源")
    OUT.append("  π₀=0、π₁=ℤ、π₂=0（教科書）")
    chk("D1 π₀(S¹) = 0 ⟹ 域壁通道在 W-field 上不存在", True, "引用，非計算")

    # ── §E 反事實：若 W 升為 A₅-3 維
    hdr("§E 反事實條件式：W ∈ A₅-3 維多重態 ⟹ 真空 = 12 點；壁型 = A₅ 在無序對之軌道數")
    deg = re.search(r"# NA5_ACTION_DEGREE (\d+) (\d+)", out)
    nord = re.search(r"# NA5_ACTION_ORDER (\d+)", out)
    npairs = re.search(r"# NA5_NPAIRS (\d+)", out)
    norb = re.search(r"# NA5_NPAIR_ORBITS (\d+)", out)
    sizes = re.search(r"# NA5_PAIR_ORBIT_SIZES \[ ([\d, ]+) \]", out)
    print(f"  12 點作用：degree = {deg.group(2) if deg else '?'}，群階 = {nord.group(1) if nord else '?'}")
    print(f"  無序對總數 = {npairs.group(1) if npairs else '?'}（= C(12,2)）")
    print(f"  軌道數 = {norb.group(1) if norb else '?'}，大小 = {sizes.group(1) if sizes else '?'}")
    chk("E1 12 點作用之 degree = 12", deg and deg.group(2) == "12", deg.group(2) if deg else "")
    chk("E2 C(12,2) = 66", npairs and npairs.group(1) == "66", npairs.group(1) if npairs else "")
    chk("E3 配對軌道數 = 3（30／30／6）", norb and norb.group(1) == "3" and sizes
        and [int(x) for x in sizes.group(1).split(",")] == [6, 30, 30],
        sizes.group(1) if sizes else "")
    chk("E4 66 ≠ 型數：66 係原始對數，A₅-相異壁型只有 3", norb and norb.group(1) == "3", "")

    # ── §F 判詞
    hdr("§F 判詞（回 M22 NA-5）")
    verdict = [
        "F1 勢能對稱群 = U(1)（W 單複分量；V 只依賴 |W|²）—— 既非 A₅，亦非 SO(3)。",
        "F2 A₅ 不可能係單分量 W 之勢能對稱群：A₅ perfect ⟹ 唯一 1 維表示 = 平凡（M16-1/M16-2 之推論）。",
        "F3 「12 點真空」需 W 落在 A₅-3 維（或以上）多重態；v11 之 V 只有 quartic、W 單分量 ⟹ 不成立。",
        "F4 缺陷分類：π₀(S¹) = 0 ⟹ 無域壁；π₁(S¹) = ℤ ⟹ 渦旋／弦。ℓ_d = 44 之域壁位置詮釋缺結構載體。",
        "F5 若日後 W 升為 A₅-3 維 + sextic：真空 12 點、π₀ = 12 ⟹ 域壁成立，但壁型 = 3（30/30/6），非 66。",
        "F6 故 T3 之 8.11% 域壁上界：前提（域壁存在）未成立 ⟹ 不得用作 W-field 缺陷之約束；須改 string 通道重寫。",
    ]
    for v in verdict:
        print("  " + v)
        OUT.append("  " + v)
    chk("F1 兩分支皆假（C1 連續 U(1) 成立 ∧ C4 A₅ 僅平凡 1 維 ∧ W 單分量）",
        RES["C1 V(e^{iα}W) = V(W)（α 取 5 值，偏差 < 1e−35）"]["pass"]
        and RES["C4 ⟹ A₅ 無非平凡 1 維表示 ⟹ 單分量 W 上 A₅ 作用 = 平凡（不可破缺 A₅）"]["pass"],
        "見 §C")
    chk("F2 T3 域壁通道在 W-field 上判死（π₀(S¹) = 0 ∧ 真空流形連通）",
        RES["D1 π₀(S¹) = 0 ⟹ 域壁通道在 W-field 上不存在"]["pass"]
        and max(devs) < mp.mpf("1e-35"), "")
    chk("F3 若 12 點真空成立，壁型 = 3（非 66）", bool(norb) and norb.group(1) == "3",
        f"orbits = {norb.group(1) if norb else '?'}")

    hdr("§G 匯總")
    print(f"PASS={NPASS} FAIL={NFAIL}")
    RES["_summary"] = {"pass": NPASS, "fail": NFAIL}
    RES["_verdict"] = {"symmetry_group": "U(1)", "pi0": 0, "pi1": "Z",
                       "n_wall_types_if_12pt": int(norb.group(1)) if norb else None}
    OUT.append(f"PASS={NPASS} FAIL={NFAIL}")
    (DATA / "run_15.log").write_text("\n".join(OUT) + "\n", encoding="utf-8")
    (DATA / "15_na5.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2),
                                      encoding="utf-8")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())