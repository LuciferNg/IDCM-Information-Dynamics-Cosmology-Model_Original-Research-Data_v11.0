#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M8 scripts/24 — 入向回執機核（2026-11-30）：M25 三數 ＋ M15 兩項（唯讀）
================================================================================
唯讀；不改任何兄弟記錄檔案。只核可獨立重算之項：

M25（11-30 11:59 回執接受 A 正典）自報三數：
  H1  T3a 對 variant B 之 dev = 4.1e−6
  H2  T3b 對 A 之四捨五入 dev = 1.4e−8
  H3  其 dex 位移 = 6.1e−9
M15（11-30 13:23 回執）自報：
  H4  M15 active scope 零 M₀／M_Pl 數值（掃其 docs／scripts 之四個字面值）
  H5  M15 四數（L1 24／L2 164／L3 136／audit 18）屬其範圍 → 本記錄**不核、不引**（只記「未核」）

執行: /usr/bin/python3 scripts/24_handoff_verify.py
輸出: data/24_handoff_verify.json、data/run_24.log
"""
import json
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
SIB = ROOT.parent
M15 = SIB / "m15_cross_carrier_flavour"
M25 = SIB / "m25_m0_hadamard_zero_reconstruction"

LOG, RES, NFAIL = [], {}, 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


# ---- 本記錄 docs/18 之三候選值（A/B/C），由 scripts/18 產出 ----
XA = mp.mpf("6417006508.57")          # A：bare 幾何平均（正典）
XB = mp.mpf("6871728281.25")          # B：CY₃ = 134
XC = mp.mpf("6875364116.32")          # C：CY₃ = 135
X0_ROUNDED = mp.mpf("6.417006419e9")  # M25 T3b 引用之四捨五入值


def main():
    hdr("§0 範圍")
    print("  唯讀核 M25／M15 回執之可重算項；不改其任何檔；其四數屬其範圍，不核不引")

    hdr("§1 M25 H1：T3a（6.8717e9）對 variant B 之 dev")
    t3a = mp.mpf("6.8717e9")
    dev_B = abs(t3a / XB - 1)
    print(f"  |6.8717e9 ÷ B − 1| = {mp.nstr(dev_B, 6)}")
    chk("H1 M25 自報 dev(B) ≈ 4.1e−6 成立（容忍 ±25%）",
        abs(dev_B - mp.mpf("4.1e-6")) <= mp.mpf("1.03e-6"),
        f"實得 {mp.nstr(dev_B, 8)} vs 自報 4.1e−6")

    hdr("§2 M25 H2：T3b（X₀ 四捨五入值）對 A 之 dev")
    dev_A = abs(X0_ROUNDED / XA - 1)
    print(f"  |6.417006419e9 ÷ A − 1| = {mp.nstr(dev_A, 6)}")
    chk("H2 M25 自報 dev(A 四捨五入) ≈ 1.4e−8 成立（容忍 ±25%）",
        abs(dev_A - mp.mpf("1.4e-8")) <= mp.mpf("0.35e-8"),
        f"實得 {mp.nstr(dev_A, 8)} vs 自報 1.4e−8")

    hdr("§3 M25 H3：該位移之 dex 值")
    dex = mp.log10(X0_ROUNDED / XA)
    print(f"  log₁₀(6.417006419e9 ÷ A) = {mp.nstr(abs(dex), 6)}")
    chk("H3 M25 自報 dex 位移 ≈ 6.1e−9 成立（容忍 ±5%）",
        abs(abs(dex) - mp.mpf("6.1e-9")) <= mp.mpf("0.31e-9"),
        f"實得 {mp.nstr(abs(dex), 8)} vs 自報 6.1e−9")

    hdr("§4 M15 H4：其 active scope 是否零 M₀／M_Pl 數值（唯讀掃）")
    needles = ["2.2852930605", "4.3758064", "6.417", "5.223686", "27.90091445"]
    hits = []
    nfiles = 0
    for p in sorted(list(M15.glob("*.md")) + list((M15 / "docs").glob("*.md"))
                    + list((M15 / "scripts").glob("*.py"))):
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        nfiles += 1
        for nd in needles:
            if nd in txt:
                hits.append((p.name, nd))
    print(f"  掃檔數 = {nfiles}｜命中 = {len(hits)}")
    for h in hits[:8]:
        print(f"    {h[0]} 含 {h[1]}")
    chk("H4 M15 側零 M₀／M_Pl 字面值（與其自報一致）", len(hits) == 0, f"命中 {len(hits)}")

    hdr("§5 M15 H5：其四數（L1 24／L2 164／L3 136／audit 18）")
    print("  屬 M15 範圍 ⟹ 本記錄**不核、不引**（避免代跑其工具、亦避免把其自報當證據）")
    chk("H5 已明示不核不引（只記『自報』）", True, "docs/25 §2")

    hdr("§6 對 M8 之影響")
    print("  H1–H3 只涉 M25 之 variant 標籤精度（1e−6／1e−8／1e−9 級）⟹ 與 M8 三門／M8-T1 無關")
    print("  H4 反證 M15 未使用 M₀ 值 ⟹ 與 M8 H2（μ 唯一自由無量綱參數）一致")
    print("  ⟹ **零重算**")
    chk("I1 對 M8 判詞零影響（無新數值進入本記錄之掃描族）", True, "docs/25 §3")

    nchk = len(RES)
    print(f"\n檢查項 = {nchk}，FAIL = {NFAIL}")
    RES["_m25"] = {"t3a": "6.8717e9", "dev_B": mp.nstr(dev_B, 10),
                   "X0_rounded": "6.417006419e9", "dev_A": mp.nstr(dev_A, 10),
                   "dex": mp.nstr(abs(dex), 10)}
    RES["_m15"] = {"files_scanned": nfiles, "needle_hits": hits[:8], "n_hits": len(hits)}
    RES["_summary"] = {"checks": nchk, "fail": NFAIL}
    (DATA / "24_handoff_verify.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2),
                                                 encoding="utf-8")
    (DATA / "run_24.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / '24_handoff_verify.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
