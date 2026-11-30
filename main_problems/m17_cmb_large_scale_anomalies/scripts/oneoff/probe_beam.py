#!/usr/bin/python3
"""probe: SMICA INT_BEAM 形狀（只讀；不寫任何產物）"""
import numpy as np
from astropy.io import fits

P = ("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/"
     "open_problems_fresh/o26_node57_region/data/smica_iqu_2048.fits")

with fits.open(P, memmap=True) as h:
    b = np.asarray(h[2].data["INT_BEAM"], dtype=float)
    print("first 8:", b[:8])
    print("l=100..104:", b[100:105])
    nz = np.nonzero(b)[0]
    print("first nonzero idx:", nz[0], "n nonzero:", nz.size, "last:", nz[-1])
    d = np.diff(b[2:151])
    print("min diff l2..150:", d.min(), "argmax idx:", 2 + int(d.argmax()))
    print("b[2..6]", b[2:7])
