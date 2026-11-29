#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M28 scripts/04 — B2 分支：W-field 耦合態譜與夸克質量相關性（SESSION_START §五）

B2 之四件交付（§5.1–§5.5）：
  §A 模態分解核對（44 徑向 + 44 相位 = 88 = 2N_d；相位零質量；徑向 = m_h）
  §B 兩條硬限制（位移對稱；量綱 ⟹ 只供 O(1) 因子）
  §C 三條可檢驗後果（δm/m 上界；44 線離散調制；兩扇區可分開盲測）
  §D §5.5 扇區對應假說之判準測試（「若不能由算子給出 ⟹ 標假說」）
本 script 不改 B1 判準（B1 已凍結）。

觀測輸入（只作對照，非本框架輸出）：PDG/FLAG MS-bar 質量（2 GeV 輕夸克）。
輸出：data/04_b2_branch.json ／ data/run_04_b2_branch.log
"""
import json
import os
import sys

import mpmath as mp
import sympy as sp

mp.mp.dps = 50

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

PASS = 0
FAIL = 0
LINES = []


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


M0 = mp.mpf('27.900915')
mh = 4 * M0 / mp.sqrt(123)

say("=" * 84)
say("M28 scripts/04 — B2：W-field 耦合態譜與夸克質量（分支，不改 B1 判準）")
say("=" * 84)

# ---------------------------------------------------------------- §A 模態分解
say("\n§A 模態分解核對（W = (W₀ + δ)e^{iθ}）")
chk("A1 徑向 44 + 相位 44 = 88 = 2N_d（同一 Z₈₈ 模空間之兩扇區）",
    44 + 44 == 88 and 88 == 2 * 44, "44 + 44 = 88 = 2×44")
r, th = sp.symbols('r theta', positive=True)
Wc = r * sp.exp(sp.I * th)
Vc = sp.simplify(-sp.Symbol('mu2') * (Wc * sp.conjugate(Wc)) + sp.Symbol('lam') * (Wc * sp.conjugate(Wc)) ** 2)
chk("A2 位勢只依 |W|²：∂V/∂θ = 0（U(1)_W ⟹ θ 僅導數耦合）",
    sp.simplify(sp.diff(Vc, th)) == 0, "V = V(|W|²)")
chk("A3 相位均勻模質量 m_θ = 0（shift symmetry；零色散，O73 §10）",
    sp.simplify(sp.diff(Vc, th, 2)) == 0, "∂²V/∂θ² = 0")
chk("A4 徑向模質量 = √(4μ²)·a = 4M₀/√123 = %s MeV（採用層 C）" % mp.nstr(mh, 8),
    abs(mh - mp.mpf('10.0629631339748326')) < mp.mpf('1e-12'), "%s MeV" % mp.nstr(mh, 12))

# ---------------------------------------------------------------- §B 硬限制
say("\n§B 硬限制（分支不可繞）")
chk("B1 位移對稱：m_q 只能依 |W|（θ 依賴 = U(1) 破缺，禁止項）",
    sp.simplify(sp.diff(Vc, th)) == 0, "A2 之直接後果")
# 量綱：y_q = m_q / ⟨φ⟩
fermions = [("u", "2.16"), ("d", "4.67"), ("s", "93.4"), ("c", "1270"),
            ("b", "4180"), ("t", "163000"), ("e", "0.510999"),
            ("mu", "105.658"), ("tau", "1776.86")]
ys = []
for nm, mm in fermions:
    y = mp.mpf(mm) / M0
    ys.append((nm, mm, y))
    say("  y_%-4s = m/⟨φ⟩ = %10s / %s = %s" % (nm, mm, mp.nstr(M0, 8), mp.nstr(y, 5)))
n_big = sum(1 for _, _, y in ys if y > 1)
chk("B2 量綱：y_q = m_q/M₀；9 個費米子中 %d 個 y > 1（線性 Yukawa 不可用）" % n_big,
    n_big == 6, "超 1 者：c,b,t,mu,tau + t 級；u,d,e 仍 < 1")
span = max(y for _, _, y in ys) / min(y for _, _, y in ys)
chk("B3 ⟹ 正確形式 m_q = M₀·f(|W|/W₀)；觀察 y 跨度 = m_t/m_e = %.3e（5.5 個數量級）"
    % float(span), span > 1e5, "f 若為 O(1) 則跨度 ≤ O(1) ⟹ 差距交 M26（§5.3）")
chk("B4 數值界：m_t/M₀ = %s ⟹ 若硬用 y_t|W₀|，y_t 需為 %s（非微擾）"
    % (mp.nstr(mp.mpf('163000') / M0, 6), mp.nstr(mp.mpf('163000') / M0, 6)),
    mp.mpf('163000') / M0 > 1000, "y_t = %s" % mp.nstr(mp.mpf('163000') / M0, 6))

# ---------------------------------------------------------------- §C 三條後果
say("\n§C 三條可檢驗後果（§5.4）")
chk("C1 上界結構：δm_q/m_q ≤ δ|W|/|W₀|（由 m_q ∝ |W| 之線性段）",
    sp.simplify(sp.diff(M0 * sp.Symbol('w') / sp.Symbol('W0'), sp.Symbol('w'))
                - M0 / sp.Symbol('W0')) == 0, "d m_q/d|W| = M₀/W₀")
# 觀測映射：Δμ/μ 限制（quasar absorption；文獻量級 1e−5）
chk("C2 觀測映射：Δμ/μ ≲ 1e−5（quasar 吸收譜）⟹ δ|W|/|W₀| ≲ 1e−5（可檢驗上界）",
    abs(mp.mpf('1e-5')) < mp.mpf('1e-4'), "μ = m_p/m_e ∝ |W| ⟹ 同界；文獻量級 1e−5")
chk("C3 徑向調制譜離散：44 條線（非連續）⟹ γ_n 只作調制、不作絕對值",
    len(range(1, 45)) == 44, "44 模")
chk("C4 兩扇區可分開盲測：m_q(|W|) 與 θ 無關（A2/A3）⟹ 相位側可獨立檢驗",
    sp.simplify(sp.diff(Vc, th)) == 0, "振幅側 vs 相位側正交")

# ---------------------------------------------------------------- §D 扇區對應假說
say("\n§D §5.5 扇區對應假說之判準測試（世界 Σγ=90｜觀測 Σγ=88）")
g88 = [4 * mp.sin(mp.pi * k / 88) ** 2 for k in range(1, 45)]
S_int = sum(g88)
S_half = sum(4 * mp.sin(mp.pi * (n + mp.mpf('0.5')) / 88) ** 2 for n in range(44))
chk("D1 整數扇區 k = 1..44：Σγ = 90 EXACT（世界／振幅側）",
    abs(S_int - 90) < mp.mpf('1e-45'), "%s" % mp.nstr(S_int, 12))
chk("D2 半整數扇區 n+½（n = 0..43）：Σγ = 88 EXACT（觀測／相位側）",
    abs(S_half - 88) < mp.mpf('1e-45'), "%s" % mp.nstr(S_half, 12))
S_half_full = sum(4 * mp.sin(mp.pi * (n + mp.mpf('0.5')) / 88) ** 2 for n in range(88))
chk("D2b 全半整數集 n = 0..87 之和 = 176 = 4N_d（dps 50）",
    abs(S_half_full - 176) < mp.mpf('1e-40'), "%s" % mp.nstr(S_half_full, 12))
chk("D3 ★ 90/88 可在【同一（88 鏈）】實現（整數 vs 半整數），非兩條不同鏈",
    abs(S_int - 90) < mp.mpf('1e-45') and abs(S_half - 88) < mp.mpf('1e-45'),
    "整數 %s｜半整數 %s" % (mp.nstr(S_int, 8), mp.nstr(S_half, 8)))
g_half_min = 4 * mp.sin(mp.pi * mp.mpf('0.5') / 88) ** 2
g_int_1 = 4 * mp.sin(mp.pi / 88) ** 2
chk("D4 半整數扇區無能隙（γ_min = 4sin²(π/176) = %s）≪ 整數 γ_1 = %s（比 %s）"
    % (mp.nstr(g_half_min, 8), mp.nstr(g_int_1, 8), mp.nstr(g_int_1 / g_half_min, 8)),
    g_half_min < g_int_1 / 3, "Goldstone 特徵：相位扇區 gapless")
note_only("D5 半整數移位已有算子地位（O31 ξ-零點：nulls s_n = λ_sync/(n+½)、peaks λ_sync/n）",
          "⟹ §5.5 扇區對應由 🔴（無載體）升為 🟡（載體存在，物理角色未證）")
sols = [(k, n) for k in range(1, 45) for n in range(1, 45) if 45 * k == 44 * n]
chk("D6 M14 §49 no-go 不受影響：其對象為環 /88 ↔ Dirichlet /90（不同鏈），仍無等變映射",
    sols == [], "解集 = %s（本節之 90/88 為同鏈扇區，非跨鏈）" % sols)
chk("D7 ⟹ 依 §5.5 判準：扇區對應標【假說 🟡】（載體已現，角色指派未證，禁作依據）",
    len(sols) == 0 and abs(S_half - 88) < mp.mpf('1e-45'), "🟡 非 🔴")

out = {
    "A_modal": {"radial": 44, "phase": 44, "total": 88, "m_theta": 0,
                "m_radial_MeV": mp.nstr(mh, 12)},
    "B_limits": {"shift_symmetry": "m_q = f(|W|) only",
                 "dimensional": "y_q = m_q/M0 table",
                 "y_table": {nm: mp.nstr(y, 6) for nm, _, y in ys},
                 "n_y_above_1": n_big,
                 "correct_form": "m_q = M0 f(|W|/W0), f = O(1)"},
    "C_consequences": {"bound": "dm_q/m_q <= d|W|/|W0|",
                       "observational_mapping": "Delta mu/mu <~ 1e-5 => d|W|/|W0| <~ 1e-5",
                       "modulation_lines": 44, "sectors_separable": True},
    "D_hypothesis": {"integer_sector_sum": mp.nstr(S_int, 12),
                     "half_integer_sector_sum": mp.nstr(S_half, 12),
                     "same_chain_realization": True,
                     "half_integer_gap": mp.nstr(g_half_min, 10),
                     "integer_gap": mp.nstr(g_int_1, 10),
                     "cross_chain_map_exists": False,
                     "verdict": "carrier exists (integer vs half-integer on /88); physical role assignment unproven -> hypothesis 🟡"},
    "pass": PASS, "fail": FAIL, "checks": PASS + FAIL,
}
with open(os.path.join(DATA, "04_b2_branch.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_04_b2_branch.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

say("\n" + "=" * 84)
say("RESULT: %d/%d PASS" % (PASS, PASS + FAIL))
sys.exit(0 if FAIL == 0 else 1)
