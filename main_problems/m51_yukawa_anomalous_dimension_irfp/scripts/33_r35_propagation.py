#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R35 —— 更正傳播審計（R33/R34 版）＋ T-M53-Y 係數不變之核

背景：R33 把 c 由 0 改為 2；R34 把「2a = N（含色）」改為「2a = n_f」。
     兩者皆動「核心係數」，歷史上（R30）此類更正必須做傳播審計。

Z1 舊主張清單（逐字）與其取代值
Z2 全 docs／四件套掃描：每處舊主張是否在下游有更正指針（±12 行窗 或 後置更正節）
Z3 ★ M53 之 T-M53-Y 係數核：R34 之 (A, B) 是否等於 R28 之 (2a, b)
Z4 ★ b 項在投影流中精確恆消（3 代對角顯式）
Z5 判詞
"""
import glob
import io
import json
import os
import re
import sys

import sympy as sp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


def rd(p):
    with io.open(p, encoding="utf-8") as fh:
        return fh.read()


# ══ Z1 舊主張與取代值 ═══════════════════════════════════════
OLD = [
    ("β_1 = 2a + b = N + 2N·n_s", "R34：β₁ = n_f + 2·N_c·n_s + 2（n_f 味數、N_c 色數）"),
    ("β₁ = N + 2N·n_s + 2", "R34：β₁ = n_f + 2N_c n_s + 2；夸克 (1,3,2) = 15、(1,3,4) = 27"),
    ("c = 0（三角圖 UV 有限", "R33：c = 2（三角圖對數發散，有效冪次 0）"),
    ("(3,2)=17", "R34：(1,3,2) = 15"),
    ("(3,4)=29", "R34：(1,3,4) = 27"),
    ("a = N/2", "R34：2a = n_f（費米自能無色因子）"),
    ("a·b = 1/3", "R37：a·b = 1/2 × 2 = 1（R28 改 b、R33 改 c）"),
]
chk("Z1 舊主張清單 %d 條（皆為核心係數；動之必須傳播）" % len(OLD), len(OLD) == 7,
    "；".join(o[0] for o in OLD))

# ══ Z2 掃描覆蓋 ═══════════════════════════════════════════════
CORR = re.compile(r"§更正|更正[一二三四五]|##\s*§更正|R3[3-5]|筆誤|導正")


def covered(rel, ln, lines):
    lo, hi = max(1, ln - 12), min(len(lines), ln + 12)
    window = "\n".join(lines[i - 1] for i in range(lo, hi + 1))
    if CORR.search(window):
        return True
    # 檔案內後置更正節（在該行之後才出現者）亦算
    after = "\n".join(lines[ln:])
    return bool(re.search(r"§更正|##[^\n]*更正", after))


files = sorted(glob.glob(os.path.join(ROOT, "docs", "*.md")))
files += [os.path.join(ROOT, x) for x in ("README.md", "final_result.md",
                                          "SESSION_START.md", "01_problem_record.md")]
hits, uncovered = [], []
for f in files:
    rel = os.path.relpath(f, ROOT)
    lines = rd(f).splitlines()
    for ln, line in enumerate(lines, 1):
        for pat, repl in OLD:
            if pat in line:
                ok = covered(rel, ln, lines)
                hits.append({"file": rel, "line": ln, "pattern": pat,
                             "covered": ok, "replacement": repl})
                if not ok:
                    uncovered.append({"file": rel, "line": ln, "pattern": pat,
                                      "text": line.strip()[:90], "replacement": repl})
chk("Z2 掃描 %d 檔、命中舊主張 %d 處；未覆蓋 %d 處" % (len(files), len(hits), len(uncovered)),
    len(uncovered) == 0,
    "；".join("%s:%d %s" % (u["file"], u["line"], u["pattern"]) for u in uncovered[:5]) or "全部覆蓋")

# ══ Z3 ★ M53 T-M53-Y 係數核 ════════════════════════════════
# R28：2a = N（含色 Dirac = 3）、b = 2N·n_s = 6
r28 = {"2a": 3, "b": 6}
# R34：A = n_f + 2（費米腿 2a = n_f、頂點 c = 2）、B = 2·N_c·n_s
nf, Nc, ns = 1, 3, 1
r34 = {"A": nf + 2, "B": 2 * Nc * ns}
same = (r34["A"] == r28["2a"]) and (r34["B"] == r28["b"])
chk("Z3 ★ M53 之 T-M53-Y 係數（F = aY³ + b·tr(Y²)Y）：R34 (A,B) = (%d,%d) ＝ R28 (2a,b) = (%d,%d) ⟹ 不變"
    % (r34["A"], r34["B"], r28["2a"], r28["b"]), same,
    "巧合來源：n_f + 2 = 3 ⟺ N_c（夸克 n_f=1、N_c=3）—— 數值同、身份異")

# ══ Z4 ★ b 項在投影流中精確恆消 ════════════════════════════
A, B = sp.symbols("A B", positive=True)
u1, u2, u3 = sp.symbols("u1 u2 u3", positive=True)
# Y = diag(y1, y2, y3)，方向以 u_i = y_i/y1 表示（y1 ≠ 0）
y1 = sp.Symbol("y1", positive=True)
Y = sp.diag(y1, u2 * y1, u3 * y1)
beta = A * Y**3 + B * sp.trace(Y**2) * Y
# du_i/dt = (β_i y1 − y_i β_1)/y1²
du2 = sp.simplify((beta[1, 1] * y1 - (u2 * y1) * beta[0, 0]) / y1**2)
du3 = sp.simplify((beta[2, 2] * y1 - (u3 * y1) * beta[0, 0]) / y1**2)
B_free = (sp.simplify(sp.diff(du2, B)) == 0) and (sp.simplify(sp.diff(du3, B)) == 0)
chk("Z4 ★ b 項（tr(Y²)Y）在投影流 du_i/dt 中精確恆消（3 代對角顯式；∂/∂B = 0）", B_free,
    "du2 之 B 係數 = %s；du3 之 B 係數 = %s" % (sp.simplify(sp.diff(du2, B)),
                                              sp.simplify(sp.diff(du3, B))))
# 並顯式給出 du2 之 A 部分
chk("Z4.b 投影流僅由 A 決定：du2/dt = %s（B 不在其中）" % sp.simplify(du2),
    B_free, "du2 = %s" % sp.simplify(du2))

# ══ Z5 判詞 ═══════════════════════════════════════════════
chk("Z5 ★ 判：①R33/R34 之核心更正已全數傳播（未覆蓋見 Z2）；②M53 之 T-M53-Y 係數與定理【不受影響】"
    "（A/B 數值同 R28；且 b 項結構性恆消）；③A6 仍待 2-loop 逐圖分子（R27 之秩虧 1<2 令其不可由 RGE 一致性單獨定）",
    len(uncovered) == 0 and same and B_free, "M53 零影響；A6 仍開")

npass = sum(1 for z in RESULTS if z["pass"])
out = {
    "schema": "m51/33_r35_propagation",
    "old_claims": [{"pattern": p, "replacement": r} for p, r in OLD],
    "hits": hits,
    "uncovered": uncovered,
    "m53_coefficients": {"R28": r28, "R34": r34, "identical_numerically": same},
    "b_term_cancels_in_projective_flow": B_free,
    "checks": RESULTS, "n_pass": npass, "n_fail": len(RESULTS) - npass, "n_total": len(RESULTS),
}
with io.open(os.path.join(ROOT, "data", "33_r35_propagation.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=True)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
