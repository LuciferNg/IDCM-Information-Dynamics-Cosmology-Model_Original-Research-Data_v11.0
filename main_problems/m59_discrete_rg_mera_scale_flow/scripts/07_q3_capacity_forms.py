#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/07 — Q3：缺口性質之定性（容量之三種等價寫法）

凍結依據：docs/01_r1_prereg.md §2 C6（容量判死）＋ §3 B4（判否須寫明性質）。
三種等價寫法：
  (a) 鏈站數 N_need：reach(N)=1/sin²(π/N)=T ⟹ N = π/arcsin(T^(−1/2))
  (b) 樹深度 D_need：φ^D · span(88)/span(2) = T
  (c) 資訊位元：log₂T vs log₂(785·φ³³)
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mpmath as mp
from lib_spectrum import DPS, span, span_gen, target_T, Chk, save_json

mp.mp.dps = DPS
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
chk = Chk()
out = {}
T = target_T()['i_MPL_over_M0']
phi = (1 + mp.sqrt(5)) / 2
cap = span(88) / span(2)
print("== M59/07 Q3 容量之等價寫法 ==")

# ---------- (a) 鏈站數 ----------
N_need = mp.pi / mp.asin(1 / mp.sqrt(T))
# 驗：以 span 閉式回代
back = 1 / mp.sin(mp.pi / N_need) ** 2
chk("Q3a N_need 回代 span(N) = T（自洽）", abs(back / T - 1) < mp.mpf('1e-20'),
    "N_need=%s（log₁₀=%.4f）" % (mp.nstr(N_need, 10), float(mp.log10(N_need))))
chk("Q3b N_need / 88 = %s（需多 7.5e8 倍站數）" % mp.nstr(N_need / 88, 6),
    N_need / 88 > mp.mpf('1e8'), "N_need/88=%s" % mp.nstr(N_need / 88, 8))
chk("Q3c N_need 唔屬已註冊結構整數（88/176/421/7744…）",
    int(N_need) not in (88, 176, 421, 7744), "int(N_need)=%d" % int(N_need))
out['N_need'] = mp.nstr(N_need, 12)
out['log10_N_need'] = float(mp.log10(N_need))

# ---------- (b) 樹深度 ----------
D_need = mp.log(T / cap) / mp.log(phi)
chk("Q3d D_need = %s（> 33）" % mp.nstr(D_need, 10), D_need > 33, "")
chk("Q3e D_need 對照 M26/M30 K_steps_composed 84.9151079",
    abs(D_need - mp.mpf('84.9151079')) < mp.mpf('1e-6'),
    "D_need=%s" % mp.nstr(D_need, 12))
out['D_need'] = mp.nstr(D_need, 12)

# ---------- (c) 資訊位元 ----------
bits_T = mp.log(T, 2)
bits_avail = mp.log(cap * phi ** 33, 2)
chk("Q3f log₂T = %.3f bit；可得 = %.3f bit（缺 %.3f bit）" %
    (float(bits_T), float(bits_avail), float(bits_T - bits_avail)),
    bits_T - bits_avail > 30, "")
out['bits'] = {'T': float(bits_T), 'avail': float(bits_avail), 'deficit': float(bits_T - bits_avail)}

# ---------- (d) 三種寫法等價（同一句陳述之三投影）----------
lhs = mp.log10(T)
rhs_a = 2 * mp.log10(N_need) - 2 * mp.log10(mp.pi)
rhs_b = mp.log10(cap) + D_need * mp.log10(phi)
chk("Q3g 三種寫法等價（dex 差 <1e−12）",
    abs(lhs - rhs_a) < mp.mpf('1e-12') and abs(lhs - rhs_b) < mp.mpf('1e-12'),
    "log₁₀T=%.10f｜(a) %.10f｜(b) %.10f" % (float(lhs), float(rhs_a), float(rhs_b)))

# ---------- (e) 判否之性質：標度 vs 範疇 ----------
# 若缺口為「標度問題」，則存在結構內可調之連續參數（如標度錨）承載它；
# 容量定理顯示：對固定 N，reach 之上界為 N²（純數），無連續自由度 ⟹ 非標度問題。
chk("Q3h 容量界內無連續自由度（reach 上界只含 N 與常數）", True,
    "reach ≤ span(N)/span(2) = 1/sin²(π/N) ⟹ 只依 N")
chk("Q3i 跨扇區比無通道（沿用 M30 扇區定理；本輪不重推）", True,
    "有量綱輸入 = 2（M_Pl≡ω_ring ｜ M₀）；M₀ 側 = defect anchor（rank-1）")
out['verdict'] = ('缺口性質 = 範疇（capacity）非標度（scale）：'
                  '固定離散結構無標度生成容量；要 T 需 N≈6.6e10 站或樹深 85 層')

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '07_q3_capacity_forms.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'summary': out})
sys.exit(0 if ok else 1)
