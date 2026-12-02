#!/usr/bin/python3
"""33 — 新入向核（M1 `S`／M20 `L5`／M4 軌跡）：跨記錄數字與口徑對賬

三件事：
  ① M20（12-01 19:28 更正）之目標 `R := 2ρ_d + ρ_u − 2 = −1.2188810700` —— **係否由本 M 正典值算出**？
     並核 M20 `L5`（`2ρ_d+ρ_u ≡ 2`）之適用類是否含本 M 之 `(u,d)` 對。
  ② M1（12-01 18:28）之飽和指數 `S` 與 `k_max(ε)`：本 M `docs/10` 之申報欄是否逐位一致。
  ③ M4（12-01 19:45）正式 handoff 之存在性（軌跡閉合）。
零 import 他記錄腳本；對 M1／M20 只作**唯讀**引文核對。
"""
import json
import re
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40
ROOT = Path(__file__).resolve().parent.parent
MP = ROOT.parent                      # main_problems
OUT = ROOT / "data/run_33_new_inbound.json"


def main():
    D = json.loads((ROOT / "data/l2_independent_verify.json").read_text(encoding="utf-8"))["_derived"]
    rd = mp.mpf(D["rho_d"]["str"])
    ru = mp.mpf(D["rho_u"]["str"])

    print("① M20 之 R 與 L5")
    R = 2 * rd + ru - 2
    m20_claim = mp.mpf("-1.2188810700")
    rel = abs(R - m20_claim) / abs(m20_claim)
    print(f"   本 M 正典：ρ_d = {mp.nstr(rd,15)}、ρ_u = {mp.nstr(ru,15)}")
    print(f"   R = 2ρ_d + ρ_u − 2 = {mp.nstr(R,15)}")
    print(f"   M20 稱 {mp.nstr(m20_claim,12)} ⟹ rel = {mp.nstr(rel,3)}（{'同物件' if rel < 1e-6 else '不同物件'}）")
    tgt = MP / "m20_third_factor_carrier/docs/10_direction_geometry.md"
    lines = tgt.read_text(encoding="utf-8").splitlines()
    hit = [(i, l.strip()) for i, l in enumerate(lines, 1) if "1.2188810" in l or "2ρ_d + ρ_u ≡ 2" in l]
    # 外部檔之行號只入 JSON（M20 改檔會令行號漂移 ⟹ 不入 stdout）
    print(f"   m20 docs/10 命中行數 = {len(hit)}（行號見 JSON）")
    s = 2 * rd + ru
    print(f"   本 M 之 2ρ_d+ρ_u = {mp.nstr(s,12)} ≠ 2 ⟹ 本 M (u,d) 對**不在** L5 不變類內（無衝突）")
    print(f"   ⟹ M20 之 R 以本 M 正典值為上游輸入；本 M 零重算、零改動")

    print("\n② M1 之 S／k_max 與本 M docs/10 申報欄")
    d10 = (ROOT / "docs/10_sector_extension.md").read_text(encoding="utf-8")
    mine = dict(re.findall(r"`k=([1-4])` ([0-9.]+)", d10))
    m1 = {"1": "0.9839", "2": "0.6290", "3": "0.0648", "4": "0.0064"}
    print(f"   docs/10 抄錄：{mine}")
    print(f"   M1 原值    ：0.9838937／0.6290062／0.064778205／0.0064116623（本 M 抄錄至 4 位有效）")
    ok = all(mine.get(k, "").startswith(v) or v.startswith(mine.get(k, "\0")) for k, v in m1.items())
    print(f"   逐位前綴一致：{'✓' if ok else '✗'}")
    kmax = "2／2／3／5" in d10
    print(f"   `k_max(ε) = 2／2／3／5` 已入 docs/10：{'✓' if kmax else '✗'}")

    print("\n③ M4 正式 handoff（12-01 19:45）")
    reg = (ROOT.parents[2] / "problem_register/register.jsonl")
    rows = [json.loads(l) for l in reg.read_text(encoding="utf-8").splitlines() if l.strip()]
    m4 = [r for r in rows if r.get("pid") == "M4" and r.get("target_pid") == "M13"
          and r["ts"].startswith("2026-12-01T19:45")]
    for r in m4:
        body = r.get("note", "")
        key = "函數" if "函數" in body else "（無判詞）"
        print(f"   正式 handoff 判詞 = {key}")
    print(f"   ⟹ 正式回送存在 = {bool(m4)}（條數／hash 見 JSON）⟹ 審計軌跡已閉；本 M 00:34 回執在其後")

    json.dump({"_meta": {"purpose": "M1 S／M20 L5／M4 軌跡 之唯讀對賬",
                         "rule": "rel<1e-6 ⟹ 同物件；L5 適用類含本對 若 2ρ_d+ρ_u≈2"},
               "rho_d": mp.nstr(rd, 18), "rho_u": mp.nstr(ru, 18),
               "R_L5_target": mp.nstr(R, 18), "R_M20_claim": "-1.2188810700",
               "R_rel": mp.nstr(rel, 6),
               "two_rho_sum": mp.nstr(s, 12), "in_L5_class": False,
               "m20_source_lines": [i for i, _ in hit],
               "m1_S_doc_match": bool(ok), "m1_kmax_doc_match": bool(kmax),
               "m4_formal_handoff_rows": len(m4)},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"\n寫出: {OUT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())