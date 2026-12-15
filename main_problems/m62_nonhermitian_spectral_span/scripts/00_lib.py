"""M62 共用精確機具庫（零副作用；只 import）。數字前綴檔案用 importlib 載入。

凍結依據：docs/01_prereg.md（§0 定義、§2 族、§8 勘誤 C1-C6）。
"""
import numpy as np
import mpmath as mp

mp.mp.dps = 60

# ── 凍結常數（M59 上游，勿重算） ──────────────────────────────
T = mp.mpf('4.375806772681111e20')
LOG10T = mp.log10(T)
TOL = mp.mpf('1e-3')
N_NEED = mp.mpf('6.571718328e10')
HERM_CEIL = mp.mpf('17269.2226')
SPAN88 = mp.mpf('784.9646644424')

PI = mp.pi


def G_pool():
    """§2 凍結 𝒢：15 個結構無量綱耦合 g = tanh(gamma)。回 [(name, mpf)]。"""
    items = [
        ("sin(pi/88)", mp.sin(PI / 88)),
        ("sin(pi/44)", mp.sin(PI / 44)),
        ("cos(pi/88)", mp.cos(PI / 88)),
        ("sin^2(pi/88)", mp.sin(PI / 88) ** 2),
        ("1/88", mp.mpf(1) / 88),
        ("1/44", mp.mpf(1) / 44),
        ("1/90", mp.mpf(1) / 90),
        ("1/3", mp.mpf(1) / 3),
        ("1/4", mp.mpf(1) / 4),
        ("1/2", mp.mpf(1) / 2),
        ("3/19", mp.mpf(3) / 19),
        ("16/41", mp.mpf(16) / 41),
        ("41/60", mp.mpf(41) / 60),
        ("1/sqrt88", 1 / mp.sqrt(88)),
        ("1/sqrt44", 1 / mp.sqrt(44)),
    ]
    assert len(items) == 15
    for _, g in items:
        assert 0 < g < 1
    return items


NSET_F1 = [88, 176, 421, 840, 8100]
NSET_F2 = [88, 176, 421, 840, 8100]
NSET_F3 = [88, 176, 840]
NSET_F4 = [88, 176, 840]


def gamma_of(g):
    """g = tanh(gamma) ⟹ gamma = atanh(g)；t_R = e^gamma, t_L = e^-gamma。"""
    return mp.atanh(mp.mpf(g))


def tR_tL(g):
    gam = gamma_of(g)
    return mp.e**(+gam), mp.e**(-gam)


# ── 族之矩陣（F1/F2 稠密，用於 N<=840 交叉核；N=8100 用閉式） ──
def hn_matrix(N, g, pbc=True):
    """Hatano-Nelson：H[n,(n+1)%N]=t_R（超對角），H[n,(n-1)%N]=t_L（次對角）。"""
    tR, tL = tR_tL(g)
    H = np.zeros((N, N), dtype=complex)
    for n in range(N):
        m = n + 1
        if m < N:
            H[n, m] = complex(tR)
        else:
            if pbc:
                H[n, 0] = complex(tR)
        m = n - 1
        if m >= 0:
            H[n, m] = complex(tL)
        else:
            if pbc:
                H[n, N - 1] = complex(tL)
    return H


def hn_pbc_fft(N, g):
    """circulant ⟹ 特徵值 = FFT(第一列)。O(N log N)，用於 N=8100。"""
    tR, tL = tR_tL(g)
    c = np.zeros(N, dtype=complex)
    c[1] = complex(tL)
    c[N - 1] = complex(tR)
    return np.fft.fft(c)


def hn_pbc_closed(N, g):
    """閉式：E(theta_k) = 2 cos cosh g + 2i sin sinh g，theta_k = 2 pi k / N。"""
    gam = float(gamma_of(g))
    th = 2 * np.pi * np.arange(N) / N
    return 2 * np.cos(th) * np.cosh(gam) + 2j * np.sin(th) * np.sinh(gam)


def hn_obc_closed(N, g):
    """OBC 精確譜：E_k = 2 sqrt(t_R t_L) cos(k pi/(N+1)) = 2 cos(...)，實數。"""
    k = np.arange(1, N + 1)
    return 2 * np.cos(k * np.pi / (N + 1)).astype(complex)


def herm_tridiag(N):
    """S H S^-1 = T 之正確像：純鄰接 tridiagonal（off-diag 1，對角 0）。
    ⛔ 唔可以加 np.eye(N) 對角：1+2cos(kπ/(N+1)) 會在某些 N 出現假零特徵值。"""
    T = np.zeros((N, N))
    i = np.arange(N - 1)
    T[i, i + 1] = 1.0
    T[i + 1, i] = 1.0
    return T


