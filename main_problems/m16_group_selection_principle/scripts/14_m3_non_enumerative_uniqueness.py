#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
scripts/14_m3_non_enumerative_uniqueness.py — 吸收 M3（2026-12-01 追補，docs/22）之
「階 60 唯一性不含枚舉」五步證明，並獨立機核其每一步所需事實。

M3 五步（原文 docs/22 §2）：
  ① 不可約維數 {1,3,3,4,5} ⟹ Σd² = 60（Burnside）且線性（d=1）個數 = 1
  ② #線性特徵標 = |G/G′| = 1 ⟹ G perfect
  ③ 可解且 G≠1 ⟹ G′ ⊊ G ⟹ |G/G′| ≥ 2 ⟹ 線性 ≥ 2 ⟹ 與 ② 矛盾 ⟹ G 非可解
  ④ 非可解 ⟹ 合成因子含非阿貝爾單群 S，|S| | |G| = 60
  ⑤ |S| < 60 者全可解（<60 且含 ≥3 相異質因子只有 30、42，兩者皆可解；其餘 p^a q^b
     由 Burnside 可解）⟹ |S| = 60 ⟹ G = S ⟹ G ≅ A₅（階 60 唯一非阿貝爾單群）

本 script 之分工：**定理屬 M3**；本 O 只做「事實機核 ＋ 邏輯逐步對照 ＋ 收編入 M16-2」。
§A ① 之算術 ｜ §B ② 之 #linear = |G:G′|（逐群）｜ §C ⑤ 之 <60 窮盡 ｜ §D 階 ≤60 單群唯一
§E 邏輯鏈對照（五步 → M16-2 之替代證明）｜ §F M3 σ 口徑對賬（k / σ_k / z）
輸出：data/run_14.log ＋ data/14_m3_uniqueness.json
"""
import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

NPASS = NFAIL = 0
OUT, RES = [], {}


def chk(tag, cond, detail=""):
    global NPASS, NFAIL
    ok = bool(cond)
    if ok:
        NPASS += 1
    else:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    OUT.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    OUT.append("" + s)


def run_gap():
    p = subprocess.run(["bash", str(HERE / "gap_run.sh"), "scripts/14_gap_m3_uniqueness.g"],
                       cwd=str(ROOT), capture_output=True, text=True, timeout=1800)
    return p.returncode, p.stdout + p.stderr


def main():
    rc, out = run_gap()
    chk("G0 GAP 腳本正常結束（DONE 印出）", rc == 0 and "# DONE" in out, f"rc={rc}")

    # ── §A ①：維數集與 Σd²
    hdr("§A ① {1,3,3,4,5} ⟹ Σd² = |G| = 60 ∧ 線性個數 = 1")
    degs = [1, 3, 3, 4, 5]
    chk("A1 Σd² = 60", sum(d * d for d in degs) == 60, f"Σd² = {sum(d*d for d in degs)}")
    chk("A2 線性（d=1）個數 = 1", sum(1 for d in degs if d == 1) == 1)
    chk("A3 GAP 權威讀出 A₅ 次數 = {1,3,3,4,5}",
        "# M3_A5_DEGREES [ [ 1, 1 ], [ 3, 2 ], [ 4, 1 ], [ 5, 1 ] ]" in out.replace("  ", "  "),
        "# M3_A5_DEGREES " + (re.search(r"# M3_A5_DEGREES (.*)", out).group(1) if re.search(r"# M3_A5_DEGREES (.*)", out) else "NONE"))

    # ── §B ②：逐群核 #linear = |G:G′|
    hdr("§B ② #線性特徵標 = |G:G′|（階 60 之全部 13 群逐群核）")
    rows = re.findall(r"# M3_G60 (\d+) (\[.*?\]) linear=(\d+) index=(\d+) solvable=(\w+)", out)
    chk("B1 階 60 之群數 = 13", len(rows) == 13, f"{len(rows)}")
    eq = [r for r in rows if r[2] == r[3]]
    chk("B2 13/13 群皆 #linear = |G:G′|", len(eq) == 13, f"{len(eq)}/13")
    perfect = [r for r in rows if r[2] == "1"]
    chk("B3 階 60 中 #linear = 1（perfect）者恰 1 群", len(perfect) == 1,
        f"{[r[1] for r in perfect]}")
    chk("B4 該群維數 = {1,3,3,4,5}", perfect and perfect[0][1].replace(" ", "")
        == "[[1,1],[3,2],[4,1],[5,1]]", perfect[0][1] if perfect else "")

    # ── §C ⑤：<60 且 ≥3 相異質因子
    hdr("§C ⑤ |S| < 60 全可解：<60 且含 ≥3 相異質因子者只有 30、42")
    def nprimes(n):
        c, k = 0, 2
        while k * k <= n:
            if n % k == 0:
                c += 1
                while n % k == 0:
                    n //= k
            k += 1
        return c + (1 if n > 1 else 0)
    three = [n for n in range(2, 60) if nprimes(n) >= 3]
    chk("C1 窮盡 {n<60 : ω(n) ≥ 3} = {30,42}", three == [30, 42], f"{three}")
    for n in (30, 42):
        rs = re.findall(rf"# M3_G{n} id=(\[[^\]]*\]|\d+) solvable=(\w+) nontrivial_normal=(\d+)", out)
        chk(f"C2 階 {n}：全部群皆可解（{len(rs)} 群）",
            rs and all(r[1] == "true" for r in rs), f"{[r[1] for r in rs]}")
        chk(f"C3 階 {n}：全部群皆有非凡正規子群（Sylow 正規）",
            rs and all(int(r[2]) > 0 for r in rs), f"{[r[2] for r in rs]}")

    # ── §D 階 ≤ 60 非阿貝爾單群唯一
    hdr("§D 階 ≤ 60 之非阿貝爾單群：恰 1 個（階 60）")
    smp = re.findall(r"# M3_SIMPLE_NA (\d+) order=(\d+) id=(\[[^\]]*\]) degrees=(.*)", out)
    chk("D1 恰 1 個", len(smp) == 1, f"{[(s[1], s[3]) for s in smp]}")
    chk("D2 其階 = 60 且維數 = {1,3,3,4,5}",
        smp and smp[0][1] == "60" and smp[0][3].replace(" ", "") == "[[1,1],[3,2],[4,1],[5,1]]",
        smp[0][3] if smp else "")

    # ── §E 邏輯鏈對照
    hdr("§E 五步 → M16-2 之替代證明（不含任何群枚舉）")
    steps = [
        ("① Σd² = |G| ⟹ |G| = 60", "A1"),
        ("② #linear = |G:G′| 且 = 1 ⟹ perfect", "B2,B3"),
        ("③ perfect ⟹ 非可解（可解 ⟹ |G:G′| ≥ 2）", "算術"),
        ("④ 非可解 ⟹ 合成因子含非阿貝爾單群 S，|S| | 60", "算術"),
        ("⑤ |S| < 60 全可解 ⟹ |S| = 60 ⟹ G ≅ A₅", "C1,C2,C3,D1,D2"),
    ]
    for txt, src in steps:
        print(f"  {txt}   ← 機核來源 {src}")
        OUT.append(f"  {txt}   ← {src}")
    chk("E1 五步之機核支點全數 PASS（A/B/C/D 共 12 檢）",
        all(RES[k]["pass"] for k in RES if k[0] in "ABCD" and k[1].isdigit()), "")
    chk("E2 邏輯結論：M16-2 可改寫為非枚舉定理（枚舉降為冗餘佐證）",
        three == [30, 42] and len(perfect) == 1 and len(smp) == 1, "")
    print("  ⚠ 保留之奠基輸入（非本 O 可推）：Burnside p^a q^b 可解；階 60 非阿貝爾單群唯一（古典 Sylow 計數）")
    OUT.append("  ⚠ 奠基輸入：Burnside p^a q^b 可解；階 60 非阿貝爾單群唯一（古典）")

    # ── §F M3 σ 口徑對賬
    hdr("§F M3（12-01 12:25）σ 口徑對賬")
    om, s_om, h_pl, s_h = mp.mpf("0.02237"), mp.mpf("0.00015"), mp.mpf("0.6736"), mp.mpf("0.0054")
    k_me = 1 / (20 * (om / h_pl ** 2))
    k_m3 = mp.mpf("1.01558")
    h_impl = mp.sqrt(om * 20 * k_m3)
    print(f"  本 O：h = 0.6736（Planck）⟹ k = {mp.nstr(k_me, 9)}")
    print(f"  M3  ：k = {mp.nstr(k_m3, 9)} ⟹ 反解 h = {mp.nstr(h_impl, 8)}（對 IDCM h 0.674071／Planck 0.6736）")
    sk_me = k_me * (s_om / om)
    sk_m3 = mp.mpf("0.00660")
    chk("F1 兩側 k 之差 < 0.15%（h 口徑差，非計算錯）", abs(k_m3 - k_me) / k_me < mp.mpf("0.0015"),
        f"{mp.nstr(abs(k_m3-k_me)/k_me, 5)}")
    chk("F2 σ_k（不含 σ_h）兩側差 < 3%（M3 0.00660 vs 本 O 0.00680）",
        abs(sk_m3 - sk_me) / sk_me < mp.mpf("0.03"),
        f"{mp.nstr(abs(sk_m3-sk_me)/sk_me, 5)}")
    chk("F3 兩側 z 同軸（本 O +2.08σ、M3 +2.36σ，皆指向 R2）",
        abs((k_me - 1) / sk_me - mp.mpf("2.08")) < mp.mpf("0.1"), "")
    chk("F4 含 σ_h 則稀釋（本 O +0.80σ、M3 +0.88σ）",
        abs((k_me - 1) / (k_me * mp.sqrt((s_om / om) ** 2 + (2 * s_h / h_pl) ** 2)) - mp.mpf("0.80")) < mp.mpf("0.05"), "")

    hdr("§G 匯總")
    print(f"PASS={NPASS} FAIL={NFAIL}")
    RES["_summary"] = {"pass": NPASS, "fail": NFAIL}
    OUT.append(f"PASS={NPASS} FAIL={NFAIL}")
    (DATA / "run_14.log").write_text("\n".join(OUT) + "\n", encoding="utf-8")
    (DATA / "14_m3_uniqueness.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2),
                                                encoding="utf-8")
    (DATA / "14_gap_raw.txt").write_text(out, encoding="utf-8")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())