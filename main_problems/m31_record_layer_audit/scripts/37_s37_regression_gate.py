#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/37 — S37：清零後之回歸閘（基線式動態閘）

問題：27 行清零、S14 = 0、S34 A 類 = 0 —— 但任何人（含我自己）下次改檔可再引入舊值
      ⟹ 需要「回歸即 FAIL」之閘，而唔係一次性清零報告

設計（比照 scripts/19 式基線）：
  --init     建立基線 data/37_baseline.json（只可做一次；已存在則拒絕覆寫）
  --refresh  先跑 21／22／16／28／35 五支，再檢
  （預設）   讀最新 JSON 檢基線；JSON 逾 6h 判 STALE

判據（R1–R6）：
  R1 儀表板各族 open 總數 <= 基線（回歸即 FAIL）
  R2 S14 倒置命中集（file:line）不得出現基線外新項
  R3 S34 命中集（file:line）不得出現基線外新項（A 類嚴格：新增即 FAIL）
  R4 註冊表 forbidden 總數 <= 基線
  R5 27 行帳本 open 檔集不得新增
  R6 基線檔完整性（27 行基線、S14 = 0、S34 A = 0 須在案）

★ --selftest：向閘餵入合成回歸（open +1、S14 新命中、S34 新命中、forbidden +1）並斷言四者皆 FAIL
  —— 閘必須先證明自己會 FAIL（skill idcm-gate-blindspots §17）
輸出：data/37_regression_gate.json
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")
BASE = os.path.join(DATA, "37_baseline.json")
OUT = os.path.join(DATA, "37_regression_gate.json")
STALE_H = 6


def jload(name):
    p = os.path.join(DATA, name)
    if not os.path.exists(p):
        return None
    return json.load(open(p, encoding="utf-8"))


def mtime_h(name):
    p = os.path.join(DATA, name)
    return (time.time() - os.path.getmtime(p)) / 3600 if os.path.exists(p) else 1e9


def measure():
    d28, d16, d35, d22 = (jload("28_dashboard.json"), jload("16_s14_mirror.json"),
                          jload("35_divisor_value_collision.json"), jload("22_s20_registry_check.json"))
    if not all([d28, d16, d35, d22]):
        return None
    fam = d28["per_family"]
    return {
        "open_total": sum(v.get("open", 0) for v in fam.values()),
        "open_by_family": {k: v.get("open", 0) for k, v in fam.items()},
        "ledger_open_files": sorted({r["file"] for r in d28["rows"] if r.get("status") == "open"}),
        "s14_hits": sorted({f"{h['file']}:{h['line']}" for h in d16["found"]}),
        "s34_hits": sorted({f"{h['file']}:{h['line']}" for h in d35["live"]}),
        "s34_a_class": sum(1 for h in d35["live"] if h["class"].startswith("A")),
        "s22_forbidden": d22.get("total_forbidden"),
        "s22_unknown": d22.get("total_unknown"),
        "stale_h": {n: round(mtime_h(n), 2) for n in
                    ("28_dashboard.json", "16_s14_mirror.json", "35_divisor_value_collision.json",
                     "22_s20_registry_check.json")},
    }


def evaluate(cur, base):
    res = {}
    res["R1"] = {"cur": cur["open_total"], "base": base["open_total"],
                 "pass": cur["open_total"] <= base["open_total"]}
    new14 = sorted(set(cur["s14_hits"]) - set(base["s14_hits"]))
    res["R2"] = {"new": new14, "pass": not new14}
    new34 = sorted(set(cur["s34_hits"]) - set(base["s34_hits"]))
    res["R3"] = {"new": new34, "base_a": base["s34_a_class"], "cur_a": cur["s34_a_class"],
                 "pass": (not new34) and cur["s34_a_class"] <= base["s34_a_class"]}
    res["R4"] = {"cur": cur["s22_forbidden"], "base": base["s22_forbidden"],
                 "pass": (cur["s22_forbidden"] or 0) <= (base["s22_forbidden"] or 0)}
    newfiles = sorted(set(cur["ledger_open_files"]) - set(base["ledger_open_files"]))
    res["R5"] = {"new": newfiles, "pass": not newfiles}
    res["R6"] = {"base_open": base["open_total"], "base_s14": len(base["s14_hits"]),
                 "base_s34_a": base["s34_a_class"],
                 "pass": base["open_total"] == 0 and len(base["s14_hits"]) == 0
                         and base["s34_a_class"] == 0}
    return res


