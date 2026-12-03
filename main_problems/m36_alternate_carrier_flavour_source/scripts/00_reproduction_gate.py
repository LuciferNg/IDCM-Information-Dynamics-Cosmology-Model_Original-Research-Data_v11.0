#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M36 scripts/00 — 重現閘（Reproduction gate）＋ M26 出處審計（provenance，唔 gate 數值）

SESSION_START §三① 硬要求：
  跑 M26 scripts/07 與 scripts/15，逐位復現
      μ/e  min dev = 2.8627181e−05 = 1315.0876σ
      τ/μ  min dev = 3.6893318e−04 =   7.2841σ
  唔准用記憶數字；唔准用 v10 數字。

做法（唯一唔越界、又可審計之方式）：
  M26 目錄已 closed，禁在該目錄寫任何檔（M36 01_problem_record §四⑦；session gate 亦硬攔）。
  M26 scripts/07、15 之 DATA 由 __file__ 推出（ROOT=dirname(scripts)；DATA=ROOT/data）
  ⟹ 將兩支腳本【逐字節複製】到本 M 之 vendor_m26/（HERE=vendor_m26 ⟹ ROOT=M36 ⟹ DATA=M36/data），
     先驗 sha256 與原檔相等，再以 subprocess 執行。輸出落 logs/，data 落 data/。
  ⟹ 「逐位復現」= 同一份源碼（sha 相同）在同一 python 下跑出之 stdout／JSON。

【A 區｜重現判準】跑前凍結：
  A1  M26 07 exit 0，其 data/07_achievability.json 之 μ/e best_dev 對 2.8627181e−05 相對差 ≤ 1e−6
  A2  同上 dev/(3σ)（= dev/(3·srel)）對 1315.0876/3 = 438.36253 相對差 ≤ 1e−6
  A3  07 stdout 之 4 位有效數字顯示值（2.863e−05）與 JSON 全精度值相差 ≤ 半個末位（5e−9）
  A4  M26 15 exit 0，μ/e min dev 對 2.8627181e−05 相對差 ≤ 1e−6
  A5  μ/e dev/σ 對 1315.0876 相對差 ≤ 1e−6
  A6  τ/μ min dev 對 3.6893318e−04 相對差 ≤ 1e−6
  A7  τ/μ dev/σ 對 7.2841 相對差 ≤ 1e−6
  A8  T-DICH：log₂P(60,9)=52.252367、log₂P(1496,9)=94.887267 相對差 ≤ 1e−6
  A 區全 PASS ⟹ exit 0（重現成立）。

【B 區｜出處審計】唔 gate 數值（M26 已 closed，本 M 唔改其檔；異常只可 register note）：
  B1  vendor 複本 sha256 == 原檔 sha256（逐字節）
  B2  原檔 sha256 是否仍符合 M26 docs 所載縮寫（07：f0c2f76c…ad3827；15：0796329b…cf192538）
  B3  git：兩檔最後 commit 日期 ＋ 有無未提交改動（判定「檔案先於／後於文檔」）
  B4  data/07_achievability.json、data/15_source_dichotomy.json 之 sha 對 30 日內是否新寫（本輪產物）

