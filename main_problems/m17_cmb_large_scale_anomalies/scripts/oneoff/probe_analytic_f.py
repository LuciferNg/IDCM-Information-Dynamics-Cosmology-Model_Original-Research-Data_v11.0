#!/usr/bin/python3
"""probe: analytic_f 10^7 耗時"""
import time
import numpy as np

cl = np.load("data/02_theory_cl.npz")["cl"]
ls = np.arange(2, 28)
w = 2 * ls + 1
num_l = ls <= 5
t = time.time()
rng = np.random.default_rng(1)
n = 10_000_000
clsim = np.empty((n, ls.size))
for j, l in enumerate(ls):
    clsim[:, j] = cl[l] / w[j] * rng.chisquare(w[j], size=n)
print("chisquare all-at-once:", time.time() - t, clsim.nbytes / 1e9, "GB")
num = np.sum(clsim[:, num_l] * w[num_l], axis=1)
den = np.sum(clsim * w, axis=1)
f = num / den
print("f mean/sd", f.mean(), f.std(), "q", np.quantile(f, [0.99773, 0.99999713]))