def pt_matrix(N, g):
    """F3：PT 二聚鏈 H = sum(|n+1><n|+h.c.) + i g sum (-1)^n |n><n|（OBC，t=1）。"""
    H = np.zeros((N, N), dtype=complex)
    for n in range(N - 1):
        H[n, n + 1] = 1.0
        H[n + 1, n] = 1.0
    for n in range(N):
        H[n, n] = 1j * float(g) * (1 if n % 2 == 0 else -1)
    return H


def ssh_matrix(N, g):
    """F4：非互易 SSH（N 偶）。胞內 t1=1；胞間 t2(1+g) 右跳、t2(1-g) 左跳，t2=1。"""
    assert N % 2 == 0
    H = np.zeros((N, N), dtype=complex)
    for n in range(N):
        # 胞內：2k <-> 2k+1 ，t1 = 1（對稱）
        if n % 2 == 0 and n + 1 < N:
            H[n, n + 1] = 1.0
            H[n + 1, n] = 1.0
        # 胞間：2k+1 -> 2k+2 為「右跳」t2(1+g)；2k+2 -> 2k+1 為「左跳」t2(1-g)
        if n % 2 == 1 and n + 1 < N:
            H[n + 1, n] = 1.0 + float(g)
            H[n, n + 1] = 1.0 - float(g)
    return H


def nested_eigs(d, r):
    """F5（厄米控制族）：H_{j+1}=[[H_j, r^-j I],[H_j 對角]] ⟹ 譜 = 所有帶號和。
    回 (max|lam|, min|lam|)，精確 mpmath（d<=24）。"""
    r = mp.mpf(r)
    vals = [mp.mpf(1), mp.mpf(-1)]      # H_0 = [[0,1],[1,0]] 之譜
    for j in range(1, d + 1):
        c = r**(-j)
        vals = [v + s * c for v in vals for s in (1, -1)]
    absv = [abs(v) for v in vals if v != 0]
    return max(absv), min(absv)


# ── 三種 reach（§0 凍結定義） ─────────────────────────────────
def reaches_from_eigs(ev, zero_tol_rel=1e-10):
    """ev: 特徵值陣列。回 dict(R_lam, R_re, dimker, zero_protected_flag)。"""
    ev = np.asarray(ev, dtype=complex)
    a = np.abs(ev)
    rmax = a.max()
    if rmax == 0:
        return dict(R_lam=None, R_re=None, dimker=len(ev), note="all-zero")
    nz = a[a > zero_tol_rel * rmax]
    dimker = int((a <= zero_tol_rel * rmax).sum())
    R_lam = float(nz.max() / nz.min()) if nz.size else None
    re = ev.real
    R_re = float((re.max() - re.min()) / rmax)
    return dict(R_lam=R_lam, R_re=R_re, dimker=dimker, rmax=float(rmax),
                rmin_nz=float(nz.min()) if nz.size else None)


def sigma_ratio(H):
    sv = np.linalg.svd(H, compute_uv=False)
    return float(sv[0] / sv[-1]), float(sv[0]), float(sv[-1])


def kappa_V(H):
    w, V = np.linalg.eig(H)
    return float(np.linalg.cond(V))


def numerical_abscissa(H):
    """alpha(H) = lam_max((H+H^dag)/2) —— 精確（厄米）。"""
    return float(np.linalg.eigvalsh((H + H.conj().T) / 2).max())


def kreiss_grid(H, amax=None, na=40, nb=400):
    """K(H) = sup_{Re z>0} Re(z) ||(z-H)^-1||  之網格近似（明示為近似）。"""
    n = H.shape[0]
    I = np.eye(n)
    if amax is None:
        amax = max(1.0, float(np.abs(H).sum(axis=1).max()))
    best = 0.0
    for a in np.linspace(1e-4, amax, na):
        for b in np.linspace(-amax, amax, nb):
            z = a + 1j * b
            try:
                s = np.linalg.svd(z * I - H, compute_uv=False)[-1]
            except np.linalg.LinAlgError:
                continue
            if s <= 0:
                continue
            val = a / s
            if val > best:
                best = val
    return best


# ── check 機具（只數 [PASS]/[FAIL]） ──────────────────────────
class Ck:
    def __init__(self, tag):
        self.tag = tag
        self.p = 0
        self.f = 0
        self.rows = []

    def __call__(self, name, cond, detail=""):
        ok = bool(cond)
        if ok:
            self.p += 1
        else:
            self.f += 1
        self.rows.append((("PASS" if ok else "FAIL"), name, str(detail)))
        print(("[PASS] " if ok else "[FAIL] ") + name + (("  " + str(detail)) if detail != "" else ""))
        return ok

    def summary(self):
        tot = self.p + self.f
        print(f"SUMMARY {self.tag}: PASS={self.p} FAIL={self.f} TOTAL={tot}")
        return dict(pass_=self.p, fail=self.f, total=tot, rows=self.rows)


def relerr(x, y):
    x = mp.mpf(x); y = mp.mpf(y)
    return abs(x - y) / abs(y)