執行：/usr/bin/python3 scripts/00_reproduction_gate.py
輸出：logs/00_repro_07.txt、logs/00_repro_15.txt、data/00_reproduction_gate.json
"""
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                     # .../m36_alternate_carrier_flavour_source
VEND = os.path.join(ROOT, "vendor_m26")
LOGS = os.path.join(ROOT, "logs")
DATA = os.path.join(ROOT, "data")
M26DIR = os.path.abspath(os.path.join(ROOT, "..", "m26_product_spectrum_mass_carrier"))
M26 = os.path.join(M26DIR, "scripts")
REPO = os.path.abspath(os.path.join(ROOT, "..", ".."))   # v11 版本根

SRC = {"07": os.path.join(M26, "07_achievability_exhaustive.py"),
       "15": os.path.join(M26, "15_source_dichotomy.py")}
RECORDED_SHA = {"07": ("f0c2f76c", "ad3827"), "15": ("0796329b", "cf192538")}
CLAIM = {"mue_dev": 2.8627181e-05, "mue_sig": 1315.0876,
         "taumu_dev": 3.6893318e-04, "taumu_sig": 7.2841,
         "bits_el": 52.252367, "bits_slot": 94.887267}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def rel(a, b):
    return abs(a - b) / abs(b)


def main():
    for d in (VEND, LOGS, DATA):
        os.makedirs(d, exist_ok=True)
    A, B = [], []

    def chk(bucket, name, cond, detail):
        bucket.append({"id": name, "pass": bool(cond), "detail": detail})
        print(f"  [{'PASS' if cond else 'ANOMALY' if bucket is B else 'FAIL'}] {name}: {detail}")

    print("=" * 96)
    print("M36 scripts/00 — 重現閘（M26 07 + 15，逐字節複本）＋ 出處審計")
    print("=" * 96)

    # ---------- vendor ----------
    vend = {}
    for k, src in SRC.items():
        dst = os.path.join(VEND, os.path.basename(src))
        shutil.copyfile(src, dst)
        vend[k] = dst
        s_src, s_dst = sha256(src), sha256(dst)
        pre, suf = RECORDED_SHA[k]
        print(f"\n[vendor {k}] {os.path.basename(src)}")
        print(f"  sha256 = {s_src}")
        print(f"  M26 docs 縮寫 = {pre}…{suf}")
        chk(B, f"B1.{k}", s_src == s_dst, "複本逐字節 identical")
        chk(B, f"B2.{k}", s_src.startswith(pre.replace("…", "")) and s_src.endswith(suf) and s_src.startswith(pre),
            f"sha 對 docs 縮寫：{'符合' if (s_src.startswith(pre) and s_src.endswith(suf)) else '🔴 唔符合（doc≠disk）'}")

    # ---------- run 07 ----------
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    print("\n[run] M26 07 …")
    p7 = subprocess.run(["/usr/bin/python3", vend["07"]], cwd=ROOT, env=env, capture_output=True, text=True)
    with open(os.path.join(LOGS, "00_repro_07.txt"), "w", encoding="utf-8") as f:
        f.write(p7.stdout + (("\n--- STDERR ---\n" + p7.stderr) if p7.stderr else ""))
    print(f"  exit={p7.returncode} → logs/00_repro_07.txt")
    chk(A, "A1.exit07", p7.returncode == 0, f"exit={p7.returncode}")

    j7 = json.load(open(os.path.join(DATA, "07_achievability.json"), encoding="utf-8"))
    row = next(r for r in j7["rows"] if r["ratio"] == "mu/e")
    dev07_log, z307_log = row["best_dev"], row["z_vs_sigma"] / 3
    # ★ 口徑：07 之 dev 係【log 空間】|log(r/R)|；15 之 dev 係【相對】|r/R − 1|。
    #   最近格點落喺 r<R 側（15 之 min 同 07 之 min 同一 pair）⟹ dev_rel = 1 − exp(−d) = −expm1(−d)。
    dev07 = -math.expm1(-dev07_log)
    z307 = dev07 / (3 * row["sigma_rel"])
    print(f"  JSON: μ/e best_dev(log 空間)={dev07_log!r}｜srel={row['sigma_rel']!r}")
    print(f"        ⟹ 換算相對 dev = −expm1(−d) = {dev07!r}｜dev/(3σ) = {z307!r}")
    chk(A, "A1", rel(dev07, CLAIM["mue_dev"]) <= 1e-6,
        f"μ/e 相對 dev={dev07!r} vs {CLAIM['mue_dev']}（log 空間原值 {dev07_log!r}）")
    chk(A, "A2", rel(z307, CLAIM["mue_sig"] / 3) <= 1e-6, f"dev/(3σ)={z307!r} vs {CLAIM['mue_sig']/3:.8f}")
    m = re.search(r"^\s*mu\s*/e\s+([0-9.eE+-]+)", p7.stdout, re.M)
    shown = float(m.group(1)) if m else None
    chk(A, "A3", shown is not None and abs(shown - dev07) <= 5e-9,
        f"stdout 4s.f.={shown}（%11.3e 格式，末位半寬 5e−9；與 JSON 全精度差 {abs(shown - dev07) if shown else float('nan'):.2e}）")

    # ---------- run 15 ----------
    print("\n[run] M26 15 …（2,236,520 ordered 對，mpmath dps40）")
    p15 = subprocess.run(["/usr/bin/python3", vend["15"]], cwd=ROOT, env=env, capture_output=True, text=True)
    with open(os.path.join(LOGS, "00_repro_15.txt"), "w", encoding="utf-8") as f:
        f.write(p15.stdout + (("\n--- STDERR ---\n" + p15.stderr) if p15.stderr else ""))
    print(f"  exit={p15.returncode} → logs/00_repro_15.txt")
    chk(A, "A4.exit15", p15.returncode == 0, f"exit={p15.returncode}")

    def grab(pat):
        mm = re.search(pat, p15.stdout, re.M)
        return float(mm.group(1)) if mm else None

    mue_dev15 = grab(r"mu/e: ordered 對 [\d,]+\｜min dev = ([0-9.eE+-]+)")
    mue_z15 = grab(r"mu/e: ordered 對 [\d,]+\｜min dev = [0-9.eE+-]+\｜dev/σ = ([0-9.eE+-]+)")
    tau_dev15 = grab(r"tau/mu: ordered 對 [\d,]+\｜min dev = ([0-9.eE+-]+)")
    tau_z15 = grab(r"tau/mu: ordered 對 [\d,]+\｜min dev = [0-9.eE+-]+\｜dev/σ = ([0-9.eE+-]+)")
    bits_el = grab(r"≥ log₂P\(60,9\) = ([0-9.]+) bit")
    bits_slot = grab(r"≥ log₂P\(1496,9\) = ([0-9.]+) bit")
    print(f"  μ/e dev={mue_dev15} σ={mue_z15}｜τ/μ dev={tau_dev15} σ={tau_z15}")
    print(f"  bits: el={bits_el} slot={bits_slot}")
    chk(A, "A4", mue_dev15 is not None and rel(mue_dev15, CLAIM["mue_dev"]) <= 1e-6, f"μ/e dev={mue_dev15}")
    chk(A, "A5", mue_z15 is not None and rel(mue_z15, CLAIM["mue_sig"]) <= 1e-6, f"μ/e dev/σ={mue_z15}")
    chk(A, "A6", tau_dev15 is not None and rel(tau_dev15, CLAIM["taumu_dev"]) <= 1e-6, f"τ/μ dev={tau_dev15}")
    chk(A, "A7", tau_z15 is not None and rel(tau_z15, CLAIM["taumu_sig"]) <= 1e-6, f"τ/μ dev/σ={tau_z15}")
    chk(A, "A8", bits_el is not None and bits_slot is not None
        and rel(bits_el, CLAIM["bits_el"]) <= 1e-6 and rel(bits_slot, CLAIM["bits_slot"]) <= 1e-6,
        f"log₂P(60,9)={bits_el}｜log₂P(1496,9)={bits_slot}")

    # ---------- B3/B4: git 出處 ----------
    print("\n[provenance] git log（唯讀）")
    prov = {}
    for k, src in SRC.items():
        rp = os.path.relpath(src, REPO)
        lastc = subprocess.run(["git", "-C", REPO, "log", "-1", "--format=%ci|%H", "--", rp],
                               capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", REPO, "status", "--short", "--", rp],
                               capture_output=True, text=True).stdout.strip()
        prov[k] = {"path": rp, "last_commit": lastc, "uncommitted": dirty}
        print(f"  {k}: last_commit={lastc or '(untracked)'}｜uncommitted={dirty or '-'}")
    docsha = {}
    for name in ("docs/12_n1n2_source_dichotomy.md", "docs/06_r5_complete_achievable_and_nogo.md"):
        rp = os.path.relpath(os.path.join(M26DIR, name), REPO)
        docsha[name] = subprocess.run(["git", "-C", REPO, "log", "-1", "--format=%ci", "--", rp],
                                      capture_output=True, text=True).stdout.strip()
        print(f"  {name}: last_commit={docsha[name] or '(untracked)'}")
    top = subprocess.run(["git", "-C", REPO, "rev-parse", "--show-toplevel"],
                         capture_output=True, text=True)
    print(f"  git toplevel: rc={top.returncode} {top.stdout.strip() or top.stderr.strip()[:120]}")

    # ---------- B5: M26 已存 data vs 本輪重跑 ----------
    print("\n[provenance] M26 data/ 已存 JSON vs 本輪重跑")
    same = {}
    for k, fn in (("07", "07_achievability.json"), ("15", "15_source_dichotomy.json")):
        src = os.path.join(M26DIR, "data", fn)
        dst = os.path.join(DATA, fn)
        rec = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else None
        new = json.load(open(dst, encoding="utf-8")) if os.path.exists(dst) else None
        if rec is not None and new is not None:
            if k == "07":
                a = next(r for r in rec["rows"] if r["ratio"] == "mu/e")
                b = next(r for r in new["rows"] if r["ratio"] == "mu/e")
                pair = (a["best_dev"], b["best_dev"])
                eq = a["best_dev"] == b["best_dev"] and rec.get("sha256") == new.get("sha256")
            else:
                pair = (rec["T_SI"]["mu/e"]["dev"], new["T_SI"]["mu/e"]["dev"])
                eq = rec["T_SI"] == new["T_SI"]
            same[k] = {"recorded": pair[0], "rerun": pair[1], "identical": eq}
            print(f"  {k}: recorded μ/e dev={pair[0]}｜rerun={pair[1]}｜identical={eq}")
        else:
            same[k] = {"recorded": None, "rerun": None, "identical": False}
            print(f"  {k}: 檔案缺失（recorded={rec is not None}, rerun={new is not None}）")
    chk(B, "B5", all(v["identical"] for v in same.values()),
        "M26 data/ 已存 JSON 與本輪重跑逐值相同（表示重現係同一結果，非巧合）")

    # ---------- B6: docs 所載 sha 是否曾出現於 git 歷史 ----------
    print("\n[provenance] docs 所載 sha 是否對應歷史 blob")
    hist = {}
    for k, src in SRC.items():
        rp = os.path.relpath(src, REPO)
        pre, suf = RECORDED_SHA[k]
        commits = subprocess.run(["git", "-C", REPO, "log", "--format=%H|%ci", "-n", "10", "--", rp],
                                 capture_output=True, text=True).stdout.strip().splitlines()
        found = []
        for line in commits:
            h, ci = line.split("|", 1)
            blob = subprocess.run(["git", "-C", REPO, "show", f"{h}:{rp}"],
                                  capture_output=True).stdout
            if not blob:
                continue
            s = hashlib.sha256(blob).hexdigest()
            match = s.startswith(pre) and s.endswith(suf)
            found.append({"commit": h[:10], "date": ci, "sha256": s, "matches_doc": match})
            print(f"  {k} {h[:10]} {ci} sha={s[:12]}…{s[-6:]} doc_match={match}")
        hist[k] = found
    chk(B, "B6", any(any(x["matches_doc"] for x in v) for v in hist.values()),
        "至少一個歷史 blob 對應 docs 所載 sha（判定 doc 係引舊版抑或寫錯）")

    nA = sum(1 for c in A if c["pass"])
    nB = sum(1 for c in B if c["pass"])
    print("\n" + "=" * 96)
    print(f"RESULT A（重現，gating） {nA}/{len(A)} PASS")
    print(f"RESULT B（出處，non-gating） {nB}/{len(B)} clean")
    print("=" * 96)

    out = {"script": "00_reproduction_gate.py",
           "source_sha256": {k: sha256(v) for k, v in SRC.items()},
           "vendor_sha256": {k: sha256(v) for k, v in vend.items()},
           "claim": CLAIM,
           "parsed": {"07_mu_e_dev": dev07, "07_mu_e_dev_over_3sigma": z307, "07_stdout_shown": shown,
                      "15_mu_e_dev": mue_dev15, "15_mu_e_sigma": mue_z15,
                      "15_tau_mu_dev": tau_dev15, "15_tau_mu_sigma": tau_z15,
                      "T_DICH_element_bits": bits_el, "T_DICH_slot_bits": bits_slot},
           "A_reproduction": A, "B_provenance": B, "provenance": prov, "doc_last_commit": docsha,
           "verdict": "PASS" if nA == len(A) else "FAIL"}
    json.dump(out, open(os.path.join(DATA, "00_reproduction_gate.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("[OUT] data/00_reproduction_gate.json")
    sys.exit(0 if nA == len(A) else 1)


if __name__ == "__main__":
    main()