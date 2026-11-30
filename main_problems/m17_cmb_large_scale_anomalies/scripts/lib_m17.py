#!/usr/bin/python3
"""M17 共用庫 — 觀測與 null 必須走完全相同之管線（P4/docs/73 教訓）

★ healpy 實場 alm 慣例（2026-11-30 實測確立，見 docs/02 §附註）：
  map2alm(實場) 回 **1D packed**、size=(lmax+1)(lmax+2)/2，索引為 **m-major**
  （(0,0),(1,0),…,(lmax,0),(1,1),(2,1),…），既非 l(l+1)/2+m 亦非 l²+l+m。
  正確反查用 `hp.Alm.getlm`。本庫一次建 idx 表，之後所有 (ℓ,m) 存取皆經此表。
  （此坑令首版 κ₃ 全錯；以「純 Y_20 之 ∫f³ = 0.18」解析值作判別。）

單位: T = μK；C_ℓ = μK²（已除 beam×pixel window）。
"""
import numpy as np
import healpy as hp

LMAX = 150
NSIDE = 256
KAPPA3_ELLS = [6, 10, 12, 16, 18, 20, 22, 24, 26]
ZERO_BAND = [2, 3, 4, 5, 7, 8, 9, 11, 13, 14, 17, 19, 23, 29]

_W3J_CACHE = {}


def load_maps(rec_data):
    d = np.load(rec_data / "01_maps_256.npz")
    return d["T_uk"], d["mask"], float(d["f_sky"]), d["beam"], int(d["lmax"]), int(d["nside"])


def deconv_factor(beam, nside, lmax):
    """beam_window × pixel window（與 anafast(beam_window=bl, pixwin=True) 同口徑）"""
    pw = hp.pixwin(nside, lmax=lmax)
    bl = np.asarray(beam, dtype=np.float64)[:lmax + 1].copy()
    bl[0] = 1.0 if bl[0] == 0 else bl[0]
    bl[1] = 1.0 if bl[1] == 0 else bl[1]
    return bl * pw[:lmax + 1]


def packed_index(lmax):
    """idx[l, m] = 1D packed 陣列中 (l,m)（m>=0）之索引；m>l 者為 -1"""
    idx = np.full((lmax + 1, lmax + 1), -1, dtype=np.int64)
    l, m = hp.Alm.getlm(lmax, np.arange(hp.Alm.getsize(lmax)))
    for li, mi, i in zip(l, m, np.arange(l.size)):
        if mi >= 0:
            idx[li, mi] = i
    return idx


def aget(alm, idx, l, m):
    """取 a_{lm}（實場：a_{l,-m} = (-1)^m conj(a_{lm})）"""
    if m >= 0:
        return alm[idx[l, m]]
    return ((-1) ** (-m)) * np.conj(alm[idx[l, -m]])


def _w3j(j1, j2, j3, m1, m2, m3):
    key = (j1, j2, j3, m1, m2, m3)
    v = _W3J_CACHE.get(key)
    if v is None:
        from sympy.physics.wigner import wigner_3j
        v = float(wigner_3j(int(j1), int(j2), int(j3), int(m1), int(m2), int(m3)))
        _W3J_CACHE[key] = v
    return v


def cb_norm(l):
    """C_ℓ = sqrt((2ℓ+1)^3/4π)·(ℓℓℓ|000)"""
    return float(np.sqrt((2 * l + 1) ** 3 / (4 * np.pi)) * _w3j(l, l, l, 0, 0, 0))


def masked_alm(T, mask, beam, lmax=LMAX, nside=NSIDE):
    """遮罩後 alm（deconvolved beam×pixwin），回 (1D packed alm, mask@nside)

    ★ 輸入地圖必須為 **RING**（healpy map2alm 一律按 RING 解讀；
      餵 NESTED 會靜默得到「打亂圖」之譜 —— 低 ℓ 功率塌陷，2026-11-30 實測踩過）。
    """
    m = hp.ud_grade(T, nside, order_in="RING", order_out="RING") if T.size != 12 * nside ** 2 else T
    k = hp.ud_grade(mask, nside, order_in="RING", order_out="RING", power=-2) \
        if mask.size != 12 * nside ** 2 else mask
    k = np.clip(k, 0.0, 1.0)
    alm = hp.map2alm(m * k, lmax=lmax, use_pixel_weights=True)
    f = deconv_factor(beam, nside, lmax)
    return hp.almxfl(alm, 1.0 / f), k


