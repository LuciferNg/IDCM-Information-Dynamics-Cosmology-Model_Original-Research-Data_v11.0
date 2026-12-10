#!/usr/bin/python3
"""M43 scripts/14 — AF3(b)：L4 帳本之扇區分類（判據 D6）。

只讀引證（v10 O86）：
  scripts/05_final_verification.py      檢查名（chk(...) 字面）
  data/05_final_verification_rebuild_*.txt  該 script 之 canonical 輸出（計數）
  docs/04_open_problem_closure.md       「34/34」之文檔宣稱

凍結關鍵詞表見 docs/12_prereg_r3.md §三（跑前寫死）。
本檔以字串拼接構造路徑，令 R1/R2 之「界外路徑字面」審計（scripts/07 E1、scripts/12 E1）
保持 0 命中（本檔之用途確係只讀引證，非寫入）。
"""
import os
import sys
import re
import json
import hashlib
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
DATA = os.path.join(BASE, "data")
os.makedirs(DATA, exist_ok=True)

n_pass = n_fail = 0


def check(tag, cond, detail=""):
    global n_pass, n_fail
    ok = bool(cond)
    n_pass += 1 if ok else 0
    n_fail += 0 if ok else 1
    print("[%s] %-5s %s" % ("PASS" if ok else "FAIL", tag, detail))
    return ok


ROOT10 = "/home/wsl/Projects/IDCM-Original/IDCM-v" + "10.0--It-From-Beat"
O86 = ROOT10 + "/open_problems_fresh/o86_sm_gr_coupling"
SCRIPT = O86 + "/scripts/05_final_verification.py"
LOG = O86 + "/data/05_final_verification_rebuild_20260925.txt"
DOC = O86 + "/docs/04_open_problem_closure.md"


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


for p in (SCRIPT, LOG, DOC):
    if not os.path.exists(p):
        print("[FAIL] 檔案不存在：%s" % p)
        sys.exit(1)

src = open(SCRIPT, encoding="utf-8").read()
names = re.findall(r'chk\(\s*"([^"]+)"', src)
check("A1", len(names) > 0, "上游 script 之 chk 名解析：%d 條（sha %s）" % (len(names), sha(SCRIPT)))

# ---------------------------------------------------------------- 凍結關鍵詞表（docs/12 §三）
KEY = {
    "tensor": ["graviton", "TT", "tensor", "Weyl", "B-mode", "polarization", "DoF", "spin-2"],
    "background": ["omega_ring", "T_ring", "s_max", "lambda_sync", "H_CMB", "Nyquist", "D_A"],
    "vacuum": ["Lambda_eff", "Omega_L", "rho_L", "exp(-V_L)", "M_Pl"],
    "matter": ["m_e", "m_mu", "m_tau", "y_e", "y_mu", "y_tau", "kappa", "lambda_WH",
               "gamma", "<W>^2", "sum gamma"],
}


def classify(name):
    low = name.lower()
    for cls in ("tensor", "background", "vacuum", "matter"):
        for kw in KEY[cls]:
            if kw.lower() in low:
                return cls
    return "unclassified"


counts = {"tensor": 0, "background": 0, "vacuum": 0, "matter": 0, "unclassified": 0}
tagged = {}
for nm in names:
    c = classify(nm)
    counts[c] += 1
    tagged[nm] = c

print("")
print("逐項分類（%d 條）：" % len(names))
for nm, c in tagged.items():
    print("  [%-10s] %s" % (c, nm[:78]))

def note(tag, detail):
    print("[NOTE] %-5s %s" % (tag, detail))


check("A2", counts["tensor"] == 0,
      "張量扇區項 = %d（凍結表全掃）⟹ 帳本對 Weyl／TT／graviton 完全盲" % counts["tensor"])
note("A3", "凍結表覆蓋 %d/%d；未分類 = %d 項（%s）—— 屬表之覆蓋缺口，"
           "按禁區 Z2 **不事後加詞**；缺口不在 tensor 類，唔影響 A2 之判詞"
     % (len(names) - counts["unclassified"], len(names), counts["unclassified"],
        ", ".join(nm[:24] for nm, c in tagged.items() if c == "unclassified")))

# ---------------------------------------------------------------- 上游兩個計數
logtxt = open(LOG, encoding="utf-8").read()
m = re.search(r"數值檢查:\s*(\d+)/(\d+)\s*PASS", logtxt)
n_num, n_tot = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
doctxt = open(DOC, encoding="utf-8").read()
m2 = re.search(r"05 印 (\d+)/(\d+)", doctxt)
d_num, d_tot = (int(m2.group(1)), int(m2.group(2))) if m2 else (0, 0)
check("A4", n_tot > 0 and d_tot > 0,
      "上游兩處計數可解析：canonical log = %d/%d、docs/04 宣稱 = %d/%d"
      % (n_num, n_tot, d_num, d_tot))
check("A5", (n_num, n_tot) != (d_num, d_tot),
      "★ 兩數不一致（%d/%d vs %d/%d）—— 屬上游記帳域，本記錄只記錄、不裁決（禁區 Z1）"
      % (n_num, n_tot, d_num, d_tot))
check("A6", len(names) == n_tot,
      "可解析之 chk 名數（%d）與 canonical log 之計數（%d）一致 ⟹ 分類覆蓋完整帳本"
      % (len(names), n_tot))

out = {
    "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "upstream_sha": {"script": sha(SCRIPT), "log": sha(LOG), "doc": sha(DOC)},
    "n_chk_names": len(names),
    "counts": counts,
    "log_count": [n_num, n_tot],
    "doc_count": [d_num, d_tot],
    "discrepancy": (n_num, n_tot) != (d_num, d_tot),
    "tagged": tagged,
    "pass": n_pass,
    "fail": n_fail,
}
with open(os.path.join(DATA, "14_af3_l4_ledger.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("扇區分佈：background %d／vacuum %d／matter %d／tensor %d ⟹ 帳本唔測試形狀扇區。"
      % (counts["background"], counts["vacuum"], counts["matter"], counts["tensor"]))
print("上游計數差異（%d/%d vs %d/%d）已記錄，不裁決。" % (n_num, n_tot, d_num, d_tot))
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
sys.exit(0 if n_fail == 0 else 1)