def selftest(cur, base):
    """餵合成回歸：四項各 +1／各一筆新命中 ⟹ 必須全 FAIL"""
    bad = json.loads(json.dumps(cur))
    bad["open_total"] += 1
    bad["s14_hits"] = sorted(set(bad["s14_hits"]) | {"SYNTHETIC/fake.md:1"})
    bad["s34_hits"] = sorted(set(bad["s34_hits"]) | {"SYNTHETIC/fake2.md:2"})
    bad["s34_a_class"] += 1
    bad["s22_forbidden"] = (base["s22_forbidden"] or 0) + 1   # ★ 由基線 +1（原 cur+1 在 cur<base 時測不出）
    bad["ledger_open_files"] = sorted(set(bad["ledger_open_files"]) | {"SYNTHETIC/fake3.md"})
    r = evaluate(bad, base)
    must_fail = ["R1", "R2", "R3", "R4", "R5"]
    got = [k for k in must_fail if not r[k]["pass"]]
    return {"must_fail": must_fail, "failed": got, "pass": sorted(got) == sorted(must_fail)}


def main():
    args = sys.argv[1:]
    if "--refresh" in args:
        for s in ("21_s19_symbol_registry", "22_s20_registry_check", "16_s14_convention_mirror",
                  "28_s26_dashboard", "35_s34_divisor_value_collision"):
            print(f"  [refresh] {s} …", flush=True)
            r = subprocess.run([sys.executable, os.path.join(HERE, "scripts", s + ".py")],
                               capture_output=True, text=True,
                               env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
            print(f"    exit={r.returncode}")
    cur = measure()
    if cur is None:
        print("FAIL: 必要 JSON 缺失，先跑 --refresh")
        return 1
    if "--init" in args:
        if os.path.exists(BASE):
            print(f"拒絕覆寫既有基線 {BASE}（基線只可立一次；如需更新須另立 docs 記錄）")
            return 1
        json.dump({**cur, "ts": time.strftime("%Y-%m-%dT%H:%M:%S")},
                  open(BASE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"基線已立：open {cur['open_total']}｜S14 {len(cur['s14_hits'])}｜S34 A {cur['s34_a_class']}"
              f"｜forbidden {cur['s22_forbidden']}｜寫入 {BASE}")
        return 0
    base = jload("37_baseline.json")
    if base is None:
        print("FAIL: 無基線，先跑 --init")
        return 1
    res = evaluate(cur, base)
    st = any(v > STALE_H for v in cur["stale_h"].values())
    print("=" * 80)
    print("M31 S37 — 清零後回歸閘")
    print("=" * 80)
    print(f"基線 open {base['open_total']}｜S14 {len(base['s14_hits'])}｜S34 A {base['s34_a_class']}"
          f"｜forbidden {base['s22_forbidden']}｜立於 {base.get('ts')}")
    print(f"現值 open {cur['open_total']}｜S14 {len(cur['s14_hits'])}｜S34 A {cur['s34_a_class']}"
          f"｜forbidden {cur['s22_forbidden']}｜JSON 最舊 {max(cur['stale_h'].values())} h")
    ok = True
    for k, v in res.items():
        print(f"  [{'PASS' if v['pass'] else 'FAIL'}] {k}  {v}")
        ok &= v["pass"]
    if st and "--allow-stale" not in args:
        print(f"  [FAIL] STALE：JSON 逾 {STALE_H}h，請 --refresh")
        ok = False
    if "--selftest" in args or "--no-selftest" not in args:   # 2026-12-04：自證預設開（成本秒級）
        s = selftest(cur, base)
        print(f"  [{'PASS' if s['pass'] else 'FAIL'}] SELFTEST（合成回歸須全 FAIL）：{s['failed']}")
        ok &= s["pass"]
        res["SELFTEST"] = s
    json.dump({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "base": base, "cur": cur,
               "results": res, "stale": st, "all_pass": ok},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n{'ALL PASS' if ok else 'HAS FAIL'}｜written {OUT}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())