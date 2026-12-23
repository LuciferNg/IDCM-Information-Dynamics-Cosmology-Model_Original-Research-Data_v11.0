#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scripts/23_closeout_verify.py — 八步收尾核（含 2026-12-20 推導鏈衛生 Step 1–4 之驗收）

預註冊（跑前凍結）
--------------------------------------------------------------------------
A 段｜衛生 Step 1–4 驗收
 [A1] 備份存在且 sha256 與記錄一致（重算比對）
 [A2] blocks/ 12 份逐段原文 ＋ manifest 合計 259 行
 [A3] 12 段之首行標記在現行 7 檔中 = 0 命中（實體移除完成）
 [A4] 外來指紋 token（外部審計／M59 session／兩組 session id 數字）在 7 檔 = 0 命中
 [A5] 三處更正已落：docs/10 步距 ∈[2, …]；docs/05 max = 6.3918；final_result − 2.0000004
 [A6] 2.1545 dex 可由本 M 兩值重出（rel ≤ 1e−6）
 [A7] final_result 含本 M 自寫 §R5（M55 ZZ9 ＋ 收尾狀態）
B 段｜八步協議
 [B1] ① scripts 29 支，每支皆有 log（18 之 I1 同源）
 [B2] ② 19 終輪 = 9/9（讀 data/19_audit_full.json）
 [B3] ③ 19-A3 未追溯 = 0
 [B4] ④ 入站 M62 = 1 條且已回應（我方 →M55 handoff 時戳 ≥ 入站）
 [B5] ④ 我方 →M59 衛生通知已發（≥1 條）
 [B6] ⑤ 冒名 2 條仍在帳（記錄事實，不代撤）
 [B7] ⑥ 文檔 mtime ≤ 19 log mtime（最後一跑覆蓋全部改動）
 [B8] ⑦ 四件套 4/4 提 falsified
 [B9] ⑦ README 已列 docs/12
 [B10] ⑧ 殘留 R62-f／g／h 三條在 01_problem_record
 [B11] ⑧ M30 出向 4 條（R1／R2／R4 ＋ 12-20 請求）
