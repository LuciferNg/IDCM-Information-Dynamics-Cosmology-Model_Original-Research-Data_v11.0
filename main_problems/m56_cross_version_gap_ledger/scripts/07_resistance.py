#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / GL6 — 抗性指標（分版本，唔混算）

★ 陷阱⑧：v10 之「外部可殺預言」與 v11 之「內生 no-go」係兩套語義，混算得出無意義比值。
本腳本因此**只出兩個分版本指標**，並明示不可合併：

  A_v  = 外部可殺預言數（該項之生死由外部量度決定）
  B_v  = 內生 no-go 數（由 𝒯 結構自身判死，唔關數據事）
  R_v  = A_v / B_v（僅版本內有意義）
  另有 C_v = 結構死結（判準 by-construction 不可滿足）—— 唔屬 A 亦唔屬 B，單獨列。

A 之組成：待數據項（四態 D）＋ 已由觀測判死之項（X 且判據為觀測）。
B 之組成：X 且判據為內生結構 no-go。
v11 之 B 由 register 直接取（verdict ∈ negative/falsified）。

輸出：data/07_resistance.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STATES = os.path.join(ROOT, "data", "05_states.json")
SNAP = os.path.join(ROOT, "data", "01_register_snapshot.json")
OUT = os.path.join(ROOT, "data", "07_resistance.json")

# X 項之判死來源（逐項標；禁憑印象）
X_SRC = {
 # 觀測判死（外部量度決定）
 "O14":  "obs:BBN Ω_b=1/20(O168)",
 "O19":  "obs:Planck 11 異常 0/11(M17)",
 "O26":  "obs:全息軸對齊被數據否決",
 "O49":  "obs:DESI DR2 Σm<0.064（G2）",
 "P6":   "obs:DESI DR2 Σm<0.064（G2）",
 "O181": "obs:採樣 floor／λEdd common-mode ⟹ 不可達",
 # 結構死結（判準不可滿足）
 "P4":   "struct:G6 SO 40% 天 < 50% 判準 ⟹ by-construction VOID",
 # 內生 no-go（𝒯 自身判死）
 "O130": "endo:v9 定量聲稱全失效（內部重驗）",
 "O131": "endo:v9 物理層全失效（內部重驗）",
 "O132": "endo:v9 α_evol 偽影（內部重驗）",
 "O224": "endo:2I 完全群全實特徵標 ⟹ 相位層不可能",
 "O239": "endo:φ² 冪律 = M9 域分離禁區",
 "O247": "endo:質子/原子質量三層 no-go",
 "O257": "endo:後驗揀值（1/75 vs 1/76）",
 "O35":  "endo:sin 框架已否證(O136)",
 "O36":  "endo:m∝ω_n 已否證(O136)",
 "P9":   "endo:φ 冪族全死(M9 域分離)",
 "O88/composite-dB1-channel": "endo:繞數 no-go（3∤88）",
 "O102": "endo:4 impossible proofs（12⬠↔su(12) 結構不可能；29/29 PASS）",
}


def main():
    st = json.load(open(STATES, encoding="utf-8"))
    snap = json.load(open(SNAP, encoding="utf-8"))
    rows = st["mains"] + st["subs"]

    D = [r["pid"] for r in rows if r["態"] == "D"]
    X = [r["pid"] for r in rows if r["態"] == "X"]
    miss = [p for p in X if p not in X_SRC]
    obs = [p for p in X if X_SRC.get(p, "").startswith("obs:")]
    struct = [p for p in X if X_SRC.get(p, "").startswith("struct:")]
    endo = [p for p in X if X_SRC.get(p, "").startswith("endo:")]

    A10 = len(D) + len(obs)
    B10 = len(endo)
    C10 = len(struct)

    v11 = [p["pid"] for p in snap["problems"]
           if p["version"] == "v11.0" and p["verdict"] in ("negative", "falsified")]
    B11 = len(v11)
    A11 = 0   # M17：v11 對 Planck 11 項大尺度異常零預言；本輪無新增外部可殺預言
    print("M56/GL6 — 抗性指標（分版本；禁合併）")
    print()
    print("== v10（P/O 系列）==")
    print("  A_v10 外部可殺預言 = %d（待數據 %d ＋ 已觀測判死 %d）" % (A10, len(D), len(obs)))
    print("    待數據：" + " ".join(sorted(D)))
    print("    觀測判死：" + " ".join(sorted(obs)))
    print("  B_v10 內生 no-go = %d：%s" % (B10, " ".join(sorted(endo))))
    print("  C_v10 結構死結 = %d：%s" % (C10, " ".join(sorted(struct))))
    print("  R_v10 = A/B = %d/%d = %.2f" % (A10, B10, A10 / B10 if B10 else float("inf")))
    print("  外部死亡率 = %d/%d = %.1f%%" % (len(obs), A10, 100.0 * len(obs) / A10 if A10 else 0))
    print()
    print("== v11（M 系列）==")
    print("  A_v11 外部可殺預言 = %d（M17 已判零預言；本輪未新增天空預言）" % A11)
    print("  B_v11 內生 no-go = %d（register verdict ∈ negative/falsified）" % B11)
    print("    " + " ".join(sorted(v11)))
    print("  R_v11 = %d/%d = %.2f" % (A11, B11, A11 / B11 if B11 else 0.0))
    print()
    print("★ 判讀：v10 = 外部可殺為主（R=%.2f，外部死亡率 %.0f%%）；"
          % (A10 / B10 if B10 else 0, 100.0 * len(obs) / A10 if A10 else 0))
    print("        v11 = 純內生（R=0，B=%d）⟹ 兩者係相反機器，合併比值無意義（陷阱⑧）。" % B11)
    if miss:
        print("⚠ 未標判死來源之 X 項：%s" % " ".join(miss))
    json.dump({"v10": {"A": A10, "B": B10, "C": C10, "D": sorted(D), "obs_kill": sorted(obs),
                       "endo": sorted(endo), "struct": sorted(struct),
                       "R": A10 / B10 if B10 else None},
               "v11": {"A": A11, "B": B11, "pids": sorted(v11), "R": 0.0},
               "x_src": X_SRC, "missing_src": miss},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print()
    print("data → %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
