#!/usr/bin/python3
"""probe: beam 峰位與 ℓ≥峰後單調性（只讀）"""
import numpy as np
from astropy.io import fits

P = ("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/"
     "open_problems_fresh/o26_node57_region/data/smica_iqu_2048.fits")
with fits.open(P, memmap=True) as h:
    b = np.asarray(h[2].data["INT_BEAM"], dtype=float)[:151]
peak = int(np.argmax(b))
print("peak idx", peak, "b_peak", b[peak])
print("vals 8..30:", np.array2string(b[8:31], precision=8))
d = np.diff(b[peak:])
print("max diff after peak:", d.max(), "any >=0:", bool((d >= 0).any()))
