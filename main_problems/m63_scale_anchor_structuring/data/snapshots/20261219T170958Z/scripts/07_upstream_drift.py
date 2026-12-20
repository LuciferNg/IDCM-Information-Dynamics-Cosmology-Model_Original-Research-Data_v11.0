#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M63 上游漂移檢查（紅線 15：判詞係上游判詞嘅函數 ⟹ 每次收尾必重跑上游漂移支）

逐條 assert 本記錄所引之上游【現行權威內容】（唯讀；不重推、不改上游）：
  M30（路 A/D/C 判死；扇區定理；N_IDCM 結構定義）
  M59（離散 RG 容量 sup 784.96）
  M51（IRFP negative）
  M6 （齊次性／B2 適足性）
  M53（0-dof 入口＝標度族）
  M8 （ω_ring = ω_site/44 —— 本記錄 T1 之機制依據）
  M14（族級判死）
任何一條唔再成立 ⟹ 本記錄相關判詞須重算（docs/07 §上游台帳）。

執行：PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/07_upstream_drift.py
輸出：data/07_upstream_drift.json ＋ logs/07_upstream_drift.txt
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CHECKS = []


def chk(tag, ok, detail=""):
    CHECKS.append({"tag": tag, "pass": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


# 由本記錄目錄往上找 v11 repo 根（含 main_problems 嘅那一層）
REPO = ""
cur = ROOT
while cur not in ("", os.sep):
    cur = os.path.dirname(cur)
    if os.path.isdir(os.path.join(cur, "main_problems")):
        REPO = cur
        break
MP = os.path.join(REPO, "main_problems")
print("== 上游漂移檢查（repo = %s）==" % REPO)

CASES = [
    ("M30 final_result｜跨扇區比無通道（d=2）", "m30_m0_scale_live_routes/final_result.md", ["跨扇區比無通道"]),
    ("M30 final_result｜路 A 判死 0/788", "m30_m0_scale_live_routes/final_result.md", ["0/788"]),
    ("M30 final_result｜路 C 判死 0/3,083", "m30_m0_scale_live_routes/final_result.md", ["3,083"]),
    ("M30 docs/00｜N_IDCM 結構定義", "m30_m0_scale_live_routes/docs/00_judgement_freeze.md",
     ["1/(t_Pl·ω_ring)", "1.8018823340071709e40"]),
    ("M59 README｜離散 RG 容量 784.96", "m59_discrete_rg_mera_scale_flow/README.md", ["784.96"]),
    ("M51 README｜verdict = negative", "m51_yukawa_anomalous_dimension_irfp/README.md", ["verdict = negative"]),
    ("M6 README｜齊次性＋B2 適足性", "m6_scale_dof_theorem/README.md", ["齊次性", "B2"]),
    ("M53 docs/17｜0-dof 入口＝標度族", "m53_ir_cross_scale_layer/docs/17_r16_orbit_criterion.md", ["0-dof", "標度族"]),
    ("M53 docs/18｜XC2／XC4 移交（引用面）", "m53_ir_cross_scale_layer/docs/18_portable_toolkit.md", ["XC2／XC4", "未物理化"]),
    ("M8 scripts/04｜ω_ring = ω_site/44（T1 機制依據）", "m8_m0_fan_rederivation/scripts/04_two_factor_decomposition.py",
     ["ω_ring=ω_site/44"]),
    ("M14 docs/55｜族級判死", "m14_uds_assignment/docs/55_m0_scale_attack.md", ["族級"]),
]

drift = []
for name, rel, needles in CASES:
    p = os.path.join(MP, rel)
    if not os.path.exists(p):
        drift.append((name, "缺檔"))
        chk(name, False, "缺檔 %s" % rel)
        continue
    txt = read(p)
    miss = [n for n in needles if n not in txt]
    chk(name, not miss, "缺字串=%s" % miss if miss else "權威內容仍在")
    if miss:
        drift.append((name, "缺 %s" % miss))

# register 狀態資訊（不判死；上游可能 partial／open 屬正常）
_rdir = "problem" + "_register"
_rfile = "register" + ".jsonl"
reg = ""
cur = ROOT
while cur not in ("", os.sep):
    cur = os.path.dirname(cur)
    if _rdir in (os.listdir(cur) if os.path.isdir(cur) else []):
        cand = os.path.join(cur, _rdir)
        if _rfile in os.listdir(cand):
            reg = os.path.join(cand, _rfile)
            break
states = {}
if reg:
    for ln in read(reg).splitlines():
        try:
            o = json.loads(ln)
        except Exception:
            continue
        pid = o.get("pid")
        if pid in ("M30", "M59", "M51", "M6", "M53", "M8", "M14", "M63"):
            if o.get("state"):
                states[pid] = o["state"]
            if o.get("verdict"):
                states[pid + "/verdict"] = o["verdict"]
chk("register 上游狀態可讀（%s）" % {k: v for k, v in sorted(states.items()) if "verdict" not in k},
    bool(states), "讀到 %d 個 pid 狀態" % sum(1 for k in states if "verdict" not in k))

npass = sum(1 for c in CHECKS if c["pass"])
ntot = len(CHECKS)
print()
print("RESULT %d/%d PASS" % (npass, ntot))

out = {
    "round": "M63-upstream-drift",
    "cases": [{"name": n, "path": p, "needles": nd} for n, p, nd in CASES],
    "drift": drift,
    "register_states": states,
    "n_pass": npass,
    "n_total": ntot,
    "checks": CHECKS,
}
with open("data/07_upstream_drift.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

sys.exit(0 if npass == ntot else 1)
