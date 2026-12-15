#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/06 — 判詞裝配（總判）＋ 跨腳本一致性核

只讀 data/00–05，不重算物理量。輸出 data/06_verdict.json（下游 docs/final_result 之單一來源）。
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


def load(n):
    p = os.path.join(DATA, n)
    if not os.path.exists(p):
        return None
    return json.load(open(p))


d = {n: load(f"{n:02d}" + s) for n, s in [
    (0, "_reproduction_gate.json"), (1, "_routes.json"), (2, "_route_A.json"),
    (3, "_route_D_time_anchor.json"), (4, "_route_C_vacuum_bridge.json"),
    (5, "_dof_purity_audit.json")]}

chk("6.1 data/00–05 全部存在", all(v is not None for v in d.values()),
    "".join(str(k) for k, v in d.items() if v is None) or "all")

tot_pass = sum(v["pass"] for v in d.values())
tot_fail = sum(v["fail"] for v in d.values())
chk("6.2 六支腳本合計 0 FAIL", tot_fail == 0, f"pass={tot_pass} fail={tot_fail}")

# 目標量跨檔一致
t0 = d[0]["N_O38"]
chk("6.3 N_O38 跨腳本一致（00 ＝ 02 target）", t0 == d[2]["target"], t0)

# 判詞一致
chk("6.4 A 判死（無身份）", d[2]["verdict_A"].startswith("死"), d[2]["verdict_A"])
chk("6.5 D 判死", d[3]["verdict_D"].startswith("死"), d[3]["verdict_D"])
chk("6.6 C 判死", d[4]["verdict_C"].startswith("死"), d[4]["verdict_C"])
chk("6.7 B/E 只交接（本 M 未推）",
    all(r["owner_cmd"] in ("M26", "M24") for r in d[5]["routes"] if r["id"] in "BE"), "")
chk("6.8 F 生效（殘餘＝外部輸入）",
    any(r["id"] == "F" and "生效" in r["result"] for r in d[5]["routes"]), "")

# 三路判死之獨立證據齊備（每路至少一項結構性核）
ev = {
    "A": {"kinds_exhaustive": any(k["kind"].startswith("K6") for k in d[2]["kinds"]),
          "hits_zero": d[2]["totals"]["hits"] == 0,
          "nearest_dev_min": min(mp_dev["nearest"]["dev"] for mp_dev in d[2]["families"].values())},
    "D": {"blind": d[3]["blindness_max_dM0"] == "0.0", "counts_zero": all(
        v["hits"] == 0 for v in d[3]["counts_vs_families"].values())},
    "C": {"blind": d[4]["blindness_rel"] == "0.0",
          "pow_zero": d[4]["power_family"]["hits"] == 0},
}
chk("6.9 三路證據齊（A：族耗盡＋0命中；D/C：sector 盲＋0命中）",
    all(v.get("kinds_exhaustive") is True and v.get("hits_zero") is True
        for k, v in ev.items() if k == "A")
    and ev["D"]["blind"] and ev["D"]["counts_zero"]
    and ev["C"]["blind"] and ev["C"]["pow_zero"],
    json.dumps(ev, ensure_ascii=False))

residuals = [
    {"code": "ZK1", "item": "K_tree 分形遞歸（MERA；M14 docs/55 §七(ii) 之真身）",
     "route": "M26", "status": "未做；M30 不推（§6.5 ④）"},
    {"code": "ZK2", "item": "M6 B2 之 scope：『dof=1 ⟹ 全部標度比可預言』未覆蓋跨扇區比",
     "route": "M6（register note）", "status": "本輪新增界定；不改他人檔"},
    {"code": "ZK3", "item": "F：M₀ 之外部輸入身份（宇宙學／邊界條件；非譜）",
     "route": "M30 殘餘", "status": "判死後正式殘餘；不得以凑數替代"},
]
overall = {
    "pid": "M30",
    "verdict": "falsified",
    "statement": "「M₀ 標度可由結構推導」之兩活路線（生效六路 A–F）中，A／D／C 三路判死："
                 "A 無算子身份（種類耗盡、0/788 命中、最近梯級差 7.26%）；"
                 "D 時間扇區 ∝1/ω_ring（對 M₀ 盲）且唯一計數 131 非結構；"
                 "C 真空扇區以 M_Pl 為唯一標度（對 M₀ 盲），接駁需可調係數 ⟹ 🔴。"
                 "B 交 M26（已 falsified）、E 交 M24（語言層）。⟹ 走 F：M₀ 含一個外部輸入。",
    "dof_dimensionful": 2,
    "dof_note": "扇區各 1（引力/真空：M_Pl≡ω_ring；質量：M₀）；跨扇區比 N_O38 無結構通道。",
    "residuals": residuals,
    "evidence": ev,
    "own_checks": len(P),
    "totals": {"pass": tot_pass, "fail": tot_fail},
}
json.dump(overall, open(os.path.join(DATA, "06_verdict.json"), "w"), ensure_ascii=False, indent=1)

print("\n▶▶ M30 總判：", overall["verdict"])
print("   A 死（無身份）｜D 死（sector 盲）｜C 死（sector 盲）｜B→M26｜E→M24｜F 生效")
print(f"   合計 {tot_pass} PASS / {tot_fail} FAIL")
print(f"\n=== M30/06 判詞裝配：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
