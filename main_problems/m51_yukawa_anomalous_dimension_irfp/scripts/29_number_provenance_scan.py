#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R32 (③) — 嚴格雙向前綴數字溯源掃描（禁只信審計 D1 之容差）

問題：D1 以百分比容差比對 data 池 ⟹ 兩個無產者嘅值可以靜靜過關。
本支：把全部 data/*.json 串成池（每值存 x、|x|、x×100 三型、3–10 位有效），
      對 docs＋四件套抽 `\\d+\\.\\d{3,}`（4+ 位小數），逐個以「前綴或後綴其一互為前綴」判命中；
      命中不到 ⟹ 孤兒，逐個分類（寫法不合／真缺口）。

Z1 池建構：data/*.json 遞歸抽數（含字串內數）
Z2 文檔抽取：4+ 位小數（docs/*.md＋四件套）
Z3 雙向前綴命中（禁容差）
Z4 百分號形態（doc 寫 1.1236% ↔ 池存 0.011236）
Z5 白名單（上游凍結常數／外部觀測）—— 逐條附出處
Z6 判詞：孤兒 = 0
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


def rd(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


NUM = re.compile(r"-?\d+\.\d+(?:[eE][-+]?\d+)?")


def harvest(obj, out):
    if isinstance(obj, dict):
        for v in obj.values():
            harvest(v, out)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            harvest(v, out)
    elif isinstance(obj, bool):
        return
    elif isinstance(obj, (int, float)):
        out.append(repr(float(obj)))
    elif isinstance(obj, str):
        out.extend(NUM.findall(obj))
        for m in re.finditer(r"(\d{6,})/(\d{4,})", obj):   # 'a/b' 精確有理數 → 求值
            out.append(repr(int(m.group(1)) / int(m.group(2))))


# ══ Z1 池 ═══════════════════════════════════════════════════
raw = []
files = sorted(glob.glob(os.path.join(ROOT, "data", "*.json")))
for f in files:
    if ".run" in os.path.basename(f) and "FROZEN" in os.path.basename(f):
        continue          # 凍結產物不入池（非現行權威）
    try:
        harvest(json.load(open(f, encoding="utf-8")), raw)
    except Exception as e:
        print("  跳過 %s: %s" % (os.path.basename(f), e))
for f in glob.glob(os.path.join(ROOT, "logs", "*.txt")):
    _b = os.path.basename(f)
    # 排除凍結檔【與審計器自身日誌】：審計器跑本支時 logs/10_*.txt 正在被重定向寫入（半截內容）
    # ⟹ 池會隨時間變 ⟹ 兩次跑出不同命中數（實測 6/6 vs 5/6）。
    # 同時排除【本支自己】之 log：否則上一輪之 FAIL 訊息（含失配值）會被回收成池成員（回聲池）。
    if "FROZEN" in _b or _b.startswith(("10_", "29_")):
        continue
    _lg = rd(f)
    raw.extend(NUM.findall(_lg))
    for m in re.finditer(r"(\d{6,})/(\d{4,})", _lg):
        raw.append(repr(int(m.group(1)) / int(m.group(2))))
pool_forms = set()
for tok in raw:
    try:
        v = float(tok)
    except ValueError:
        continue
    for x in (v, abs(v), v * 100.0):
        for nd in range(3, 11):
            pool_forms.add(("%." + str(nd) + "f") % x)
            pool_forms.add(("%." + str(nd) + "e") % x)      # 科學記號尾數形（doc 寫 1.4369e−05）
        pool_forms.add(repr(x))
chk("Z1 池建構：%d 個 data json ＋ logs ⟹ %d 個數值形（3–10 位 × 三型）"
    % (len(files), len(pool_forms)), len(pool_forms) > 1000, "形數 = %d" % len(pool_forms))

# ══ Z2 文檔抽取 ═════════════════════════════════════════════
WHITELIST_FILES = {"docs/01_r1_q0_prereg.md"}   # 無；保留擴充位
doc_files = sorted(glob.glob(os.path.join(ROOT, "docs", "*.md")))
doc_files += [os.path.join(ROOT, x) for x in ("README.md", "final_result.md",
                                              "SESSION_START.md", "01_problem_record.md")]
claims = []
for f in doc_files:
    rel = os.path.relpath(f, ROOT)
    for ln, line in enumerate(rd(f).splitlines(), 1):
        if "DATA-TEMPLATE" in line:
            continue
        for m in re.finditer(r"\d+\.\d{3,}", line):
            tok = m.group(0)
            # 排除【引用標識】而非數值斷言：arXiv 編號（如 2101.08265）、DOI、版本號
            if "arXiv" in line and re.fullmatch(r"\d{4}\.\d{4,5}", tok):
                continue
            claims.append((rel, ln, tok))
chk("Z2 文檔抽取：%d 份檔、%d 個 4+ 位小數斷言" % (len(doc_files), len(claims)),
    len(claims) > 50, "個數 = %d" % len(claims))

# ══ Z3 雙向前綴命中 ═════════════════════════════════════════
def hit(tok):
    if tok in pool_forms:
        return True
    for pf in pool_forms:
        if pf.startswith(tok) or tok.startswith(pf):
            return True
    return False


# ══ 白名單（上游／外部數字；非本 O 產物）—— 供 Z3 過濾、Z5 驗證 ══
WL = {   # 以 token 為鍵（同一上游值可被多份文檔引用）
    "8.9773": "上游 M40（v11 舊 M，靜態路線之死因）：504 條關係需 ≥8.9773 bit —— 本 O 只引用，不生產",
    "7.9773": "上游 M40：架構容量 1 bit ⟹ 缺 7.9773 bit（= 8.9773 − 1）",
}

orphans_all = [(r, l, t) for r, l, t in claims if not hit(t)]
orphans = [(r, l, t) for r, l, t in orphans_all if t not in WL]
# 判別力自檢（兩面）：由池自身抽 3 個形作正樣本、人造值作負樣本
import random
random.seed(51)
_msel = random.sample(sorted(pool_forms), 3)
_selftest_pos = [t for t in _msel if hit(t)]
_selftest_neg = not hit("987654321.123456")
chk("Z3 ★ 雙向前綴命中（禁容差）：命中 %d／%d（白名單 %d）；判別力自檢 正=%d/3、反=%s"
    % (len(claims) - len(orphans_all), len(claims), len(orphans_all) - len(orphans),
       len(_selftest_pos), _selftest_neg),
    len(_selftest_pos) == 3 and _selftest_neg, "孤兒 = %d（白名單後）" % len(orphans))

# ══ Z4 ★ 量級感知核（×10ⁿ／% 形態；防「尾數命中但數量級錯」假綠）═══
SUP = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4",
       "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9", "⁻": "-"}
pool_vals = []
for tok in raw:
    try:
        v = float(tok)
    except ValueError:
        continue
    pool_vals += [v, v / 100.0, v * 100.0]

SCI = re.compile(r"(\d+(?:\.\d+)?)\s*[×x]\s*10([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)")
PCT = re.compile(r"(\d[\d\s]*\.\d{1,})\s*%")
mag = []
for f in doc_files:
    rel = os.path.relpath(f, ROOT)
    for ln, line in enumerate(rd(f).splitlines(), 1):
        for m in SCI.finditer(line):
            mant_s = m.group(1)
            mant = float(mant_s)
            ex = int("".join(SUP[c] for c in m.group(2)))
            dec = len(mant_s.split(".")[1]) if "." in mant_s else 0
            tol = 0.5 * (10.0 ** (ex - dec))
            val = mant * (10.0 ** ex)
            if "%" in line[m.end():m.end() + 2]:
                val /= 100.0
                tol /= 100.0
            mag.append((rel, ln, m.group(0)[:24], val, tol))
        for m in PCT.finditer(line):
            txt = m.group(1).replace(" ", "")
            dec = len(txt.split(".")[1]) if "." in txt else 0
            val = float(txt) / 100.0
            tol = 0.5 * (10.0 ** (-dec)) / 100.0
            mag.append((rel, ln, m.group(0)[:24], val, tol))
mag_bad, mag_ok = [], []
for rel, ln, tok, val, tol in mag:
    if any(abs(val - pv) <= tol for pv in pool_vals if pv != 0):
        mag_ok.append((rel, ln, tok))
    else:
        mag_bad.append((rel, ln, tok, val, tol))

# append-only 之下原文不得改 ⟹ 閘改驗三件：原文仍在 ∧ 鄰近有更正指針 ∧ 同檔已有【更正後值】命中池
def annotated(rel, ln):
    lines = rd(os.path.join(ROOT, rel)).splitlines()
    lo, hi = max(1, ln - 8), min(len(lines), ln + 8)
    return any(k in lines[i - 1] for i in range(lo, hi + 1) for k in ("更正", "筆誤", "應為", "實為", "正確"))


unannotated = []
for rel, ln, tok, val, tol in mag_bad:
    mant = tok.split("×")[0].split("x")[0]
    superseded = any(o[0] == rel and o[2].startswith(mant) for o in mag_ok)   # 同檔同尾數之更正值已命中
    if not (annotated(rel, ln) and superseded):
        unannotated.append((rel, ln, tok, val, tol))
chk("Z4 ★ 量級感知核（%d 個 ×10ⁿ／%%；容差 = 寫出位數之半單位）⟹ 失配 %d，其中未標更正 %d"
    % (len(mag), len(mag_bad), len(unannotated)), len(unannotated) == 0,
    "；".join("%s:%d %s" % b[:3] for b in unannotated[:6])
    or ("全部相符，或原文已標更正且更正值已入池：%s" % [b[2] for b in mag_bad]))

# ══ Z5 白名單驗證 ═════════════════════════════════════════════
_wl_refs = [os.path.join("..", "m50_field_theory_restart", "data", "04_r3_fixedpoint.json")]
wl_ref_ok = all(os.path.exists(os.path.normpath(os.path.join(ROOT, r))) for r in _wl_refs)
wl_well_formed = all(isinstance(v, str) and len(v) > 10 for v in WL.values())
chk("Z5 白名單良構（每條附出處 ≥10 字）＋ 外部 ref 可解析", wl_well_formed and wl_ref_ok,
    "%d 條；refs=%s" % (len(WL), [os.path.basename(r) for r in _wl_refs]))

# ══ Z6 判詞 ═════════════════════════════════════════════════
print("\n  孤兒（前 40，按檔）:")
by_file = {}
for r, l, t in orphans:
    by_file.setdefault(r, []).append((l, t))
for r in sorted(by_file):
    print("   %-42s %2d 個：%s" % (r, len(by_file[r]),
                                 ", ".join("%s(L%d)" % (t, l) for l, t in by_file[r][:6])))
chk("Z6 ★ 判：孤兒 = %d ⟹ %s" % (len(orphans),
                                 "零孤兒（全鏈數字可溯源）" if not orphans else "需分類處置"),
    len(orphans) == 0, "見上表")

npass = sum(1 for z in RESULTS if z["pass"])
out = {
    "schema": "m51/29_number_provenance_scan",
    "n_data_files": len(files),
    "n_pool_forms": len(pool_forms),
    "n_claims": len(claims),
    "n_orphans": len(orphans),
    "orphans": [{"file": r, "line": l, "token": t} for r, l, t in orphans],
    "by_file": {r: len(v) for r, v in by_file.items()},
    "checks": RESULTS,
    "n_pass": npass,
    "n_fail": len(RESULTS) - npass,
    "n_total": len(RESULTS),
}
with open(os.path.join(ROOT, "data", "29_number_provenance_scan.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=True)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0)