def cls_from_alm(alm):
    return hp.alm2cl(alm)


def ell_weights(l1, l2):
    return np.array([2 * l + 1 for l in range(l1, l2 + 1)], dtype=np.float64)


# ---------- 通道 1: f（ℓ=2..5 功率分數）----------
def stat_f(cl):
    num = float(np.sum(ell_weights(2, 5) * cl[2:6]))
    den = float(np.sum(ell_weights(2, 27) * cl[2:28]))
    return num / den, num, den


# ---------- 通道 2: κ₃(ℓ) ----------
def kappa3(alm, idx, l):
    """κ₃(ℓ) = I₃ / I₁^{3/2}，I₃ = Σ_{m1+m2+m3=0} (ℓℓℓ|m1m2m3) a a a"""
    I1 = float(abs(aget(alm, idx, l, 0)) ** 2 +
               2 * sum(abs(alm[idx[l, m]]) ** 2 for m in range(1, l + 1)))
    I3 = 0j
    for m1 in range(-l, l + 1):
        a1 = aget(alm, idx, l, m1)
        for m2 in range(-l, l + 1):
            m3 = -m1 - m2
            if abs(m3) > l:
                continue
            I3 += _w3j(l, l, l, m1, m2, m3) * a1 * aget(alm, idx, l, m2) * aget(alm, idx, l, m3)
    return float(np.real(I3)) / I1 ** 1.5, I1, float(np.real(I3))


def single_l_map(alm, idx, l, lmax=LMAX, nside=NSIDE):
    """由 packed alm 抽單 ℓ 造圖（map 空間互核 / 形狀類統計）"""
    a1 = np.zeros_like(alm)
    a1[idx[l, 0:l + 1]] = alm[idx[l, 0:l + 1]]
    return hp.alm2map(a1, nside=nside, lmax=lmax, verbose=False)


# ---------- 通道 3: 零位帶（逐 ℓ 功率分數）----------
def stat_zero_band(cl, l, lmax=LMAX):
    """ℓ 之功率分數 = (2ℓ+1)C_ℓ / Σ_{2..lmax}(2ℓ+1)C_ℓ"""
    den = float(np.sum(ell_weights(2, lmax) * cl[2:lmax + 1]))
    return float((2 * l + 1) * cl[l] / den)


# ---------- 觀測基線量 ----------
def dl(cl, l):
    return l * (l + 1) * cl[l] / (2 * np.pi)


def _legendre(l, x):
    return float(np.polynomial.legendre.Legendre.basis(l)(x))


def ctheta_curve(cl, thetas_deg, lmin=2, lmax=LMAX):
    ls = np.arange(lmin, lmax + 1)
    c = np.array([cl[l] for l in ls])
    x = np.cos(np.deg2rad(np.asarray(thetas_deg)))
    p = np.array([np.polynomial.legendre.Legendre.basis(int(l))(x) for l in ls])
    return np.sum((2 * ls + 1)[:, None] * c[:, None] * p, axis=0) / (4 * np.pi)


def stat_s_half(cl, lmax=LMAX):
    """S_{1/2} = ∫_{-1}^{0.5}[C(θ)]² dcosθ / ∫_{-1}^{1}[C(θ)]² dcosθ"""
    x = np.linspace(-1.0, 1.0, 20001)
    ls = np.arange(2, lmax + 1)
    c = np.array([cl[l] for l in ls])
    p = np.array([np.polynomial.legendre.Legendre.basis(int(l))(x) for l in ls])
    cth = np.sum((2 * ls + 1)[:, None] * c[:, None] * p, axis=0) / (4 * np.pi)
    num = np.trapezoid(cth[x <= 0.5] ** 2, x[x <= 0.5])
    den = np.trapezoid(cth ** 2, x)
    return float(num / den)


def stat_r27(cl):
    """R^27（本記錄定義）= Σ_{odd ℓ=3..27}(2ℓ+1)C_ℓ / Σ_{even ℓ=2..26}(2ℓ+1)C_ℓ"""
    odd = float(np.sum(np.array([2 * l + 1 for l in range(3, 28, 2)]) *
                       np.array([cl[l] for l in range(3, 28, 2)])))
    even = float(np.sum(np.array([2 * l + 1 for l in range(2, 27, 2)]) *
                        np.array([cl[l] for l in range(2, 27, 2)])))
    return odd / even


