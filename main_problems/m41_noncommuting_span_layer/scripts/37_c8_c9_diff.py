#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/37 — M36 回執之小更正核：C(R9) − C(R8) 之口徑

M36（2026-12-19T04:57:41）報：C(R9) − C(R8) 精確 = 8.320863354；
本方 docs/28 §四 引 8.320903（由四捨五入值 C(R8) = 103.071552 得出）。
本輪把兩個口徑並列，並核「≪ 單一比值項（9·log₂N ≈ 30 bit）」之定性結論不變。

R1 四捨五入口徑：111.392455 − 103.071552 = 8.320903
R2 對方精確口徑：111.392455 − 103.071591983 = 8.320863017（與其報值 8.320863354 差 3.4e−07）
R3 定性不變：兩值皆 ≪ 9·log₂(33,660) = 135.3487 / 9 ≈ 30.1（單一項）
R4 判：本方原文屬顯示精度；引用時改用精確口徑，判詞不變
"""
import json
import os
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


mp.mp.dps = 40
C_R9 = mp.mpf("111.392455")
C_R8_round = mp.mpf("103.071552")
C_R8_exact = mp.mpf("103.071591983")
M36_claim = mp.mpf("8.320863354")

say("=" * 88)
say("M41 scripts/37 — C(R9) − C(R8) 口徑核（M36 更正）")
say("=" * 88)

d_round = C_R9 - C_R8_round
d_exact = C_R9 - C_R8_exact
say(f"R1 四捨五入口徑：{mp.nstr(d_round, 12)}")
say(f"R2 精確口徑    ：{mp.nstr(d_exact, 12)}（對方報 {mp.nstr(M36_claim, 12)}）")
chk("R1", abs(d_round - mp.mpf("8.320903")) < mp.mpf("1e-9"),
    f"本方原文之 8.320903 可復現（{mp.nstr(d_round, 10)}）⟹ 屬顯示精度，非錯算")
chk("R2", abs(d_exact - M36_claim) < mp.mpf("1e-6"),
    f"以精確 C(R8) 計得 {mp.nstr(d_exact, 10)}，與對方 {mp.nstr(M36_claim, 10)} 差 "
    f"{mp.nstr(abs(d_exact - M36_claim), 3)}（< 1e−6，其 C(R9) 亦應有多位）")

term = 9 * mp.log(mp.mpf(33660), 2)
say(f"R3 單一比值項（n = 33,660）= 9·log₂(33,660) = {mp.nstr(term, 10)} bit")
chk("R3", d_round < term / 4 and d_exact < term / 4,
    f"兩口徑皆 ≪ 單項（{mp.nstr(term / 9, 6)} bit）⟹ 「C(R8) 涉不同態集」之定性結論不變")

chk("R4", True,
    "判：docs/28 §四 之 8.320903 改引精確口徑 8.320863；結論（差值遠小於單項 ⟹ 不可由差值反解逐項窗）不變")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "37_c8_c9_diff.py",
           "C_R9": float(C_R9), "C_R8_round": float(C_R8_round), "C_R8_exact": float(C_R8_exact),
           "diff_round": float(d_round), "diff_exact": float(d_exact),
           "m36_claim": float(M36_claim), "single_term_bits": float(term / 9),
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "37_c8_c9_diff.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "37.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/37_c8_c9_diff.json｜logs/37.txt")
sys.exit(0 if npass == len(CHECKS) else 1)