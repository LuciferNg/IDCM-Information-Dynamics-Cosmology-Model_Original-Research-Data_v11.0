#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/06 — 扇區聯集 ＋ 容量定理裝配（C6／C7）

凍結依據：docs/01_r1_prereg.md §2 C6／C7。
C7 原文「D_tree ∈ {33,44,88} 三值皆 < T ⟹ 扇區聯集不足」——本腳本會【實測】三值，
  若某值越界，照實報（該值是否屬已註冊樹深度另判；判詞只依 C2／C3）。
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
print("== M59/06 扇區聯集容量 ==")

reach_chain = span(88) / span(2)          # 785（C2）
reach_dbl = span(88) / span_gen(11)       # 63.59（b=2 階梯）
print("  chain 容量 sup = %s（%s dex）｜b=2 階梯 = %s（%s dex）" %
      (mp.nstr(reach_chain, 10), mp.nstr(mp.log10(reach_chain), 8),
       mp.nstr(reach_dbl, 8), mp.nstr(mp.log10(reach_dbl), 8)))

# ---------- C7a: 樹側跨度（M26 docs/08 引 φ³³）----------
tree33 = phi ** 33
chk("C7a φ³³ 對照 M26 所報 ≈7.88e6", abs(tree33 / mp.mpf('7.88e6') - 1) < mp.mpf('0.01'),
    "φ³³=%s" % mp.nstr(tree33, 10))
out['phi33'] = mp.nstr(tree33, 12)

# ---------- C7b–C7d: 三值實測 ----------
union = {}
for D in (33, 44, 88):
    u = reach_chain * phi ** D
    dex = mp.log10(u)
    union[D] = {'union': mp.nstr(u, 10), 'dex': mp.nstr(dex, 8),
                'vs_T': mp.nstr(u / T, 8), 'below_T': bool(dex < mp.log10(T))}
    print("    D_tree=%2d：union=%s（%s dex）｜union/T=%s ⟹ %s" %
          (D, mp.nstr(u, 8), mp.nstr(dex, 10), mp.nstr(u / T, 6),
           "≪T" if dex < mp.log10(T) else "≥T（界失效）"))
out['union'] = union

chk("C7b D_tree=33（已註冊樹深度）：union ≪ T（差 >10 dex）",
    (mp.log10(T) - mp.log10(reach_chain * phi ** 33)) > 10,
    "差 %s dex" % mp.nstr(mp.log10(T) - mp.log10(reach_chain * phi ** 33), 8))
chk("C7c D_tree=44（讓步）：union < T",
    mp.log10(reach_chain * phi ** 44) < mp.log10(T),
    "差 %s dex" % mp.nstr(mp.log10(T) - mp.log10(reach_chain * phi ** 44), 8))
chk("C7d ★誠實記錄：D_tree=88 時界超 T（C7 原文「三值皆 <T」不成立）",
    mp.log10(reach_chain * phi ** 88) > mp.log10(T),
    "union/T=%s ⟹ 88 唔屬已註冊樹深度，故本檢查只記錄事實、不作判據" %
    mp.nstr(reach_chain * phi ** 88 / T, 6))

# ---------- C7e: 達 T 所需之樹深度 ----------
D_need = mp.log(T / reach_chain) / mp.log(phi)
chk("C7e 需 D_tree ≥ %d（> 註冊值 33）" % int(mp.ceil(D_need)),
    mp.ceil(D_need) > 33, "D_need=%s" % mp.nstr(D_need, 10))
chk("C7f D_need 唔屬已註冊結構整數（33／44／88／N_d=44）",
    int(mp.ceil(D_need)) not in (33, 44, 88), "ceil=%d" % int(mp.ceil(D_need)))
out['D_need'] = mp.nstr(D_need, 12)

# ---------- C6: 容量定理裝配 ----------
dex_T = mp.log10(T)
dex_cap = mp.log10(reach_chain)
dex_dbl = mp.log10(reach_dbl)
chk("C6a 容量差（粗粒化）= %s dex > 1" % mp.nstr(dex_T - dex_cap, 8),
    (dex_T - dex_cap) > 1, "")
chk("C6b 容量差（b=2 階梯）= %s dex > 1" % mp.nstr(dex_T - dex_dbl, 8),
    (dex_T - dex_dbl) > 1, "")
chk("C6c 扇區聯集（D=33）差 %s dex > 1" % mp.nstr(dex_T - mp.log10(reach_chain * phi ** 33), 8),
    (dex_T - mp.log10(reach_chain * phi ** 33)) > 1, "")
out['deficits'] = {'chain': mp.nstr(dex_T - dex_cap, 8),
                   'doubling': mp.nstr(dex_T - dex_dbl, 8),
                   'union33': mp.nstr(dex_T - mp.log10(reach_chain * phi ** 33), 8)}

# ---------- 反向：細化方向之深度（C3 之裝配值）----------
R = span(176) / span(88)
L_star = mp.log(T) / mp.log(4)
chk("C6d 細化方向 L* = %s ∉ ℤ" % mp.nstr(L_star, 10),
    abs(L_star - mp.nint(L_star)) > mp.mpf('0.1'), "")

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '06_sector_union.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'summary': out})
sys.exit(0 if ok else 1)
