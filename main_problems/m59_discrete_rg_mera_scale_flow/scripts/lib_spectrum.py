#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 lib_spectrum — 高精度譜／標度工具（mp.dps=60；無浮點判定）

定義與 docs/01_r1_prereg.md §1 D1–D7 一一對應。
本檔只提供量；判定一律在 scripts 內以 chk() 寫死門檻。
"""
import mpmath as mp

DPS = 60
mp.mp.dps = DPS


# ---------- D1 / D2 ----------
def gamma(n, N):
    """γ_n(N) ≡ 4 sin²(πn/N)  （= C_N 環 Laplacian 第 n 個特徵值，n=0..N−1）"""
    return 4 * mp.sin(mp.pi * n / N) ** 2


def span(N):
    """span(N) ≡ γ_max/γ_min over n=1..N−1（N 偶）≡ 1/sin²(π/N)"""
    return 1 / mp.sin(mp.pi / N) ** 2


def span_gen(N):
    """一般 N（含奇數）：span(N) ≡ max γ_n / min γ_n，n = 1..N−1（直接算，不用閉式）"""
    gs = [gamma(n, N) for n in range(1, N)]
    return max(gs) / min(gs)


# ---------- D7 目標 ----------
M_PL_GEV = mp.mpf('1.22089012821e19')      # 非約化 Planck 質量（GeV）
M0_GEV = mp.mpf('0.027900915')             # O38 / M8 校準值（MeV 27.900915）
MU = mp.mpf('2.2852928658622822e-21')      # μ = M₀/M_Pl（M8 docs/05）
N_IDCM = mp.mpf('7.884688115687542e60')    # τ/t_Pl（M30 docs/00；O254 E3a dev 0）
N_O38 = mp.mpf('1.8018823340071709e40')    # M₀/(ħω_ring)（M30 final_result）


def target_T():
    """T = M_Pl/M₀，三路（D7）"""
    return {
        'i_MPL_over_M0': M_PL_GEV / M0_GEV,
        'ii_inv_mu': 1 / MU,
        'iii_Nidcm_over_NO38': N_IDCM / N_O38,
    }


# ---------- 結構底 𝒮（C4；附來歷）----------
def structural_bases():
    """(name, value, provenance) — 凍結於 docs/01 §2 C4"""
    R = 4 * mp.cos(mp.pi / 176) ** 2
    phi = (1 + mp.sqrt(5)) / 2
    return [
        ('2', mp.mpf(2), 'doubling / b=2'),
        ('4', mp.mpf(4), 'B = γ_max'),
        ('8', mp.mpf(8), '88 = 8·11'),
        ('11', mp.mpf(11), '88 = 8·11'),
        ('22', mp.mpf(22), 'N/4'),
        ('44', mp.mpf(44), 'N_d'),
        ('88', mp.mpf(88), 'N（站數）'),
        ('176', mp.mpf(176), '2N（細化環）'),
        ('421', mp.mpf(421), 'O171 a²+b²=421'),
        ('45', mp.mpf(45), 'distinct γ 值數（N/2+1）'),
        ('46', mp.mpf(46), 's0（ℤ₄ 橋）'),
        ('7744', mp.mpf(7744), 'Π_{1..87}γ = 88²'),
        ('90', mp.mpf(90), 'Σγ'),
        ('8pi', 8 * mp.pi, 'Λ_eff 前因子'),
        ('pi', mp.pi, 'π'),
        ('sqrt2', mp.sqrt(2), '√2'),
        ('phi', phi, 'φ = 1.618…'),
        ('phi2', phi ** 2, 'φ²'),
        ('phi3', phi ** 3, 'φ³'),
        ('R', R, '4cos²(π/176)'),
        ('span88', span(88), 'span(88)'),
    ]


# ---------- check harness ----------
class Chk:
    def __init__(self):
        self.n = 0
        self.pass_ = 0
        self.fails = []
        self.rows = []

    def __call__(self, tag, ok, detail=""):
        self.n += 1
        if ok:
            self.pass_ += 1
        else:
            self.fails.append((tag, detail))
        self.rows.append({'tag': tag, 'ok': bool(ok), 'detail': detail})
        print(("  PASS " if ok else "  FAIL ") + tag + ("  " + detail if detail else ""))
        return ok

    def result(self):
        print(f"RESULT {self.pass_}/{self.n} PASS")
        for t, d in self.fails:
            print(f"  FAILED: {t} {d}")
        return self.pass_ == self.n


def save_json(path, obj):
    import json
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, default=str)
    print(f"[data] {path}")
