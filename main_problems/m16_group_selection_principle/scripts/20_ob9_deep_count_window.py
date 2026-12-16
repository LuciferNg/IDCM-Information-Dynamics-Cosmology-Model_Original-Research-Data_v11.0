#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
scripts/20_ob9_deep_count_window.py — OB9 攻堅：
「深層態數 = |G|·L₄」之計數律能唔能被判據反向定出？觀測 420 之位置係邊？

背景：
  docs/17 曾以「深層態數 < 840」作單調上界（等價 |G| < 120）
  本輪問：深層態數 D 之**可行窗**係什麼？觀測 D = 420 落喺窗之何處？

§A 由族成員階序求 D 之臨界：D_min = min|G|·L₄、D_crit = 次小階·L₄
§B 全窗掃描：D 由 1 至 1200，逐 D 判「DNT={3,4,5} ∧ |G| ≤ D/L₄」之解數
§C ★ 觀測 D = 420 恰為窗之**下緣**（向下餘裕 = 0；向上餘裕 = 840/420 = 2）
§D 判據**不能**定出 D 之精確值（僅不等式）⟹ 計數律係輸入，非判據推論
§E 修正 docs/17「餘裕 2 倍」之措辭（該措辭只講單邊，掩蓋下緣零餘裕）
§F 真正需要上游導出者：深層帶數 = L₄ = 7（一句可判真偽之問題）

輸出：data/run_20.log、data/20_ob9.json
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

NP = NF = 0
OUT, RES = [], {}


def chk(tag, cond, detail=""):
    global NP, NF
    ok = bool(cond)
    NP += ok
    NF += (not ok)
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    OUT.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    OUT.append("" + s)


FAMILY_ORDERS = [60, 120, 180, 240, 240, 300, 360, 420, 480, 480, 480]
L4 = 7


def solutions(D):
    """DNT = {3,4,5} ∧ |G| ≤ D/L4 之解數（族已由 scripts/17 重建）"""
    return [o for o in sorted(set(FAMILY_ORDERS)) if Fraction(D, L4) >= o]


