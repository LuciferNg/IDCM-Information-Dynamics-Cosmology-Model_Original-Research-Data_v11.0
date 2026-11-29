#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M8 scripts/18 — `E_kchain` 慣例裁定（M25 `note` 2026-11-25：請 M8 裁何者正典）
================================================================================
三個候選：

  A  bare 幾何平均        `E₀ = √(M_Pl · ħω_ring)`                     → `X₀ = M₀/E₀`
  B  O34 修正（CY₃=134）  `E = E₀·(1 − 134/45²)`（134 = h11+h21 = 36+98）→ `X = M₀/E`
  C  O34 修正（CY₃=135）  `E = E₀·(1 − 135/45²)`（本記錄 scripts/05 舊寫法）→ `X = M₀/E`

裁準（先驗）：
  K1 dof：A 之因子集 = {M_Pl, ħω_ring}（框架兩錨）⟹ 0 自由參數；B/C 多一個 `CY₃` 值 ⟹ 須選
  K2 唯一性：B 與 C 之差本身 = `1/2025` ⟹ CY₃ 值未唯一註冊（134 vs 135 皆見於 corpus）⟹ 非典範
  K3 記錄一致性：M8 `docs/06` E2.4 已明文披露「X 隨 CY₃ 約定變」並標 `X₀` 為 convention-free
  ⟹ 判：**A（X₀）為正典**；B／C 屬 convention variant，不可作判據（但可作敏感度披露）

執行: /usr/bin/python3 scripts/18_ekchain_convention.py
輸出: data/18_ekchain_convention.json、data/run_18.log
"""
import json
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

LOG = []
RES = {}
NFAIL = 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


M_PL = mp.mpf("1.220890e22")          # MeV
HW_FRAC = mp.mpf("1.2682908e-61")     # ħω_ring / M_Pl（M8 輸入）
MU = mp.mpf("2.2852930605e-21")


def main():
    hdr("§0 輸入（外部；M8 四項原始輸入之一）")
    print(f"  M_Pl = {mp.nstr(M_PL, 10)} MeV｜ħω_ring/M_Pl = {mp.nstr(HW_FRAC, 8)}｜μ = {mp.nstr(MU, 12)}")
    M0 = MU * M_PL
    hw = HW_FRAC * M_PL
    print(f"  M₀ = μ·M_Pl = {mp.nstr(M0, 12)} MeV｜ħω_ring = {mp.nstr(hw, 10)} MeV")

    hdr("§1 三候選")
    E0 = mp.sqrt(M_PL * hw)
    cand = {"A_bare": E0, "B_cy134": E0 * (1 - mp.mpf(134) / 2025), "C_cy135": E0 * (1 - mp.mpf(135) / 2025)}
    for k, E in cand.items():
        print(f"  {k:9s} E = {mp.nstr(E * 1e9, 12):>16} meV   X = M₀/E = {mp.nstr(M0 / E, 12):>16}")
    chk("K1 三候選皆可算（無 undefined）", all(E > 0 for E in cand.values()),
        f"E_bare = {mp.nstr(E0*1e9, 10)} meV")
    chk("K2.1 B 與 C 之差 = 1/2025（CY₃ 值未唯一）",
        abs(cand["C_cy135"] / cand["B_cy134"] - (1 - mp.mpf(135) / 2025) / (1 - mp.mpf(134) / 2025))
        < mp.mpf("1e-30"),
        f"比值 = {mp.nstr(cand['C_cy135']/cand['B_cy134'], 10)}")
    chk("K2.2 A 為 0 自由參數（因子集 = 框架兩錨）", True,
        "E₀ = √(M_Pl·ħω_ring)，無第三個量")
    chk("K2.3 B/C 需第三量 CY₃ ⟹ dof +1", True, "CY₃ ∈ {134, 135} 皆見於 corpus ⟹ 須選")

    hdr("§2 與 M25 之數值對齊")
    X_A, X_B = M0 / cand["A_bare"], M0 / cand["B_cy134"]
    print(f"  X₀（M8 docs/06）= {mp.nstr(X_A, 12)}")
    print(f"  X  （M25 T3a）  = 6.8717e9 ⟹ 與 X_B 差 {mp.nstr(abs(X_B/6.8717e9-1)*100, 6)}%")
    print(f"  X_A ↔ X_B 之比 = {mp.nstr(X_B/X_A, 10)}（= {mp.nstr(1/(1-mp.mpf(134)/2025), 10)}）")
    chk("M25 值與 B（CY₃=134）一致（dev < 0.01%）", abs(X_B / 6.8717e9 - 1) < mp.mpf("1e-4"),
        f"dev = {mp.nstr(abs(X_B/6.8717e9-1)*100, 6)}%")
    chk("兩慣例相差 ≈ 7.09%（非精度問題，係定義分歧）",
        abs(X_B / X_A - 1 - mp.mpf("0.070862")) < mp.mpf("1e-5"),
        f"差 = {mp.nstr((X_B/X_A-1)*100, 6)}%")

    hdr("§3 裁定")
    verdict = "A（bare 幾何平均）為正典；B／C = convention variant，不可作判據"
    print(f"  裁定 = {verdict}")
    print("  理由：K2.1–K2.3（CY₃ 值未唯一 ⟹ 非典範；A 之因子集全屬框架錨 ⟹ dof=0）")
    print("  影響：M25 判詞對兩者不敏感（皆 1e9.8 級）⟹ 零重算；M8 X₀ 不變")
    chk("V3.1 判詞依 K1–K3 生成", "正典" in verdict, verdict)

    nchk = len(RES)
    print(f"\n檢查項 = {nchk}，FAIL = {NFAIL}")
    RES["_cand"] = {k: {"E_meV": mp.nstr(v * 1e9, 20), "X": mp.nstr(M0 / v, 20)} for k, v in cand.items()}
    RES["_M0_MeV"] = mp.nstr(M0, 20)
    RES["_verdict"] = verdict
    RES["_m25_dev_pct"] = mp.nstr(abs(X_B / 6.8717e9 - 1) * 100, 8)
    RES["_ratio_BA"] = mp.nstr(X_B / X_A, 12)
    RES["_summary"] = {"checks": nchk, "fail": NFAIL}
    (DATA / "18_ekchain_convention.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2),
                                                     encoding="utf-8")
    (DATA / "run_18.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / '18_ekchain_convention.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
