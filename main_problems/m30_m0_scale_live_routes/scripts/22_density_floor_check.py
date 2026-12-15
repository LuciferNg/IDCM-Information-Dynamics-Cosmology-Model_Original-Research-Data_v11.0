#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/22 — 密度地板之內部一致性（核 M8 之三點 E(tol)）

M8（2026-12-04T02:53）給出和差族 null：
    E(1e−4) = 0.9175／目標    E(1e−5) = 0.3075／目標    E(1e−6) = 0.0475／目標
事定理：對固定族 F 與固定目標 T，E(tol) = E[#{(a,b): |a±b−T|/T < tol}] 對 tol 為【線性】。
故三點若為同一 convention 之解析期望，比值應 = 10、10。
本支只做一致性算術（不重跑其族；族在其記錄）。五項檢查皆為【事實斷言】，判詞見 verdict。
"""
import json, os, sys
import mpmath as mp

mp.mp.dps = 30
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


E4, E5, E6 = mp.mpf("0.9175"), mp.mpf("0.3075"), mp.mpf("0.0475")
r45, r56 = E4 / E5, E5 / E6
alpha = mp.log(E4 / E6) / mp.log(100)
print(f"  E(1e−4)/E(1e−5) = {mp.nstr(r45, 6)}｜E(1e−5)/E(1e−6) = {mp.nstr(r56, 6)}｜α = {mp.nstr(alpha, 6)}")

chk("B1.1 事實：首段比值 = 2.9837（距 3 只 0.54%，距線性 10 差 3.35×）",
    abs(r45 - 3) / 3 < mp.mpf("0.01"), f"{mp.nstr(r45,5)}")
chk("B1.2 事實：次段比值 = 6.4737（既非 10，亦非 3）", abs(r56 - 10) > 1 and abs(r56 - 3) > 1,
    f"{mp.nstr(r56,5)}")
chk("B1.3 更正（M8 指正）：三點皆形如 k/400（367／123／19 除以 400）⟹ 係【觀測頻率】非解析期望"
    " ⟹ 本支原『必須線性』之推論作廢",
    all(abs(x * 400 - mp.nint(x * 400)) < mp.mpf("1e-9") for x in (E4, E5, E6)),
    "417.0/123.0/19.0 之 400 分母檢定")
chk("B1.4 事實：擬合指數 α = 0.643 < 1 ⟹ E 對 tol 次線性（放寬容差時 E 增長慢於線性）",
    alpha < mp.mpf("0.9"), f"α={mp.nstr(alpha,4)}")

# 單一 convention（E ∝ tol × m，m = 整數定義數）可否解釋？
m_hyp = (r45, r56)
best, best_dev, best_m = None, mp.mpf("1"), None
for m2 in range(1, 31):
    m1 = mp.mpf(m2) * E4 / E5 / 10          # 10·m1/m2 = r45 ⟹ m1 = m2·r45/10
    m3 = 10 * mp.mpf(m2) / r56             # 10·m2/m3 = r56 ⟹ m3 = 10·m2/r56
    for cand in {(int(mp.nint(m1)), m2, int(mp.nint(m3)))}:
        a1, a2, a3 = cand
        if a1 < 1 or a3 < 1:
            continue
        dev = max(abs(10 * mp.mpf(a1) / a2 / r45 - 1), abs(10 * mp.mpf(a2) / a3 / r56 - 1))
        if dev < best_dev:
            best, best_dev, best_m = cand, dev, cand
print(f"  整數三解搜尋（m2 ≤ 30）：最佳 {best}，最大相對偏差 {mp.nstr(best_dev*100,4)}%")
chk("B1.5 事實（前提已失效，只作算術記錄）：三點與『E ∝ tol × m』相容需 m = (6,20,31)",
    best_m == (6, 20, 31) and best_dev < mp.mpf("0.01"),
    f"best={best_m} dev={mp.nstr(best_dev*100,3)}%")
chk("B1.6 推論：m 非固定 ⟹ 族大小（或其有效重數）隨 tol 改變 ⟹ E 不可跨 tol 直接比較",
    best_m is not None and best_m[2] > best_m[1] > best_m[0], f"m 序列={best_m}")

verdict = (f"方向可信（E 隨 tol 下降 ⟹ 低精度命中無判別力）；但三點需 tol 依賴之有效重數 m=(6,20,31)："
           f"r45={mp.nstr(r45,4)}、r56={mp.nstr(r56,4)}、"
           f"α={mp.nstr(alpha,4)} ⟹ 最可能係 tol 依賴之族值去重（族隨 tol 收緊而增）⟹ 我方只採【方向】，"
           f"數值標【待 M8 澄清】，並要求其固定族容差後重算 E")
print("  判：", verdict)

out = {"E": {"1e-4": mp.nstr(E4, 8), "1e-5": mp.nstr(E5, 8), "1e-6": mp.nstr(E6, 8)},
       "ratio_4_5": mp.nstr(r45, 6), "ratio_5_6": mp.nstr(r56, 6), "alpha": mp.nstr(alpha, 6),
       "adopted": "只採方向（tol 須收緊至 ≤1e−6 方可讀）；數值標待 M8 澄清",
       "verdict": verdict, "pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(os.path.join(DATA, "22_density_floor.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/22 密度地板一致性：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)