import mpmath as mp
mp.mp.dps = 40


def f(nu1, nu2, nu3, eps):
    S = nu1 + nu2 + nu3
    D2 = 2 - eps
    num = mp.gamma(D2 - nu1) * mp.gamma(D2 - nu2) * mp.gamma(D2 - nu3) * mp.gamma(S - (4 - 2 * eps))
    den = mp.gamma(nu1) * mp.gamma(nu2) * mp.gamma(nu3) * mp.gamma(3 * D2 - S)
    return num / den


for tup in [(1, 1, 1), (1, 2, 1), (1, 1, 3), (1, 1, 4)]:
    e1 = mp.mpf(2) ** -20
    e2 = mp.mpf(2) ** -21
    c2a = e1 ** 2 * f(*tup, e1)
    c2b = e2 ** 2 * f(*tup, e2)
    c2 = 2 * c2b - c2a
    h1 = e1 * (f(*tup, e1) - c2 / e1 ** 2)
    h2 = e2 * (f(*tup, e2) - c2 / e2 ** 2)
    c1 = 2 * h2 - h1
    g1 = (h1 - c1) / e1
    g2 = (h2 - c1) / e2
    c0 = 2 * g2 - g1
    print(tup, "c2=", mp.nstr(c2, 10), "c1=", mp.nstr(c1, 12), "c0=", mp.nstr(c0, 15))

print("M53 candidate:", mp.nstr(-mp.mpf(9) / 2 - mp.euler ** 2 + mp.pi ** 2 / 12 + 3 * mp.euler, 15))
print("old candidate:", mp.nstr(-mp.mpf(9) / 2 - 5 * mp.pi ** 2 / 24 - 11 * mp.euler ** 2 / 4 + 15 * mp.euler / 2, 15))
print("(1,1,1) expect:", mp.nstr(-mp.mpf(13) / 8 + mp.euler / 2, 15))
print("(1,1,3) expect:", mp.nstr(-mp.euler - mp.mpf(1) / 2, 15))
