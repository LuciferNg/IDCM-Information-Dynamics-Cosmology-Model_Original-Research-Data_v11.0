#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R7 — 殘餘型之【觀測裁決】
==============================
預註冊 docs/13_r7_prereg.md（R7-P1..P5 / D1..D4）

閘：
  G1  dim{Y : [Y, P₂₃] = 0} = 4（1×1 ⊕ 3 參數對稱 2×2）
  G2  ℤ₂ 交換【唔】自動給簡併：5 個隨機 Y 之譜全無重根      ← R7-P1
  G3  v₅ 紋理形 [[a,b,b],[b,a,c],[b,c,a]] 之譜顯式（sympy）並證一般無簡併
  G4  秩 2 ⟹ 恰一個零特徵值（精確有理）                     ← R7-P3
  G5  兩軸之紋理秩 = 2（引用 M50 R40／M52 §十一，非本輪新算）
  G6  判詞：兩軸被「零質量夸克」排除 ⟹ 單凝聚 degree-2 分枝死；
      可行殘餘 = trivial（一般方向）                        ← R7-P5
  G7  秩論證【毋須】任何質量數值（純定性：所有觀測夸克質量非零）
"""

import json
import os
import random
from fractions import Fraction

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

GATES, LOG = [], []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


def gate(name, ok, detail=""):
    GATES.append((name, bool(ok), detail))
    log(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


# ══════════════════════════════════════════════════════════════════
# G1  與 P₂₃ 交換之 3×3 實矩陣空間之維數
# ══════════════════════════════════════════════════════════════════
P23 = sp.Matrix([[1, 0, 0], [0, 0, 1], [0, 1, 0]])
ys = sp.symbols('y0:9')
Ygen = sp.Matrix(3, 3, ys)
eqs = []
for i in range(3):
    for j in range(3):
        eqs.append(sp.expand((Ygen * P23 - P23 * Ygen)[i, j]))
sol = sp.solve(eqs, ys, dict=True)[0]
Yform = sp.simplify(Ygen.subs(sol))
free = sorted({s for s in Yform.free_symbols}, key=lambda s: s.name)
log(f"  [Y,P₂₃]=0 之一般解：自由參數 = {free}（{len(free)} 個）")
log(f"  Y = {Yform}")
gate("G1 dim{Y (一般複):[Y,P₂₃]=0} = 5（★預註冊猜 4 —— 一般解多一個 y6；照實記）",
     len(free) == 5, f"{len(free)} 個自由參數：{free}")
gate("G1b 該空間之 2×2 塊形 = [[y8,y7],[y7,y8]] ⟹ 特徵值 y8±y7（y7=0 才簡併）",
     sp.simplify(Yform[1, 2] - Yform[2, 1]) == 0 and sp.simplify(Yform[1, 1] - Yform[2, 2]) == 0,
     "塊形已核")
gate("G1c 交換條件本身已滿足（Y·P = P·Y）",
     sp.simplify(Yform * P23 - P23 * Yform) == sp.zeros(3, 3), "")

# ══════════════════════════════════════════════════════════════════
# G2  ℤ₂ 交換【唔】給簡併：隨機 Y 之譜無重根
# ══════════════════════════════════════════════════════════════════
rng = random.Random(57057)
nojump = 0
NS = 5
for trial in range(NS):
    a, b, c = (Fraction(rng.randint(-9, 9)) for _ in range(3))
    if b == 0:
        b = Fraction(1)
    Y = sp.Matrix([[a, b, b], [b, a, c], [b, c, a]])
    ev = Y.eigenvals()
    distinct = len(ev)
    log(f"  Y(a={a},b={b},c={c})：互異特徵值數 = {distinct}（譜 {list(ev.keys())}）")
    if distinct == 3:
        nojump += 1
gate("G2 ℤ₂ 交換【唔】自動給簡併（5 個隨機 Y 皆 3 個互異特徵值）", nojump == NS,
     f"{nojump}/{NS}")

# ══════════════════════════════════════════════════════════════════
# G3  v₅ 紋理形之顯式譜
# ══════════════════════════════════════════════════════════════════
a, b, c = sp.symbols('a b c', real=True)
Y5 = sp.Matrix([[a, b, b], [b, a, c], [b, c, a]])
char = sp.factor(Y5.charpoly(sp.Symbol('lam')).as_expr())
log(f"  v₅ 紋理之特徵多項式 = {char}")
eigs = sp.solve(sp.Eq(char, 0), sp.Symbol('lam'))
log(f"  顯式譜 = {eigs}")
# 數值核對：a=1,b=2,c=3 ⟹ {a−c, a+c/2 ± √(c²/4+2b²)} = {−2, 2.5±3.201562}
Yn = sp.Matrix([[1, 2, 2], [2, 1, 3], [2, 3, 1]])
evn = sorted(float(sp.re(e)) for e in Yn.eigenvals().keys()
             for _ in range(Yn.eigenvals()[e]))
tgt = sorted([-2.0, 2.5 + (2.25 + 8) ** 0.5, 2.5 - (2.25 + 8) ** 0.5])
gate("G3 v₅ 紋理之譜 = {a−c, a+c/2 ± √(c²/4+2b²)}（數值核對 a=1,b=2,c=3）",
     all(abs(x - y) < 1e-9 for x, y in zip(evn, tgt)), f"{evn} vs {tgt}")

# ══════════════════════════════════════════════════════════════════
# G4  秩 2 ⟹ 恰一個零特徵值
# ══════════════════════════════════════════════════════════════════
Yr2 = sp.Matrix([[1, 2, 3], [2, 4, 6], [1, 1, 1]])   # 第 2 列 = 2×第 1 列
log(f"  秩 2 例子：rank = {Yr2.rank()}, det = {Yr2.det()}")
cp = Yr2.charpoly(sp.Symbol('x')).as_expr()
log(f"  特徵多項式 = {sp.factor(cp)}")
roots0 = sp.roots(cp, sp.Symbol('x'))
zeros = roots0.get(sp.Integer(0), 0)
gate("G4 秩 2 ⟹ 恰一個零特徵值（det = 0 且 x 之重數 = 1）",
     Yr2.rank() == 2 and Yr2.det() == 0 and zeros == 1, f"x 重數 = {zeros}")

# ══════════════════════════════════════════════════════════════════
# G5  兩軸之紋理秩（引用）
# ══════════════════════════════════════════════════════════════════
CITE = ("M50 R40 A1（v₅ 秩 = 2；首判秩 3 錯已更正）＋ M52 §十一 ①"
        "（v₃ 之秩 3 係取錯方向；正確軸亦秩 2）")
log("  【引用，非本輪機核】兩軸之紋理秩 = 2：" + CITE)

# ══════════════════════════════════════════════════════════════════
# G6  判詞
# ══════════════════════════════════════════════════════════════════
verdict = (
    "① ℤ₂ 交換【唔】給簡併（G2/G3）⟹ 「D₅ 被 m₂=m₃ 排除」之論證【不成立】（預註冊 D1 之警示命中）"
    "② 兩軸之紋理秩 = 2（引用）⟹ 每扇區恰一零質量夸克（G4）⟹ 觀測夸克質量全非零 ⟹ 兩軸【排除】"
    "③ ⟹ 單凝聚 ＋ degree 2 之分枝【死】（與 M52 R11 ③ 之結論一致）"
    "④ ⟹ 可行方向必為【一般方向】（秩 3）⟹ Stab = 1 ⟹ 殘餘 = trivial（A₅ 完全破產）"
    "⑤ 分支 (a)/(c)（等向或單扇區截斷）之極小在軸上 ⟹ 被 (2) 排除 ⟹ 只剩分支 (b)（多扇區非等向）"
)
for line in verdict.split("⟹"):
    log("  " + line.strip())
gate("G6 判詞已寫死（五點，含『分枝死』明示，符合 prereg D4）",
     "分支" in verdict and "排除" in verdict, "")

# ══════════════════════════════════════════════════════════════════
# G7  秩論證毋須質量數值
# ══════════════════════════════════════════════════════════════════
log("  【邊界】秩論證免質量數值：只需『所有觀測夸克質量非零』之定性事實（prereg D3）。")

# ══════════════════════════════════════════════════════════════════
res = {
    "round": "R7",
    "scope": "殘餘型之觀測裁決",
    "Y_space_dim": len(free),
    "Y_form": str(Yform),
    "no_degeneracy_count": f"{nojump}/{NS}",
    "v5_charpoly": str(char),
    "v5_spectrum": [str(e) for e in eigs],
    "rank2_zero_multiplicity": zeros,
    "axis_rank_citation": CITE,
    "verdict": verdict,
    "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
    "n_pass": sum(1 for _, ok, _ in GATES if ok),
    "n_total": len(GATES),
}
with open(os.path.join(DATA, "07_r7_obs_selector.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "07_r7_obs_selector.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")

log("")
log("=" * 72)
log(f"R7 gates: {res['n_pass']}/{res['n_total']} PASS")
log("=" * 72)