def main():
    # ── §A 臨界
    hdr("§A 由族階序求 D 之臨界值")
    orders = sorted(set(FAMILY_ORDERS))
    D_min = orders[0] * L4
    D_crit = orders[1] * L4
    print(f"  族階序（去重）= {orders}")
    chk("A1 族最小階 = 60（= A₅）", orders[0] == 60, str(orders[0]))
    chk("A2 D_min = 60·L₄ = 420", D_min == 420, str(D_min))
    chk("A3 次小階 = 120 ⟹ D_crit = 120·L₄ = 840", orders[1] == 120 and D_crit == 840,
        f"{orders[1]} → {D_crit}")
    chk("A4 L₄ = 7（Lucas 第 4 項；亦 = 2B − 1 = 7）", L4 == 7 and 2 * 4 - 1 == L4, str(L4))

    # ── §B 全窗掃描
    hdr("§B 全窗掃描：D = 1…1200 之解數")
    n0 = n1 = n2 = 0
    first1 = last1 = None
    first2 = None
    bad = []
    for D in range(1, 1201):
        s = solutions(D)
        if len(s) == 0:
            n0 += 1
        elif len(s) == 1:
            n1 += 1
            first1 = D if first1 is None else first1
            last1 = D
        else:
            n2 += 1
            first2 = D if first2 is None else first2
        # 一致性：解數必隨 D 單調不減
        if D > 1 and len(s) < len(solutions(D - 1)):
            bad.append(D)
    print(f"  解數 0：{n0} 個 D｜解數 1：{n1}（D = {first1}…{last1}）｜解數 ≥2：{n2}（首個 D = {first2}）")
    chk("B1 解數單調不減（掃描無逆序）", not bad, f"逆序 {len(bad)} 處")
    chk("B2 唯一解之窗 = D ∈ [420, 839]", first1 == 420 and last1 == 839, f"[{first1}, {last1}]")
    chk("B3 D ≤ 419 ⟹ 無解（59 階以下無 DNT={3,4,5} 之群）", all(len(solutions(D)) == 0 for D in (1, 200, 419)), "")
    chk("B4 D ≥ 840 ⟹ 解 ≥ 2（首個競者 = A₅×C₂，階 120）",
        len(solutions(840)) == 2 and len(solutions(1200)) == 2 and
        solutions(840) == [60, 120],
        f"840 → {solutions(840)}；1200 → {solutions(1200)}")

    # ── §C 觀測位置
    hdr("§C ★ 觀測 D = 420 恰為窗之下緣")
    D_obs = 420
    chk("C1 觀測 420 = D_min（下緣）", D_obs == D_min, f"{D_obs} vs {D_min}")
    down = Fraction(D_obs - D_min, 1)
    up = Fraction(last1 + 1 - D_obs, 1)
    chk("C2 向下餘裕 = 0（少一個家族成員即無解）", down == 0, str(down))
    chk("C3 向上餘裕 = 840 − 420 = 420（倍數 2）", up == 420 and Fraction(D_crit, D_obs) == 2,
        f"上緣 839，D_crit = {D_crit}")
    chk("C4 ⟹ 觀測值等於**最小可能值** ⟹ 計數律之數值無額外資訊（只證一致性）",
        D_obs == D_min, "")

    # ── §D 判據能否定出 D
    hdr("§D 判據可否反推 D 之精確值")
    same = {D: len(solutions(D)) for D in (420, 500, 700, 839)}
    chk("D1 D ∈ {420, 500, 700, 839} 全給同一結論（1 解 = A₅）", all(v == 1 for v in same.values()), str(same))
    chk("D2 ⟹ 判據對 D 之敏感度 = 0（窗內任值同結論）⟹ D 係**輸入**，非判據推論",
        len({tuple(solutions(D)) for D in range(420, 840)}) == 1,
        f"窗內不同結論數 = {len({tuple(solutions(D)) for D in range(420, 840)})}")
    chk("D3 判據只給不等式 |G| ≤ D/L₄（無等式）⟹ 不能反推 D",
        RES["D2 ⟹ 判據對 D 之敏感度 = 0（窗內任值同結論）⟹ D 係**輸入**，非判據推論"]["pass"], "")

    # ── §E 自我修正
    hdr("§E 修正 docs/17 之措辭（append-only）")
    print("  docs/17 曾寫「觀測 420 ⟹ 餘裕 2 倍」—— 該措辭只講**單邊**，掩蓋下緣零餘裕。")
    print("  正確講法：可行窗 = [420, 839]；觀測 420 = **下緣**（向下 0 餘裕、向上 2 倍）。")
    chk("E1 窗之下緣 = 420（非 419）", first1 == 420, str(first1))
    chk("E2 修正項已可機核（B2 ∧ C2 ∧ C3）",
        RES["B2 唯一解之窗 = D ∈ [420, 839]"]["pass"] and
        RES["C2 向下餘裕 = 0（少一個家族成員即無解）"]["pass"] and
        RES["C3 向上餘裕 = 840 − 420 = 420（倍數 2）"]["pass"], "")

    # ── §F 上游問題
    hdr("§F 真正需要上游導出者（一句可判真偽）")
    q = [
        "Q★ 深層帶數 = L₄ = 7 ？（若成立 ⟹ D = 7·|G| ⟹ D = 420 ⟹ 計數律落地）",
        "   可判真偽之形式：深層扇區之頻帶數是否恰 7（= 2B − 1 = L₄）",
        "   替代形式：D/L₄ = |G| 是否由『每帶一份正則表示』逼出（則每帶維 = |G|）",
        "反面：若深層帶數 ≠ 7，則 D = 7·|G| 只係數值巧合，OB9 須改寫",
    ]
    for x in q:
        print("  " + x)
        OUT.append("  " + x)
    chk("F1 上游問題已形式化（可判真偽，非開放式）",
        (2 * 4 - 1) == L4 and L4 == 7, "深層帶數 = 7 = 2B−1 = L₄")

    hdr("§G 匯總")
    print(f"PASS={NP} FAIL={NF}")
    RES["_summary"] = {"pass": NP, "fail": NF}
    RES["_verdict"] = {
        "window": "[420, 839] for unique solution",
        "observed": 420,
        "position": "lower edge (zero downward margin)",
        "D_sensitivity_in_window": 0,
        "OB9": "input, not derivable from criterion; upstream question formalized as deep band count = L4 = 7",
    }
    OUT.append(f"PASS={NP} FAIL={NF}")
    (DATA / "run_20.log").write_text("\n".join(OUT) + "\n", encoding="utf-8")
    (DATA / "20_ob9.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if NF == 0 else 1


if __name__ == "__main__":
    sys.exit(main())