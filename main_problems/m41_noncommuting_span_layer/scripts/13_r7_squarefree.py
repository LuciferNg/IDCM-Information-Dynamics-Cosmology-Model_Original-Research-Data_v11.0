#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/13 — R7 定理化：F1b 之譜【精確全異】由 charpoly mod p 判死「隱藏對稱」

問題：F1b（D_orb K D_orb）之 6 對相對隙 ≤ 1e−11（最小 2.67e−18），
      docs/08 已定位為「宇稱對、同局部化、非小高度代數、扇區非等譜」，機制未定理化。

本輪判準（精確，非容差）：
    charpoly χ_M ∈ ℚ(φ)[x] 有重根 ⟺ disc(χ_M) = 0
    disc ≡ 0 (mod p) 為必要條件（monic ⟹ disc = ±Res(χ, χ')）
 ⟹ gcd(χ mod p, χ' mod p) = 1 ⟹ disc ≢ 0 mod p ⟹ disc ≠ 0 ⟹ 譜精確全異（88 個相異代數數）
 ⟹ 譜簡單 ⟹ Comm(M) = ℚ(φ)[M] ⟹ 任何交換對稱皆為 M 之多項式 ⟹ 無隱藏置換對稱
 ⟹ 「近退化」唔可能係對稱強迫（群論） ⟹ R7 由「機制未定理化」收窄為「代數近距」

對照：F1a（D_v2 K D_v2）之 gcd 次數 > 0 ⟹ 精確重根存在（與 scripts/07 之 42 相異一致）

檢定（全精確整數／mod p，無浮點判死）：
 C1 charpoly 實作自檢：3×3 已知 ＋ Newton 冪和 p_k = tr(M^k) mod p（k ≤ 6）
 C2 F1b：gcd(χ, χ') = 1（三個質數）⟹ 譜精確全異
 C3 F1a（對照）：gcd 次數 > 0（三個質數一致）
 C4 Aut(M) 精確枚舉（176 個 D₈₈ 元素，ℤ[φ] 整數對運算）：F1b 只有 {id, R₀}
 C5 R₀ 交換精確 ＋ 譜簡單 ⟹ Comm(M) = ℚ(φ)[M]（維 88，全純量之外無對合）
輸出：data/13_r7_squarefree.json、logs/13.txt
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib_cands as C  # noqa: E402

DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG = []
CHECKS = []


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    say(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


N = C.N


# ---------------- mod p 場運算 ----------------
def inv(a, p):
    return pow(a % p, p - 2, p)


def is_prime(n):
    if n < 2:
        return False
    for q in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % q == 0:
            return n == q
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def sqrt_mod(a, p):
    a %= p
    if a == 0:
        return 0
    if pow(a, (p - 1) // 2, p) != 1:
        return None
    if p % 4 == 3:
        return pow(a, (p + 1) // 4, p)
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1:
        z += 1
    m, c, t, r = s, pow(z, q, p), pow(a, q, p), pow(a, (q + 1) // 2, p)
    while t != 1:
        i, t2 = 0, t
        while t2 != 1:
            t2 = t2 * t2 % p
            i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m, c = i, b * b % p
        t = t * c % p
        r = r * b % p
    return r


def charpoly_hessenberg(A0, p):
    """上 Hessenberg 化 ＋ 遞推；回傳 monic charpoly（low->high 係數）。"""
    n = len(A0)
    A = [[x % p for x in row] for row in A0]
    for m in range(1, n - 1):
        piv = None
        for i in range(m, n):
            if A[i][m - 1]:
                piv = i
                break
        if piv is None:
            continue
        if piv != m:
            A[m], A[piv] = A[piv], A[m]
            for r in range(n):
                A[r][m], A[r][piv] = A[r][piv], A[r][m]
        im = inv(A[m][m - 1], p)
        for i in range(m + 1, n):
            if A[i][m - 1]:
                t = A[i][m - 1] * im % p
                Ai, Am = A[i], A[m]
                for c in range(n):
                    Ai[c] = (Ai[c] - t * Am[c]) % p
                for r in range(n):
                    A[r][m] = (A[r][m] + t * A[r][i]) % p
    polys = [[1]]
    for k in range(1, n + 1):
        prev = polys[k - 1]
        cur = [0] * (len(prev) + 1)
        for d, c in enumerate(prev):
            cur[d] = (cur[d] - A[k - 1][k - 1] * c) % p
            cur[d + 1] = (cur[d + 1] + c) % p
        prod = 1
        for i in range(1, k):
            prod = prod * A[k - i][k - i - 1] % p
            if prod:
                h = A[k - i - 1][k - 1] * prod % p
                if h:
                    for d, c in enumerate(polys[k - i - 1]):
                        cur[d] = (cur[d] - h * c) % p
        polys.append([c % p for c in cur])
    return polys[n]


def poly_trim(f, p):
    f = [c % p for c in f]
    while len(f) > 1 and f[-1] == 0:
        f.pop()
    return f


def poly_divmod(f, g, p):
    f = f[:]
    g = poly_trim(g, p)
    ig = inv(g[-1], p)
    q = [0] * max(1, len(f) - len(g) + 1)
    while len(f) >= len(g):
        d = len(f) - len(g)
        c = f[-1] * ig % p
        q[d] = c
        if c:
            for i, gc in enumerate(g):
                f[d + i] = (f[d + i] - c * gc) % p
        f = poly_trim(f, p)
        if len(f) == 1 and f[0] == 0:
            break
    return q, poly_trim(f, p)


def poly_gcd(f, g, p):
    f, g = poly_trim(f, p), poly_trim(g, p)
    while not (len(g) == 1 and g[0] == 0):
        _, r = poly_divmod(f, g, p)
        f, g = g, r
    return f


def deriv(f, p):
    if len(f) <= 1:
        return [0]
    return poly_trim([(i * f[i]) % p for i in range(1, len(f))], p)


# ---------------- ℤ[φ] 精確（整數對 a+bφ） ----------------
PHI_PAIRS = {}          # φ^k = F_k φ + F_{k-1}


def phi_pow_pair(k):
    if k in PHI_PAIRS:
        return PHI_PAIRS[k]
    a, b = 0, 1          # φ^0 = 1 = 0 + 1·φ? no: φ^0=1 ⟹ (1,0)
    a, b = 1, 0
    cur = (1, 0)
    for _ in range(k):
        # (a+bφ)·φ = aφ + bφ² = b + (a+b)φ
        cur = (cur[1], cur[0] + cur[1])
    PHI_PAIRS[k] = cur
    return cur


def pair_mul(x, y):
    a, b = x
    c, d = y
    return (a * c + b * d, a * d + b * c + b * d)   # φ² = φ + 1


def build_exact(grading):
    """M_ij = φ^{a_i} K_ij φ^{a_j} ∈ ℤ[φ]（整數對）。"""
    a = C.GRADINGS[grading]
    K = C.GEN["K"]
    M = [[(0, 0)] * N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            kij = int(K[i, j])
            if kij:
                p = pair_mul(phi_pow_pair(int(a[i])), phi_pow_pair(int(a[j])))
                M[i][j] = (kij * p[0], kij * p[1])
    return M


def build_mod(grading, phi, p):
    a = C.GRADINGS[grading]
    d = [pow(phi, int(x), p) for x in a]
    K = C.GEN["K"]
    return [[d[i] * int(K[i, j]) % p * d[j] % p for j in range(N)] for i in range(N)]


say("=" * 100)
say("M41 scripts/13 — R7 定理化：charpoly mod p 判『譜精確全異』")
say("=" * 100)

# ---------------- 質數選擇 ----------------
primes = []
q = 10 ** 9
while len(primes) < 3 and q < 10 ** 9 + 5000:
    if q % 5 in (1, 4) and is_prime(q):
        primes.append(q)
    q += 1
say(f"\n[選] 質數（p ≡ ±1 mod 5 ⟹ 5 為平方餘 ⟹ φ ∈ GF(p)）：{primes}")

# ---------------- C1 charpoly 自檢 ----------------
say("\n[C1] charpoly 實作自檢")
p0 = primes[0]
A3 = [[1, 2, 0], [3, 4, 5], [0, 6, 7]]
f3 = charpoly_hessenberg(A3, p0)
ref3 = np.poly(np.array(A3, float))
hi3 = list(reversed(f3))                      # high->low，同 numpy.poly 慣例
ok3 = all(abs((hi3[i] % p0) - (int(round(ref3[i])) % p0)) < 1e-6 for i in range(len(hi3)))
say(f"     3×3: χ(low->high) = {f3}（numpy high->low {[round(float(x), 6) for x in ref3]}）")
chk("C1a", ok3 and len(f3) == 4, f"3×3 charpoly 逐係數核對 numpy ＝ {ok3}")

# Newton 冪和自檢（F1b, p0）：p_k = tr(M^k) 必須滿足 χ 之 Newton 恆等式
phi0 = (1 + sqrt_mod(5, p0)) * inv(2, p0) % p0
assert (phi0 * phi0 - phi0 - 1) % p0 == 0
Mmod = build_mod("orb", phi0, p0)
f88 = charpoly_hessenberg(Mmod, p0)
n = len(f88) - 1
monic = [c % p0 for c in f88]              # low->high, monic：monic[j] = [x^j] χ
coef = monic                                # coef[j] 即 x^j 之係數


def matmul(A, B, p):
    n = len(A)
    out = [[0] * n for _ in range(n)]
    for i in range(n):
        Ai, Oi = A[i], out[i]
        for k in range(n):
            a = Ai[k]
            if a:
                Bk = B[k]
                for j in range(n):
                    Oi[j] = (Oi[j] + a * Bk[j]) % p
    return out


def trace(A, p):
    return sum(A[i][i] for i in range(len(A))) % p


P = [[1 if i == j else 0 for j in range(N)] for i in range(N)]
newton_ok = True
pows = {}
for k in range(1, 7):
    P = matmul(Mmod, P, p0)
    pk = trace(P, p0)
    pows[k] = pk
    # Newton: p_k + c_{n-1}p_{k-1} + ... + c_{n-k+1}p_1 + k·c_{n-k} = 0
    s = pk
    for t in range(1, k):
        s = (s + coef[n - t] * pows[k - t]) % p0
    s = (s + k * coef[n - k]) % p0
    newton_ok &= (s == 0)
say(f"     Newton: tr(M^k) k=1..6 vs χ 係數 ⟹ {'一致' if newton_ok else '不一致'}")
chk("C1b", newton_ok, "Newton 冪和恆等式 k=1..6 全部成立（charpoly 與矩陣互相印證）")

# ---------------- C2 / C3 squarefree ----------------
say("\n[C2] F1b（orb）／[C3] F1a（v2）：gcd(χ, χ') 次數（三個質數）")
res = {}
for g in ("orb", "v2"):
    res[g] = []
    for p in primes:
        s5 = sqrt_mod(5, p)
        phi = (1 + s5) * inv(2, p) % p
        Mm = build_mod(g, phi, p)
        f = charpoly_hessenberg(Mm, p)
        gg = poly_gcd(f, deriv(f, p), p)
        d = len(gg) - 1
        res[g].append({"p": p, "deg": d})
        say(f"     [{g}] p={p}: deg χ = {len(f)-1}｜deg gcd(χ,χ') = {d}｜重根 = {d > 0}")
chk("C2", all(r["deg"] == 0 for r in res["orb"]),
    f"F1b：三個質數皆 deg gcd = 0 ⟹ disc ≢ 0 (mod p) ⟹ disc ≠ 0 ⟹ 譜【精確全異】"
    f"（88 個相異代數數；{res['orb']}）")
chk("C3", all(r["deg"] > 0 for r in res["v2"]),
    f"F1a（對照）：三個質數皆 deg gcd > 0 ⟹ 精確重根（與 scripts/07 之 42/47 相異一致；{res['v2']}）")

# ---------------- C4 Aut(M) 精確枚舉 ----------------
say("\n[C4] Aut(M) 精確枚舉（ℤ[φ]，176 個 D₈₈ 元素）")
Mx = build_exact("orb")


def is_sym(perm):
    for i in range(N):
        pi = perm[i]
        for j in range(N):
            if Mx[pi][perm[j]] != Mx[i][j]:
                return False
    return True


syms = []
for c in range(N):
    tr = [(i + c) % N for i in range(N)]
    rf = [(c - i) % N for i in range(N)]
    if is_sym(tr):
        syms.append(("T", c))
    if is_sym(rf):
        syms.append(("R", c))
say(f"     |Aut(M)| = {len(syms)}：{syms}")
chk("C4", sorted(syms) == sorted([("T", 0), ("R", 0)]),
    f"F1b 之加權圖自同構群 = {{id, R₀: i↦−i}} ≅ ℤ₂（精確 ℤ[φ] 比對，非浮點）；"
    f"共 {len(syms)} 個 ⟹ 無隱藏置換對稱")

# ---------------- C5 R₀ 交換 ＋ 譜簡單 ⟹ Comm = ℚ(φ)[M] ----------------
say("\n[C5] R₀ 之交換性（精確）與 Comm(M) 之推論")
ok_comm = all(Mx[(-i) % N][(-j) % N] == Mx[i][j] for i in range(N) for j in range(N))
chk("C5", ok_comm,
    "D_orb R₀ = R₀ D_orb 且 K R₀ = R₀ K ⟹ [M, R₀] = 0 精確（ℤ[φ]）；"
    "配合 C2 之譜簡單 ⟹ Comm(M) = ℚ(φ)[M] ⟹ 任何交換對稱皆為 M 之多項式 ⟹ 無新對稱")

npass = sum(1 for c in CHECKS if c["pass"])
say("\n" + "=" * 100)
say("判：R7 由「已定位、機制未定理化」收窄為【代數近距，非對稱強迫】：")
say("     F1b 之譜精確全異（squarefree charpoly，三質數）⟹ 近隙 2.67e−18 唔係隱藏對稱／精確簡併；")
say("     Aut(M) = ℤ₂ 精確 ⟹ 群論路線封；剩餘只係『權重模式之算術近距』，對判詞零影響。")
say(f"RESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "13_r7_squarefree.py", "primes": primes, "gcd_deg": res,
           "newton_power_sums": pows, "aut_order": len(syms), "aut": syms,
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "13_r7_squarefree.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "13.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/13_r7_squarefree.json｜logs/13.txt")
sys.exit(0 if npass == len(CHECKS) else 1)