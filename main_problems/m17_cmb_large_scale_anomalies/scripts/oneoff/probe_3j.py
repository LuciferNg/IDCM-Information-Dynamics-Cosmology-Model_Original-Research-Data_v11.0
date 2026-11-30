#!/usr/bin/python3
"""probe: scipy 1.18 之 3j 可用性（只印）"""
import scipy, scipy.special as sp
print("scipy", scipy.__version__)
cands = [n for n in dir(sp) if "3j" in n or "wigner" in n or "gaunt" in n]
print("candidates:", cands)
try:
    from sympy.physics.wigner import wigner_3j as sw
    import sympy as sy
    print("sympy 3j(6,6,6;0,0,0) =", sw(6, 6, 6, 0, 0, 0), "->", float(sw(6, 6, 6, 0, 0, 0)))
    import numpy as np
    print("C_6 =", np.sqrt(13**3 / (4*np.pi)) * float(sw(6, 6, 6, 0, 0, 0)))
except Exception as e:
    print("sympy fail", e)