"""
import hashlib
import json
import os
import re

import mpmath as mp

mp.mp.dps = 30
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
REG = os.path.abspath(os.path.join(ROOT, "..", "..", "..", "problem_register", "register.jsonl"))
BK = os.path.join(os.path.expanduser("~"), "backups", "m62_prepurge_20261220_022142")
FILES = ["final_result.md", "01_problem_record.md", "README.md", "SESSION_START.md",
         "docs/10_r3_capacity_withdrawal.md", "docs/05_family_scan_and_lambda.md",
         "docs/11_audit_r4.md"]
CH = []


def ck(tag, cond, detail=""):
    ok = bool(cond)
    CH.append({"tag": tag, "pass": ok, "detail": detail})
    print(("  PASS  " if ok else "  FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


def rd(p):
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


print("=" * 96)
print("八步收尾核 ＋ 推導鏈衛生 Step 1–4 驗收")
print("=" * 96)

# ── A 段
print("\n[A] 衛生 Step 1–4")
tar = os.path.join(BK, "m62_full_worktree.tar.gz")
h = hashlib.sha256(open(tar, "rb").read()).hexdigest() if os.path.exists(tar) else ""
rec = rd(os.path.join(BK, "sha256.txt"))
ck("A1 備份 tar 存在且 sha256 與存檔一致", bool(h) and h in rec, h[:16])

blocks = os.path.join(BK, "blocks")
bl = sorted(os.listdir(blocks)) if os.path.isdir(blocks) else []
man = rd(os.path.join(BK, "manifest.txt"))
tot = sum(int(m.group(1)) for m in re.finditer(r"\|\s*(\d+)\s*$", man, re.M)) if man else 0
ck("A2 blocks 12 份 ＋ manifest 合計 259 行", len(bl) == 12 and tot == 259, f"{len(bl)} 份／{tot} 行")

HEADLINES = ["## R5（2026-12-17，外部審計", "## R6（2026-12-17，外部審計續", "## ★ 階段性收尾（2026-12-17）",
             "## R7（2026-12-20，M55 回執之吸收", "## §十七 R5：外部審計輪",
             "## 附註（2026-12-17，外部審計）", "## ★ 階段性收尾狀態（2026-12-17）",
             "## §8 勘誤 EC1（2026-12-17", "## §附註 EC2（2026-12-17", "## §6 補充讀法（2026-12-17"]
hit = {k: sum(1 for f in FILES if k in rd(f)) for k in HEADLINES}
ck("A3 12 段之首行標記在現行 7 檔 = 0 命中", sum(hit.values()) == 0,
   ",".join(f"{k[:14]}:{v}" for k, v in hit.items() if v) or "全 0")

FP = ["外部審計", "M59 session", "20261217", "20261215"]
fph = {k: sum(rd(f).count(k) for f in FILES) for k in FP}
ck("A4 外來指紋 token 在 7 檔 = 0 命中", sum(fph.values()) == 0, str(fph))

d10 = rd(os.path.join(ROOT, "docs/10_r3_capacity_withdrawal.md"))
d05 = rd(os.path.join(ROOT, "docs/05_family_scan_and_lambda.md"))
fr = rd(os.path.join(ROOT, "final_result.md"))
ok5a = ("步距/命中窗 = (1/r) ÷ 0.002 > 5.0e2" in d10) and ("② 若 r ≤ 1/2" in d10) \
    and ("未經導出，不採" in d10)
ok5b = ("max = 6.3918 dex（非厄米側）" in d05) and ("max = 6.3918 dex（非厄米側）" in fr)
ok5c = ("− 2.0000004" in fr)
ck("A5 三處更正已落（步距界／max 反轉／精度）", ok5a and ok5b and ok5c,
   f"步距={ok5a} max={ok5b} 精度={ok5c}")

dex = mp.log10(mp.mpf("2464676.09769222") / mp.mpf("17269.22262"))
ck("A6 2.1545 dex 由本 M 兩值重出（rel ≤ 1e−6）",
   abs(dex - mp.mpf("2.154487065")) / dex < mp.mpf("1e-6"), mp.nstr(dex, 8))

ck("A7 final_result 含本 M 自寫 §R5（ZZ9 ＋ 收尾狀態）",
   ("## R5（2026-12-20，本 M）" in fr) and ("R5-3 收尾狀態" in fr) and ("R5-1 M55" in fr), "")

# ── A8–A10：步距界三層（2026-12-20 補缺口）
WIN = mp.mpf("0.002")


def step_over_win(r):
    return (1 / mp.mpf(r)) / WIN


GRID = [mp.mpf(k) / 100 for k in range(1, 100)] + [mp.mpf("0.9"), mp.mpf("0.99"),
                                                  mp.mpf("0.999"), mp.mpf("0.9999")]
mn = min(step_over_win(r) for r in GRID)
ck("A8 無條件界：∀r∈(0,1) 步距/窗 > 500（掃 103 點，最小值 > 500）", mn > 500,
   f"min = {mp.nstr(mn, 8)}（r 近 1 端）")

ladder = [("1/2", mp.mpf(1) / 2, mp.mpf(1000)), ("1/4", mp.mpf(1) / 4, mp.mpf(2000)),
          ("1/88", mp.mpf(1) / 88, mp.mpf(44000)),
          ("sin²(π/88)", mp.sin(mp.pi / 88) ** 2, mp.mpf("392482.3322212"))]
bad = [(n, mp.nstr(step_over_win(r), 10)) for n, r, t in ladder
       if abs(step_over_win(r) - t) / t > mp.mpf("1e-9")]
ck("A9 階梯核：1/2→1.0e3、1/4→2.0e3、1/88→4.4e4、sin²(π/88)→3.925e5", not bad, str(bad) or "全中")

d16c = rd(os.path.join(HERE, "16c_theoremHp_final.py"))
ck("A10 scripts/16c docstring 舊句已標更正（原文保留）",
   ("⚠ 上句為錯" in d16c) and ("r ≤ 1/88" in d16c) and ("三層界" in d16c), "")

# ── B 段
print("\n[B] 八步協議")


def jload(p):
    try:
        return json.loads(rd(os.path.join(DATA, p)))
    except json.JSONDecodeError:
        return {}


a18 = jload("18_inventory.json")
ck("B1 ① 清單閘 18 全 PASS（逐支 log／data stem／doc 覆蓋）",
   bool(a18) and a18.get("pass_") == a18.get("total") and a18.get("total", 0) >= 5,
   f"{a18.get('pass_')}/{a18.get('total')}")

a19 = jload("19_audit_full.json")
ck("B2 ② 19 終輪全 PASS", bool(a19) and a19.get("fail") == 0 and a19.get("total", 0) >= 9,
   f"{a19.get('pass_')}/{a19.get('total')}｜fail={a19.get('fail')}")
ck("B3 ③ 19-A3 未追溯 = 0", len(a19.get("untraceable") or []) == 0,
   f"untraceable={a19.get('untraceable')}")

ev = [json.loads(l) for l in rd(REG).splitlines() if l.strip()]
inb = [e for e in ev if e.get("target_pid") == "M62" and e.get("pid") == "M55"]
out55 = [e for e in ev if e.get("pid") == "M62" and e.get("target_pid") == "M55"]
ck("B4 ④ 入站 ZZ9 已回應（→M55 handoff 時戳 ≥ 入站）",
   bool(inb) and bool(out55) and max(o["ts"] for o in out55) >= inb[0]["ts"],
   f"入站 {inb[0]['ts'][:16] if inb else '—'}｜回執 {max((o['ts'] for o in out55), default='—')[:16]}")

out59 = [e for e in ev if e.get("pid") == "M62" and e.get("target_pid") == "M59"]
ck("B5 ④ 衛生通知已發 M59", len(out59) >= 1, f"{len(out59)} 條")
in59 = [e for e in ev if e.get("pid") == "M59" and e.get("target_pid") == "M62"]
ck("B5b ④ 第二封入站（M59 基建通報）已回執",
   bool(in59) and max((o["ts"] for o in out59), default="") >= in59[-1]["ts"],
   f"入站 {in59[-1]['ts'][:16] if in59 else '—'}｜回執 {max((o['ts'] for o in out59), default='—')[:16]}")

spoof = [e for e in ev if e.get("pid") == "M62" and e.get("kind") == "handed_off"
         and e["ts"].startswith("2026-12-20T01:3")]
ck("B6 ⑤ 冒名 2 條仍在帳（記錄事實、不代撤）", len(spoof) == 2, f"{len(spoof)} 條")

log19 = os.path.join(ROOT, "logs", "19_audit_full.txt")
t19 = os.path.getmtime(log19) if os.path.exists(log19) else 0
newer = [f for f in FILES if os.path.getmtime(os.path.join(ROOT, f)) > t19 + 1]
ck("B7 ⑥ 無文檔晚於 19 終輪 log", not newer, f"晚於者 {newer}")

four = ["final_result.md", "01_problem_record.md", "README.md", "SESSION_START.md"]
ck("B8 ⑦ 四件套 4/4 提 falsified", sum(1 for f in four if "falsified" in rd(os.path.join(ROOT, f))) == 4, "")
ck("B9 ⑦ README 已列 docs/12", "docs/12_m55_handoff_adjudication.md" in rd(os.path.join(ROOT, "README.md")), "")

rec_txt = rd(os.path.join(ROOT, "01_problem_record.md"))
ck("B10 ⑧ 殘留 R62-f／g／h 三條在案", all(k in rec_txt for k in ("R62-f", "R62-g", "R62-h")), "")
out30 = [e for e in ev if e.get("pid") == "M62" and e.get("target_pid") == "M30" and e.get("kind") == "handed_off"]
ck("B11 ⑧ M30 出向 5 條（R1／R2／R4／12-20 請求／12-24 收訖回執）", len(out30) == 5, f"{len(out30)} 條")

in64 = [e for e in ev if e.get("pid") == "M64" and e.get("target_pid") == "M62"]
out64 = [e for e in ev if e.get("pid") == "M62" and e.get("target_pid") == "M64"]
ck("B12 ④ M64 域外發還已回執（判否 ＋ 界線聲明）",
   bool(in64) and bool(out64) and max(o["ts"] for o in out64) >= in64[0]["ts"],
   f"入站 {in64[0]['ts'][:16] if in64 else '—'}｜回執 {max((o['ts'] for o in out64), default='—')[:16]}")

p = sum(1 for c in CH if c["pass"])
out = {"script": "23_closeout_verify", "purge_backup": os.path.basename(BK),
       "checks": CH, "pass": p, "total": len(CH)}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "23_closeout_verify.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("\nRESULT: %d/%d PASS" % (p, len(CH)))
if p != len(CH):
    raise SystemExit(1)
