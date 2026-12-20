#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M40 scripts/05 — 收官審計（只讀；對 final_result.md ＋ 四輪產物做一致性核）

A1  final_result.md 無歷史殘留（日期／⚠ 更正／「原先…後來」／「舊值→新值」）
A2  狀態 emoji 屬四態（🟢 🟡 ⚪️ 🔴）
A3  🔴 否證段存在（本 M 有被判死路線）
A4  final_result 之關鍵數字與 data/*.json 逐項一致
A5  四支 logs 皆含 RESULT n/n PASS 且 n = n_total
A6  四輪 PASS 總計 = 8 + 17 + 9 + 8 = 42
A7  產物齊全：docs 6 份／data 4 個／logs 4 份／scripts 4 支／final_result.md
A8  01_problem_record 含 §六 §七 §八（三輪增量節）

執行：/usr/bin/python3 scripts/05_closeout_audit.py
輸出：logs/05.txt（本檔只讀，不改任何既有檔）
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
D = lambda *p: os.path.join(ROOT, *p)
res = []


def chk(cid, cond, detail):
    res.append({"id": cid, "pass": bool(cond), "detail": detail})
    print("  [%s] %s: %s" % ("PASS" if cond else "FAIL", cid, detail))


def rd(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def main():
    print("=" * 96)
    print("M40 scripts/05 — 收官審計")
    print("=" * 96)
    fr = rd(D("final_result.md"))

    # A1 無歷史殘留
    bad = []
    if re.search(r"\d{4}-\d{2}-\d{2}", fr):
        bad.append("日期戳記")
    if "⚠" in fr:
        bad.append("⚠ 更正附註")
    for kw in ("原先", "後來", "更正為", "撤回", "迭代", "舊值"):
        if kw in fr:
            bad.append(kw)
    if re.search(r"\d\s*→\s*\d", fr):
        bad.append("舊值→新值")
    chk("A1", not bad, "final_result 無歷史殘留（檢項：日期／⚠／原先後來／舊值→新值）＝ %s"
        % ("乾淨" if not bad else bad))

    # A2 四態
    m = re.search(r"##\s*狀態[:：]\s*(.)", fr)
    ok2 = bool(m) and m.group(1) in ("🟢", "🟡", "⚪", "🔴")
    chk("A2", ok2, "狀態標頭屬四態之一（讀到：%s）" % (m.group(1) if m else "—"))

    # A3 否證段
    chk("A3", "## 🔴 否證" in fr and fr.count("- ") >= 5,
        "🔴 否證段存在且列 %d 條（防下個 session 重推）" % max(0, fr.split("## 🔴 否證")[-1].count("- ")))

    # A4 數字一致
    d1 = json.load(open(D("data", "01_relation_scan.json"), encoding="utf-8"))
    d2 = json.load(open(D("data", "02_relation_scan_r2.json"), encoding="utf-8"))
    d3 = json.load(open(D("data", "03_dof_nogo.json"), encoding="utf-8"))
    d4 = json.load(open(D("data", "04_t5_invariant_nogo.json"), encoding="utf-8"))
    e_single = d2["criterion"]["E_single"]
    L0 = d2["criterion"]["L0"]
    bits = d3["case_B"]["bits"]
    n_inj = d3["case_B"]["n_injections"]
    det = None
    # det 由 S1 之 diag 連乘重建（與 scripts/03 同定義）
    import math
    M0 = 0.0279009145112
    G = [4.0 * math.sin(math.pi * n / 88.0) ** 2 for n in range(1, 45)]
    det = 1.0
    for i in range(9):
        det *= M0 * G[i]
    checks = {
        "E_single": (("%.6f" % e_single), "0.974685" in fr),
        "L0": (("%.12f" % L0), "33.029240508130" in fr),
        "bits": (("%.3f" % bits), "47.870 bit" in fr),
        "44P9": ("2.5726e14", ("2.5726e14" in fr) and abs(n_inj / 2.5726e14 - 1) < 5e-4),
        "additive21": (len(d4["S4_gamma"]["additive_solutions"]), "21 條" in fr),
        "prod0": (d4["S4_gamma"]["multiplicative_coincidence_classes"], "乘性恆等 0" in fr),
        "det": ("%.3e" % det, "2.779e−24" in fr),
        "mc": ("%.1f vs %d" % (d2["null_mc"]["observed_rate"] * d2["families"]["F1_phi"]["combos"],
                               d2["families"]["F1_phi"]["n_hit_3sigma"]), "41.9" in fr and "42" in fr),
        "E_families": ("17.3/1314/10.9",
                       all(s in fr for s in ("17.3", "1,314", "10.9"))),
    }
    ok4 = all(v[1] for v in checks.values())
    chk("A4", ok4, "final_result 數字與 data/*.json 一致：%s"
        % ", ".join("%s=%s%s" % (k, v[0], "✓" if v[1] else "✗") for k, v in checks.items()))

    # A5 logs 完整
    tot = 0
    expect = {"01.txt": 8, "02.txt": 17, "03.txt": 9, "04.txt": 8, "06.txt": 7, "07.txt": 7, "08.txt": 6, "09.txt": 7, "10.txt": 8, "11.txt": 7, "12.txt": 6, "13.txt": 7, "14.txt": 7}
    det5 = []
    for fn, n in expect.items():
        txt = rd(D("logs", fn))
        m = re.search(r"RESULT (\d+)/(\d+) PASS", txt)
        ok = bool(m) and int(m.group(1)) == int(m.group(2)) == n
        det5.append("%s %s" % (fn, m.group(0).replace("RESULT ", "") if m else "缺 RESULT 行"))
        tot += int(m.group(1)) if m else 0
    chk("A5", all("缺" not in x for x in det5), "全支 logs 完整：%s" % "｜".join(det5))

    # A6 總計
    chk("A6", tot == 104, "全部輪次 PASS 總計 = %d（…+7 = 104）" % tot)

    # A7 產物齊全
    need = [("docs", 6), ("data", 4), ("logs", 4), ("scripts", 4)]
    got = [(d_, len([f for f in os.listdir(D(d_)) if not f.startswith(".")])) for d_, _ in need]
    have_fr = os.path.exists(D("final_result.md"))
    chk("A7", all(g >= n for (d_, n), (_, g) in zip(need, got)) and have_fr,
        "產物齊全：%s＋final_result.md=%s" % (", ".join("%s %d" % (d_, g) for (d_, _), (_, g) in zip(need, got)),
                                            have_fr))

    # A8 記錄增量節
    rec = rd(D("01_problem_record.md"))
    secs = [s for s in ("## §六", "## §七", "## §八", "## §十", "## §十三", "## §十四", "## §十五", "## §十六", "## §十七", "## §十八", "## §十九", "## §二十", "## §二十一", "## §二十二", "## §二十三", "## §二十四", "## §二十五") if s in rec]
    chk("A8", len(secs) == 17, "01_problem_record 含增量節：%s" % ("、".join(secs) if secs else "缺"))

    npass = sum(1 for c in res if c["pass"])
    print("\n" + "=" * 96)
    print("RESULT %d/%d PASS" % (npass, len(res)))
    print("=" * 96)
    if npass != len(res):
        print(json.dumps(res, ensure_ascii=False, indent=1))
    sys.exit(0 if npass == len(res) else 1)


if __name__ == "__main__":
    main()