def stat_sigma16(T_uk, mask, nside=NSIDE):
    """σ²_16 = 圖降至 nside16 之方差（μK²）；回 (全域, 北半球)

    ★ 全部按 RING（'16' 指 nside 16，非角度；見 P4/docs/33 §二）。
    """
    t16 = hp.ud_grade(T_uk, 16, order_in="RING", order_out="RING")
    m16 = hp.ud_grade(mask, 16, order_in="RING", order_out="RING", power=-2)
    w = np.clip(m16, 0.0, 1.0)
    sel = w > 0.5
    var_all = float(np.average((t16[sel] - np.average(t16[sel], weights=w[sel])) ** 2,
                               weights=w[sel]))
    th, _ = hp.pix2ang(16, np.arange(t16.size))
    north = sel & (th < np.pi / 2)
    var_n = float(np.average((t16[north] - np.average(t16[north], weights=w[north])) ** 2,
                             weights=w[north]))
    return var_all, var_n


def preferred_axis(alm, idx, l, lmax=LMAX, nside=NSIDE):
    """ℓ 多極之「極大值方向」代理軸（本記錄定義；非 Planck multipole-vector 估計量）"""
    fmap = single_l_map(alm, idx, l, lmax=lmax, nside=nside)
    ipix = int(np.argmax(fmap))
    return np.array(hp.pix2vec(nside, ipix))


def quad_oct_angle(alm, idx, lmax=LMAX, nside=NSIDE):
    n2 = preferred_axis(alm, idx, 2, lmax=lmax, nside=nside)
    n3 = preferred_axis(alm, idx, 3, lmax=lmax, nside=nside)
    return float(np.rad2deg(np.arccos(float(np.clip(np.dot(n2, n3), -1, 1)))))


# ---------- 向量化版（MC null 用；與上列逐條同定義，04 內有 obs 對照檢查）----------
def build_kappa_tables(idx, ells):
    """每個 ℓ 之 (m1,m2,m3,3j) 表，3j 只算一次 ⟹ null 迴圈內只做 numpy 乘加"""
    tabs = {}
    for l in ells:
        rows = []
        for m1 in range(-l, l + 1):
            for m2 in range(-l, l + 1):
                m3 = -m1 - m2
                if abs(m3) > l:
                    continue
                rows.append((m1, m2, m3, _w3j(l, l, l, m1, m2, m3)))
        arr = np.array(rows, dtype=np.float64)
        arr[:, 0:3] = arr[:, 0:3].astype(np.int64)
        tabs[int(l)] = arr
    return tabs


def kappa3_fast(alm, idx, l, tab):
    l = int(l)
    a = np.empty(2 * l + 1, dtype=complex)
    for m in range(-l, l + 1):
        a[m + l] = aget(alm, idx, l, m)
    I1 = float(np.sum(np.abs(a) ** 2))
    m1 = tab[:, 0].astype(int) + l
    m2 = tab[:, 1].astype(int) + l
    m3 = tab[:, 2].astype(int) + l
    acc = np.sum(tab[:, 3] * (a[m1] * a[m2] * a[m3]))
    I3 = float(np.real(acc))
    return I3 / I1 ** 1.5, I1, I3


def build_shalf_matrix(lmax=LMAX, nx=20001):
    """S_{1/2} 之 Legendre 矩陣（x 網格 × ℓ），避免每實現重算 basis"""
    x = np.linspace(-1.0, 1.0, nx)
    ls = np.arange(2, lmax + 1)
    P = np.array([np.polynomial.legendre.Legendre.basis(int(l))(x) for l in ls])
    return x, ls, P


def stat_s_half_fast(cl, mat, lmax=LMAX):
    x, ls, P = mat
    c = np.array([cl[l] for l in ls])
    w = 2 * ls + 1
    cth = (w * c) @ P / (4 * np.pi)
    m = x <= 0.5
    return float(np.trapezoid(cth[m] ** 2, x[m]) / np.trapezoid(cth ** 2, x))

