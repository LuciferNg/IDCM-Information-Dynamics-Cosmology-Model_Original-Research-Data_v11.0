#!/usr/bin/python3
"""30 — 迹律適用域（誠實負結果）：輕八重態 vs 粲／底扇區

問題：迹律 `Δ/Δ_Ξ = 3/16` 若只在輕八重態成立，屬**扇區特定**；若粲／底扇區之
      同構對（u↔d 交換）亦成立，則屬**代無關**之普適律。本支用 PDG 2024 直判，不作外推。

對應規則（凍結，跑前寫死）：
  輕：Δ_Ξ = m(Ξ⁻: dss) − m(Ξ⁰: uss)     ← u↔d 交換對，`Δ_N = m(n: udd) − m(p: uud)`
  粲：Δ_Ξc = m(Ξc⁰: csu) − m(Ξc⁺: csd)  ← 同構（s 位換 c，u↔d 交換）
  底：Δ_Ξb = m(Ξb⁰) − m(Ξb⁻)            ← 同構（s→b）
判：`r_sector = Δ_N_abs / |Δ_sector|`（用絕對值，符號另記）；與 `3/16` 比。

★ 本支之目的係**界定適用域**，非尋找新命中；若兩扇區失敗，只記錄邊界，不修律。
"""
import json
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40
ROOT = Path(__file__).resolve().parent.parent
PDG = (ROOT.parent / "m12_cy3_flavour_operator/data/pdg2024/mass_width_2024.txt").resolve()
OUT = ROOT / "data/run_30_sector_applicability.json"
LAW = mp.mpf(3) / 16


def row(pid):
    for line in PDG.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("*") or len(line) < 70:
            continue
        cols = [line[0:8], line[8:16], line[16:24], line[24:32]]
        if any(c.strip() == pid for c in cols) and line[33:51].strip():
            return line
    return None


def mv(pid):
    r = row(pid)
    if r is None:
        return None, None
    return mp.mpf(r[33:51].strip()) * 1000, mp.mpf(r[51:60].strip()) * 1000


def main():
    mn, sn = mv("2112")
    mpv, sp = mv("2212")
    dN, s_dN = mn - mpv, mp.sqrt(sn ** 2 + sp ** 2)
    rows = []

    def add(sector, pid_a, pid_b, label):
        ma, sa = mv(pid_a)
        mb, sb = mv(pid_b)
        if ma is None or mb is None:
            rows.append({"sector": sector, "pair": label, "status": "缺 PDG 行"})
            print(f"  {sector:6s} {label:22s} 缺 PDG 行")
            return
        d = ma - mb
        sd = mp.sqrt(sa ** 2 + sb ** 2)
        r = dN / abs(d)
        sr = r * mp.sqrt((s_dN / dN) ** 2 + (sd / abs(d)) ** 2)
        z = (r - LAW) / sr
        ok = abs(z) <= 1
        rows.append({"sector": sector, "pair": label, "delta_MeV": mp.nstr(d, 10),
                     "sigma": mp.nstr(sd, 6), "ratio": mp.nstr(r, 10),
                     "sigma_ratio": mp.nstr(sr, 8), "z_vs_3_16": mp.nstr(z, 6),
                     "in_window": ok})
        print(f"  {sector:6s} {label:22s} Δ = {mp.nstr(d,9):>11s} ± {mp.nstr(sd,4):>8s} MeV"
              f"  r = {mp.nstr(r,8):>10s}  z = {mp.nstr(z,6):>9s}  {'✓' if ok else '✗'}")

    print(f"Δ_N = {mp.nstr(dN,10)} ± {mp.nstr(s_dN,4)} MeV；律 = 3/16 = {mp.nstr(LAW,6)}")
    add("輕", "3312", "3322", "Ξ⁻(dss) − Ξ⁰(uss)")
    # pid 更正（2026-11-30）：Ξc⁰ = 4132、Ξc⁺ = 4232；Ξb⁰ = 5232、Ξb⁻ = 5132
    # （初版誤用 4322＝Ξc(2578) 之激發態 ⟹ 得 110.49 MeV 之假 Δ，已廢）
    add("粲", "4132", "4232", "Ξc⁰(4132) − Ξc⁺(4232)")
    add("底", "5232", "5132", "Ξb⁰(5232) − Ξb⁻(5132)")
    # 對照：同扇區但錯配對（應失敗，作為方法自檢）
    add("輕(對照)", "3112", "3222", "Σ⁻ − Σ⁺")
    add("粲(對照)", "4112", "4212", "Σc⁰ − Σc⁺")

    hits = [r for r in rows if r.get("in_window")]
    print(f"\n落窗扇區：{[r['sector'] for r in hits]}")
    print("判：輕扇區落窗 ⇒ 律之適用域 = 輕八重態；粲／底不落 ⇒ **扇區特定，禁作普適外推**"
          if any(r["sector"] == "輕" and r.get("in_window") for r in rows)
          else "判：連輕扇區亦不落 ⇒ 迹律失效（須重審）")
    OUT.write_text(json.dumps({"delta_N_MeV": mp.nstr(dN, 12), "law": "3/16",
                               "rows": rows, "hits": [r["sector"] for r in hits]},
                              ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())