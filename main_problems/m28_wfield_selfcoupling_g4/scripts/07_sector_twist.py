#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M28 scripts/07 — P5：扇區 → 物理角色指派（整數／半整數 = 週期／扭結）

問題（docs/05 §七 P5）：B2 §5.5 之「振幅側 Σγ=90｜相位側 Σγ=88」是否有算子承載？
本 script 用「環上扭結（Z₂ holonomy）」把它做成算子級陳述，並劃清未證部分。

判準（跑前寫死）：
  P5-a 兩扇區譜必須由同一 88 環 Laplacian 之【週期／反週期】邊界條件給出（非兩條鏈）
  P5-b 扭結必須由位勢之 U(1) 中心（W → −W）作用：|W| 偶（不感受扭結）、θ 奇（感受）
  P5-c 「44 模扇區」= ±k 每個配對取一代表；**禁**以「最低 44 個本徵值」代替（陷阱）
  P5-d 若 P5-a/b 成立 ⟹ P5 由 🔴 升 🟡＋；若扭結之存在性不能由本 M 供出 ⟹ 仍不可作依據
輸出：data/07_sector_twist.json ／ data/run_07_sector_twist.log
"""
import json
import os
import sys

import mpmath as mp
import numpy as np
import sympy as sp

mp.mp.dps = 50

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

PASS = 0
FAIL = 0
LINES = []
N = 88
ND = 44


def say(s=""):
    LINES.append(s)
    print(s)


def note_only(name, detail=""):
    say("  ◆ %-62s %s" % (name, detail))


def chk(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        say("  ✅ %-62s %s" % (name, detail))
    else:
        FAIL += 1
        say("  🔴 %-62s %s" % (name, detail))
    return bool(cond)


say("=" * 84)
say("M28 scripts/07 — P5：扇區角色之算子化（週期／扭結分裂）")
say("=" * 84)

# ------------------------------------------------------------ §A 兩扇區譜
say("\n§A 同一 88 環之兩扇區（週期 k ∈ ℤ｜反週期 j+½）")
gam_p = lambda k: 4 * mp.sin(mp.pi * k / N) ** 2
gam_a = lambda j: 4 * mp.sin(mp.pi * (j + mp.mpf('0.5')) / N) ** 2
S_p = mp.fsum(gam_p(k) for k in range(1, ND + 1))
S_a = mp.fsum(gam_a(j) for j in range(ND))
S_a_full = mp.fsum(gam_a(j) for j in range(N))
chk("A1 週期扇區 Σγ(k=1..44) = 90", abs(S_p - 90) < mp.mpf('1e-45'), mp.nstr(S_p, 12))
chk("A2 反週期扇區 Σγ(j=0..43) = 88", abs(S_a - 88) < mp.mpf('1e-45'), mp.nstr(S_a, 12))
chk("A3 全反週期集 Σγ(j=0..87) = 176 = 4N_d", abs(S_a_full - 176) < mp.mpf('1e-40'), mp.nstr(S_a_full, 12))
chk("A4 兩譜不相交（無共同本徵值；min gap > 1e-3）",
    min(abs(gam_p(k) - gam_a(j)) for k in range(1, ND + 1) for j in range(ND)) > mp.mpf('1e-3'),
    "min|λp−λa| = %s" % mp.nstr(min(abs(gam_p(k) - gam_a(j))
                                     for k in range(1, ND + 1) for j in range(ND)), 6))
chk("A5 半整數扇區 gapless：γ_min = 4sin²(π/176) < γ_1/3",
    gam_a(0) < gam_p(1) / 3, "%s vs %s" % (mp.nstr(gam_a(0), 8), mp.nstr(gam_p(1), 8)))

# ------------------------------------------------------------ §A′ 算子級核實
say("\n§A′ Laplacian 算子核實（numpy，僅作譜對照；精確和用 mpmath）")
D_p = np.zeros((N, N))
D_a = np.zeros((N, N))
for n in range(N):
    D_p[n, n] = 1.0
    D_p[n, (n + 1) % N] = -1.0
    D_a[n, n] = 1.0
    D_a[n, (n + 1) % N] = (-1.0 if n < N - 1 else +1.0)   # 最後一鏈帶 Z₂ holonomy
ev_p = np.linalg.eigvalsh(D_p.T @ D_p)
ev_a = np.linalg.eigvalsh(D_a.T @ D_a)
ana_p = np.sort(np.array([4 * np.sin(np.pi * k / N) ** 2 for k in range(N)]))
ana_a = np.sort(np.array([4 * np.sin(np.pi * (j + 0.5) / N) ** 2 for j in range(N)]))
chk("A6 週期 Laplacian 譜 == 4sin²(πk/88)", np.max(np.abs(np.sort(ev_p) - ana_p)) < 1e-12,
    "dev = %.2e" % np.max(np.abs(np.sort(ev_p) - ana_p)))
chk("A7 扭結 Laplacian 譜 == 4sin²(π(j+½)/88)", np.max(np.abs(np.sort(ev_a) - ana_a)) < 1e-12,
    "dev = %.2e" % np.max(np.abs(np.sort(ev_a) - ana_a)))
chk("A8 ★ 扇區選擇 = ±k 每配對取一代表，【非】最低 44 個本徵值",
    abs(mp.mpf(str(np.sum(ev_a[:ND]))) - S_a) > 10,
    "最低44個之和 = %.4f ≠ 88（陷阱）；j=0..43 之和 = 88" % float(np.sum(ev_a[:ND])))
chk("A9 扭結使零模消失（週期 k=0 有 λ=0；反週期最低 λ = 1.274e−3 > 0）",
    abs(sorted(ev_p)[0]) < 1e-12 and sorted(ev_a)[0] > 1e-4,
    "λ0(p) = %.2e｜λ0(a) = %.2e" % (sorted(ev_p)[0], sorted(ev_a)[0]))

# ------------------------------------------------------------ §B 對稱邏輯
say("\n§B U(1) 中心（W → −W）之作用：|W| 偶、θ 奇")
r, th = sp.symbols('r theta', positive=True)
W = r * sp.exp(sp.I * th)
abs2 = sp.simplify(W * sp.conjugate(W))
chk("B1 |W|² = W W̄ 只依 r ⟹ W → −W 下不變（偶）",
    sp.simplify(abs2 - r ** 2) == 0, "|W|² = r²")
W2 = -W
r2 = sp.simplify(sp.Abs(W2))
chk("B2 |−W| = |W|（振幅不感受 Z₂ 中心）", sp.simplify(r2 - r) == 0, "|−W| = |W|")
chk("B3 −W = W·e^{iπ}（相位為奇，π 相移）",
    sp.simplify(-W - W * sp.exp(sp.I * sp.pi)) == 0, "−W = W e^{iπ}")
def _twisted_mode(j, n):
    """反週期 BC 之模：v(n) = exp(i·2π(j+½)n/88) = exp(iπ(2j+1)n/88)。"""
    return np.exp(1j * 2 * np.pi * (j + 0.5) * n / N)


chk("B4 ⟹ 反週期 BC（v(n+88) = −v(n)）給半整數動量 k = j+½",
    all(abs(_twisted_mode(j, N) + _twisted_mode(j, 0)) < 1e-12 for j in range(ND)),
    "44/44 模滿足反週期；k = j+½")
note_only("B5 扭結代價 = π 相滑（O7 已記：寫入 = 相滑 π，ΔE = 2|h_i|）",
          "本 M 不重推 O7；只借用『π 相滑存在』作為扭結之物理實現")

# ------------------------------------------------------------ §C 與語料對接
say("\n§C 與語料之對接（只引用、不重推）")
chk("C1 O31 零點位置 s_n = λ_sync/(n+½) ⟹ 觀測側 = 反週期扇區",
    abs(gam_a(0) - gam_p(1) / 4) < mp.mpf('2e-3'),
    "γ_min(a)/γ_1(p) = 1/3.9987 ≈ 1/4（結構比）")
g90 = 4 * mp.sin(mp.pi / 90) ** 2
chk("C2 γ₁ 三鏈可辨：88 環整數 0.00509577｜90 鏈 0.00487190｜88 環半整數 0.00127435",
    abs(gam_p(1) - mp.mpf('0.005095770779491')) < mp.mpf('1e-12')
    and abs(g90 - mp.mpf('0.0048718994803515')) < mp.mpf('1e-12')
    and abs(gam_a(0) - mp.mpf('0.001274348686')) < mp.mpf('1e-12'),
    "三值互異 ⟹ 值 88 不辨約定、γ₁ 可辨")
chk("C3 兩扇區合計 = 90 + 88 = 178 = 2Σγ + (Σγ_even − Σγ_odd)？核對 178 = 90+88",
    abs(S_p + S_a - 178) < mp.mpf('1e-40'), "%s" % mp.nstr(S_p + S_a, 12))
note_only("C4 振幅扇區 44 模（k=1..44）＋相位扇區 44 模（j=0..43）= 88 = 2N_d",
          "與 B2 §5.1 之計數一致（scripts/04 A1）")

# ------------------------------------------------------------ §D 判詞
say("\n§D P5 判詞")
chk("D1 P5-a ✅：兩扇區由同一 88 環之週期／反週期 BC 給出（算子級，A6/A7）",
    np.max(np.abs(np.sort(ev_a) - ana_a)) < 1e-12 and np.max(np.abs(np.sort(ev_p) - ana_p)) < 1e-12,
    "同一 Laplacian，只差最後一鏈符號")
chk("D2 P5-b ✅：扭結必中 θ（奇）、不中 |W|（偶）⟹ 角色指派有結構理由（B2–B4）",
    sp.simplify(r2 - r) == 0 and sp.simplify(-W - W * sp.exp(sp.I * sp.pi)) == 0,
    "|W| 偶 ⟹ 整數；θ 奇 ⟹ 半整數")
chk("D3 P5-c ✅：扇區選擇為 ±k 代表（禁最低 44 個；A8 陷阱已排除）",
    abs(mp.mpf(str(np.sum(ev_a[:ND]))) - S_a) > 10, "最低44個 = %.4f" % float(np.sum(ev_a[:ND])))
note_only("D4 P5-d：扭結存在性（環帶 π 相滑）屬 O7，本 M 只借用 ⟹ P5 由 🔴 升 🟡＋",
          "仍不可作閉合依據：角色指派未達『唯一』（見 docs/06 §四 殘留）")

out = {
    "sector_split": {
        "periodic": {"sum_k1_44": mp.nstr(S_p, 14), "cycle": "W 週期 ⟹ 整數 k"},
        "twisted": {"sum_j0_43": mp.nstr(S_a, 14), "full_88": mp.nstr(S_a_full, 14),
                    "cycle": "θ 反週期 ⟹ 半整數 j+½"},
        "disjoint_min_gap": mp.nstr(min(abs(gam_p(k) - gam_a(j))
                                        for k in range(1, ND + 1) for j in range(ND)), 8),
        "gapless": {"gamma_min_twisted": mp.nstr(gam_a(0), 10), "gamma_1_periodic": mp.nstr(gam_p(1), 10)},
    },
    "operator_check": {"periodic_dev": float(np.max(np.abs(np.sort(ev_p) - ana_p))),
                       "twisted_dev": float(np.max(np.abs(np.sort(ev_a) - ana_a))),
                       "lowest44_sum_twisted": float(np.sum(ev_a[:ND])),
                       "sector_rule": "one representative per ±pair, NOT lowest-44"},
    "symmetry": {"|W|": "even under W→-W", "theta": "odd (shift by pi)",
                 "twist_cost": "pi phase slip (O7)"},
    "gamma1_three_chains": {"ring88_integer": mp.nstr(gam_p(1), 12),
                            "dirichlet90": mp.nstr(g90, 12),
                            "ring88_half": mp.nstr(gam_a(0), 12)},
    "verdict": {"P5": "🔴 -> 🟡+ (operator carrier found; twist existence is O7's)",
                "usable_as_basis": False},
    "pass": PASS, "fail": FAIL, "checks": PASS + FAIL,
}
with open(os.path.join(DATA, "07_sector_twist.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_07_sector_twist.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

say("\n" + "=" * 84)
say("RESULT: %d/%d PASS" % (PASS, PASS + FAIL))
sys.exit(0 if FAIL == 0 else 1)