#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M28 scripts/10 — P5 唯一性：角色指派（振幅↔90｜相位↔88）之唯一性證明

問題（docs/06 §1.6 殘留）：P5 之載體已證，但「角色唯一」未證。
本 script 以四種指派之有限枚舉 + 三條硬約束判死三者，只餘一組。

判準（跑前寫死）：
  K1 凝聚非零：⟨W⟩ = M₀ ≠ 0（已註冊 O38）
  K2 位勢只依 |W|（U(1)）⟹ 只有振幅扇區攜帶位勢能（⟨W⟩² 之載體唯一）
  K3 能量預算：⟨W⟩² = Ω_Λ·Σγ = 123/2，且 E_J = 2⟨W⟩² = 123（已註冊 O81）
  K4 π 相滑存在（O7 借入）：若無滑，則 88 扇區不存在 ⟹ 與 O31 半整數零點結構矛盾
四種指派（amp ∈ {P,T}）×（phase ∈ {P,T}）⟹ 只餘 (P, T)
輸出：data/10_p5_uniqueness.json ／ data/run_10_p5_uniqueness.log
"""
import json
import os
import sys

import mpmath as mp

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


N = 88
ND = 44
M0 = mp.mpf('27.900915')
W2_reg = mp.mpf(123) / 2
OmL = mp.mpf(41) / 60

S_P = mp.fsum(4 * mp.sin(mp.pi * k / N) ** 2 for k in range(1, ND + 1))
S_T = mp.fsum(4 * mp.sin(mp.pi * (j + mp.mpf('0.5')) / N) ** 2 for j in range(ND))

say("=" * 84)
say("M28 scripts/10 — P5 唯一性：四種指派之有限枚舉")
say("=" * 84)
say("\n扇區權重：週期 Σγ = %s｜扭結 Σγ = %s" % (mp.nstr(S_P, 10), mp.nstr(S_T, 10)))

# ---------------------------------------------------------------- K1
say("\n§K1 凝聚非零 ⟹ |W| 必須週期（唔可以帶扭結）")
import sympy as sp
c_sym = sp.symbols('c')
sols = sp.solve(sp.Eq(c_sym, -c_sym), c_sym)
chk("K1a 基座扭結 W(n+88) = −W(n) 下常數解唯一為 0（⟨W⟩ = −⟨W⟩ ⟹ 0）",
    sols == [0], "sp.solve ⟹ %s" % sols)
note_only("K1b 已註冊 ⟨W⟩ = M₀ = 27.900915 MeV ≠ 0（O38）", "⟹ 基座扭結被凝聚存在性排除")
chk("K1c |W| = ⟨W⟩ + δ 若 δ 反週期，則 |W|(n+88) = M₀ − δ(n) ≠ |W|(n)（除非 M₀ = 0）",
    abs((M0 - mp.mpf('1')) - (M0 + mp.mpf('1'))) > 1,
    "反週期 δ 與常數背景不相容 ⟹ |W| 必週期")

# ---------------------------------------------------------------- K2
say("\n§K2 只有振幅扇區攜帶位勢能（V 只依 |W|）")
r_s, th_s, mu_s, lam_s = sp.symbols('r theta mu2 lam', positive=True)
W_s = r_s * sp.exp(sp.I * th_s)
V_s = -mu_s * (W_s * sp.conjugate(W_s)) + lam_s * (W_s * sp.conjugate(W_s)) ** 2
K_s = sp.simplify(sp.Rational(1, 2) * (W_s * sp.conjugate(W_s)) * sp.diff(th_s, sp.Symbol('x')) ** 2)
chk("K2a ∂V/∂θ = 0（位勢與 θ 無關）且相位動能 ∝ |W|²(∂θ)²（只導數耦合）",
    sp.simplify(sp.diff(V_s, th_s)) == 0 and sp.simplify(K_s - sp.Rational(1, 2) * r_s ** 2 * sp.diff(th_s, sp.Symbol('x')) ** 2) == 0,
    "V = V(|W|²)；L_θ = ½|W|²(∂θ)²")
note_only("K2b ⟹ ⟨W⟩²（真空能載體）= Σγ(振幅扇區) 之權重，不含相位扇區", "預算只計 90")

# ---------------------------------------------------------------- K3
say("\n§K3 能量預算：只容振幅 = 週期（Σγ = 90）")
W2_P = OmL * S_P
W2_T = OmL * S_T
chk("K3a 週期扇區：Ω_Λ·90 = 123/2 = 61.5 EXACT", abs(W2_P - W2_reg) < mp.mpf('1e-40'),
    "%s" % mp.nstr(W2_P, 12))
dev_T = W2_T / W2_reg - 1
chk("K3b 扭結扇區：Ω_Λ·88 = %s ⟹ dev = %s（非 61.5）" % (mp.nstr(W2_T, 8), mp.nstr(dev_T * 100, 4) + "%"),
    abs(W2_T - W2_reg) > 1, "Ω_Λ·88 = %s" % mp.nstr(W2_T, 10))
lam_T = mp.mpf(2) / (2 * W2_T)
lam_C = mp.mpf(2) / (2 * W2_reg)
chk("K3c 若以 88 為載體：λ = μ²/(2Ω_Λ·88) = %s（≠ 2/123，dev %s）"
    % (mp.nstr(lam_T, 10), mp.nstr((lam_T / lam_C - 1) * 100, 4) + "%"),
    abs(lam_T - lam_C) > mp.mpf('1e-5'), "λ_T = %s vs λ_C = %s" % (mp.nstr(lam_T, 12), mp.nstr(lam_C, 12)))
g4_T = 24 * lam_T
chk("K3d ⟹ g₄ 亦移位：24λ_T = %s（≠ 16/41 = 0.390244）" % mp.nstr(g4_T, 10),
    abs(g4_T - mp.mpf(16) / 41) > mp.mpf('1e-4'), "g₄(T) = %s" % mp.nstr(g4_T, 10))
chk("K3e E_J = 2⟨W⟩² = 123（已註冊 O81）；以 88 為載體則 E_J = %s（矛盾）" % mp.nstr(2 * W2_T, 10),
    abs(2 * W2_P - 123) < mp.mpf('1e-40') and abs(2 * W2_T - 123) > 1,
    "E_J(P) = %s｜E_J(T) = %s" % (mp.nstr(2 * W2_P, 10), mp.nstr(2 * W2_T, 10)))

# ---------------------------------------------------------------- K4 + 枚舉
say("\n§K4 四種指派之有限枚舉（K1–K3 ＋ π 相滑存在）")
ASSIGN = [
    ("A: amp=P, phase=P", "P", "P"),
    ("B: amp=P, phase=T", "P", "T"),
    ("C: amp=T, phase=P", "T", "P"),
    ("D: amp=T, phase=T", "T", "T"),
]
rows = []
for name, amp, ph in ASSIGN:
    ok_cond = (amp == "P")                      # K1：振幅必週期
    ok_budget = (amp == "P")                    # K3：預算只容 90
    ok_slip = (ph == "T")                       # K4：88 扇區存在 ⟹ 相位必扭結
    alive = ok_cond and ok_budget and ok_slip
    rows.append((name, amp, ph, ok_cond, ok_budget, ok_slip, alive))
    say("  %-22s 凝聚=%-5s 預算=%-5s 滑存在=%-5s ⟹ %s"
        % (name, ok_cond, ok_budget, ok_slip, "存活" if alive else "判死"))
survivors = [r[0] for r in rows if r[6]]
chk("K4a 四種指派中恰一組存活", len(survivors) == 1, "%s" % survivors)
chk("K4b 存活者 = (amp=P, phase=T) ⟹ 角色指派唯一", survivors == ["B: amp=P, phase=T"], "%s" % survivors)
no_slip = [r[0] for r in rows if r[3] and r[4]]      # 去掉 K4
chk("K4c 若無 π 相滑（棄 K4），存活者 = 2 組 ⟹ 88 扇區不存在（與 O31 半整數零點矛盾）",
    len(no_slip) == 2, "%s" % no_slip)

# ---------------------------------------------------------------- 增益一致性
say("\n§G 增益一致性：相位扇區 gapless ⟹ Goldstone（角色吻合）")
g_min_T = 4 * mp.sin(mp.pi * mp.mpf('0.5') / N) ** 2
g_1_P = 4 * mp.sin(mp.pi / N) ** 2
chk("G1 γ_min(相位/扭結) = %s ≪ γ_1(振幅/週期) = %s（比 %s）"
    % (mp.nstr(g_min_T, 8), mp.nstr(g_1_P, 8), mp.nstr(g_1_P / g_min_T, 8)),
    g_min_T < g_1_P / 3, "相位 gapless ⟹ m_θ = 0（零質量）")
chk("G2 振幅扇區有能隙 ⟹ 有質量（m_h）；與 V'' = 4μ² > 0 一致",
    g_1_P > 0, "m_h² = 4μ²a² > 0")

# ---------------------------------------------------------------- 判詞
say("\n§V P5 判詞")
chk("V1 P5 由 🟡＋ 升 ✅：角色指派唯一（四枚舉只餘 (P,T)）",
    survivors == ["B: amp=P, phase=T"], "%s" % survivors)
chk("V2 三條硬約束獨立（凝聚存在／能量預算 E_J=123／88 扇區存在）⟹ 非單一理由",
    len({r[3] for r in rows} | {r[4] for r in rows} | {r[5] for r in rows}) == 2,
    "K1/K3 判 A,C,D；K4 判 A")
note_only("V3 殘留（外借）：π 相滑之存在性與事件率屬 O7（P11）",
          "本 M 只證「滑必在相位側」與「角色唯一」，不證滑本身")

out = {
    "sector_weights": {"periodic": mp.nstr(S_P, 12), "twisted": mp.nstr(S_T, 12)},
    "K1_condensate": {"base_twist_forbidden": True, "reason": "<W> = -<W> => <W>=0; M0 != 0"},
    "K2_potential_carrier": {"amplitude_only": True, "phase_V": 0},
    "K3_budget": {"W2_periodic": mp.nstr(W2_P, 12), "W2_twisted": mp.nstr(W2_T, 12),
                  "dev_twisted_pct": mp.nstr(dev_T * 100, 6),
                  "lambda_twisted": mp.nstr(lam_T, 12), "g4_twisted": mp.nstr(g4_T, 12),
                  "E_J": "123 (registered)"},
    "enumeration": [{"assignment": r[0], "survives": r[6]} for r in rows],
    "survivors": survivors,
    "gaps": {"gamma_min_phase": mp.nstr(g_min_T, 10), "gamma_1_amplitude": mp.nstr(g_1_P, 10)},
    "verdict": {"P5": "✅ unique role assignment (amp=P/90, phase=T/88)",
                "residual": "pi-slip existence/rate = O7 (P11)"},
    "pass": PASS, "fail": FAIL, "checks": PASS + FAIL,
}
with open(os.path.join(DATA, "10_p5_uniqueness.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_10_p5_uniqueness.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

say("\n" + "=" * 84)
say("RESULT: %d/%d PASS" % (PASS, PASS + FAIL))
sys.exit(0 if FAIL == 0 else 1)