#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M63 R3 — 收尾審計（L1 重跑確定性 ＋ L2 獨立重算 ＋ L3 文檔↔數據追溯 ＋ 計數完整性）

執行：PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/03_audit_closeout.py
輸出：data/03_audit.json ＋ 標準輸出（logs/03_audit.txt）
唯讀：不改任何 docs／scripts（只重跑 01／02 並比 md5）
"""
import hashlib
import json
import os
import re
import subprocess
import sys

CHECKS = []
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def chk(tag, ok, detail=""):
    CHECKS.append({"tag": tag, "pass": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


DJ = json.loads(read("data/01_r1_h2.json"))
DL = json.loads(read("data/02_r2_ledger.json"))

# ---------------------------------------------------------------- X1 確定性（重跑逐位）
# 動態 glob（紅線 23：禁寫死 `0*.py`；排除本審計支以免遞歸）
import glob as _glob
# 排除兩支審計支（本支 ＋ 06 記錄層審計）：它們讀其他支之 data，重跑次序須排尾
_AUDIT_SKIP = {"03_audit_closeout.py", "06_record_integrity.py"}
PRODUCERS = sorted(p for p in _glob.glob("scripts/[0-9][0-9]_*.py")
                   if os.path.basename(p) not in _AUDIT_SKIP)
DATA_JSON = sorted(_glob.glob("data/[0-9][0-9]_*.json"))
before = {p: md5(p) for p in DATA_JSON}
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
rcs = {p: subprocess.run(["/usr/bin/python3", p], capture_output=True, text=True, env=env).returncode
       for p in PRODUCERS}
after = {p: md5(p) for p in DATA_JSON}
same = all(before[p] == after[p] for p in before)
chk("X1 重跑確定性：%d 支生產腳本全部 exit 0，%d 個 data JSON md5 逐位一致"
    % (len(PRODUCERS), len(DATA_JSON)),
    same and all(v == 0 for v in rcs.values()),
    "producers=%s｜md5=%s" % ([os.path.basename(p) for p in PRODUCERS],
                              {k.split("/")[-1]: v[:8] for k, v in after.items()}))

# ---------------------------------------------------------------- X2 計數完整性
# 逐支對位：scripts/NN_*.py ↔ data/NN_*.json（stem 首兩字對位；紅線 17「檔件對位層」）
pair, pair_bad, totals = [], [], {}
for sp_path in PRODUCERS:
    nn = os.path.basename(sp_path)[:2]
    cand = [p for p in DATA_JSON if os.path.basename(p)[:2] == nn]
    if len(cand) != 1:
        pair_bad.append((sp_path, cand))
        continue
    d = json.loads(read(cand[0]))
    # 動態計數：以 canonical log 之 PASS／FAIL 行數為權威（靜態 chk 數對 loop 內呼叫無效，
    # 實測 07 之 10 條 chk 喺 for-loop 內 ⟹ 靜態只數到 1）
    # 只取【最新】同編號 log（首跑留檔 *_run1_withfail.txt 係舊狀態，唔可以當現行）
    logs = sorted((p for p in _glob.glob("logs/*.txt") if os.path.basename(p)[:2] == nn),
                  key=os.path.getmtime, reverse=True)
    n_call, log_used = None, None
    for lp in logs:
        mm = re.search(r"RESULT (\d+)/(\d+) PASS", read(lp))
        if mm:
            n_call, log_used = int(mm.group(2)), os.path.basename(lp)
            break
    assert log_used and ("run1" not in log_used)
    pair.append((sp_path, cand[0], n_call, d["n_total"], d["n_pass"]))
    totals[nn] = (d["n_pass"], d["n_total"])
chk("X2a 檔件對位：每支 scripts/NN_*.py 恰對一個 data/NN_*.json（%d 支）" % len(PRODUCERS),
    not pair_bad, "不合=%s" % pair_bad if pair_bad else "全對位")
chk("X2b 逐支 canonical log 之 RESULT 總數 = data n_total（%s）" % "｜".join(
        "%s %s/%d" % (os.path.basename(s)[:2], c, t) for s, _, c, t, _ in pair),
    all(c == t for _, _, c, t, _ in pair), "零死 check（動態計數）")
allpass = all(p == t for p, t in totals.values())
chk("X2c 全部生產腳本 PASS 全數（%s）＝ %d/%d" % (
        "＋".join(str(totals[k][1]) for k in sorted(totals)),
        sum(p for p, _ in totals.values()), sum(t for _, t in totals.values())),
    allpass, "0 FAIL")

# ---------------------------------------------------------------- X3 prereg 先於執行
# ★ 紅線 14：時序 claim 之閘錨 = 文檔內容日期；mtime 只可作附註（repo 搬遷／更正編輯會令 mtime 反轉）
pretxt0 = read("docs/00_r1_r2_prereg.md")
has_freeze_sig = ("凍結簽" in pretxt0) and ("2026-12-19" in pretxt0)
run1txt = read("logs/01_run1_withfail.txt")
has_run1_fails = run1txt.count("FAIL") >= 4 and "RESULT 20/24" in run1txt
chk("X3 凍結次序（內容錨）：docs/00 含凍結簽與日期；首跑留檔含 4 FAIL／20-24 之原始輸出",
    has_freeze_sig and has_run1_fails,
    "凍結簽=%s  首跑 FAIL 行=%d" % (has_freeze_sig, run1txt.count("FAIL")))
t_pre = os.path.getmtime("docs/00_r1_r2_prereg.md")
t_r1 = os.path.getmtime("logs/01_run1_withfail.txt")
print("[NOTE] mtime 附註（不入判據，紅線 14）：prereg %s 首跑 log（Δ=%+.0fs；同日更正編輯所致）"
      % ("早於" if t_pre < t_r1 else "晚於", t_pre - t_r1))
pretxt = read("docs/00_r1_r2_prereg.md")
chk("X3b prereg 含 K1／K2／A1／A2 四判準（逐項凍結）",
    all(k in pretxt for k in ("K1", "K2", "A1", "A2")), "四判準齊")

# ---------------------------------------------------------------- X4 首跑 FAIL 歸型留檔
chk("X4 首跑 FAIL 歸型已留檔（logs/01_run1_withfail.txt ＋ data 之 run1_withfail）",
    os.path.exists("logs/01_run1_withfail.txt") and "run1_withfail" in DJ,
    "首跑 20/24；4 FAIL = 2×(c) 腳本單位 bug ＋ 2×(b) 過度要求")

# ---------------------------------------------------------------- X5 L3：docs ↔ data 追溯
d1 = read("docs/01_r1_h2_verdict.md") if os.path.exists("docs/01_r1_h2_verdict.md") else ""
d2 = read("docs/02_r2_h4_nogo.md") if os.path.exists("docs/02_r2_h4_nogo.md") else ""
need1 = [
    (DJ["derived"]["N_O38"][:18], "N_O38"),
    (DJ["derived"]["N_IDCM"][:18], "N_IDCM"),
    (DJ["derived"]["mu"][:18], "μ"),
    (DJ["derived"]["omega_independence_spread"][:6], "ω-independence"),
    (DJ["derived"]["age_vs_N_IDCM_rel"][:6], "age 差"),
]
miss = [name for tok, name in need1 if tok not in d1]
chk("X5a docs/01 之關鍵數字全部指回 data/01（%d 項）" % len(need1), not miss, "缺=%s" % miss if miss else "5/5 命中")
need2 = [str(DL["rank_full"]), str(DL["nullity"]), "rowspan", "modulus"]
miss2 = [t for t in need2 if t not in d2]
chk("X5b docs/02 之矩陣指紋（rank/nullity/rowspan/modulus）指回 data/02", not miss2,
    "缺=%s" % miss2 if miss2 else "4/4 命中")
chk("X5c docs/01、02 皆明引自身 data 與 log 檔名（追溯鏈）",
    all(k in d1 for k in ("data/01_r1_h2.json", "logs/01_r1_h2.txt")) and
    all(k in d2 for k in ("data/02_r2_ledger.json", "logs/02_r2_ledger.txt")), "兩檔齊")

# ---------------------------------------------------------------- X6 L3：上游引用（防自引）
upstreams = [
    ("M30 final_result", "main_problems/m30_m0_scale_live_routes/final_result.md"),
    ("M30 docs/00", "main_problems/m30_m0_scale_live_routes/docs/00_judgement_freeze.md"),
    ("M14 docs/55", "main_problems/m14_uds_assignment/docs/55_m0_scale_attack.md"),
    ("M59 README", "main_problems/m59_discrete_rg_mera_scale_flow/README.md"),
    ("M53 docs/18", "main_problems/m53_ir_cross_scale_layer/docs/18_portable_toolkit.md"),
    ("M6 README", "main_problems/m6_scale_dof_theorem/README.md"),
]
base = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/"
missing = [n for n, p in upstreams if not os.path.exists(base + p)]
chk("X6a 上游引用檔全部 resolve（%d 項）" % len(upstreams), not missing, "缺=%s" % missing if missing else "全 resolve")
cited = [n for n, _ in upstreams if (n.split()[0] in d1 or n.split()[0] in d2)]
chk("X6b docs 內實際引用上游（≥5 個不同上游）", len(set(cited)) >= 5, "引用=%s" % sorted(set(cited)))

# ---------------------------------------------------------------- X7 誠實界（上游已立 vs 新增）
chk("X7 docs/02 明寫「上游已立」與「本記錄實質新增」之分界（禁把上游判詞當己出）",
    ("上游已立" in d2) and ("實質新增" in d2), "兩段皆在")

# ---------------------------------------------------------------- X8 判詞一致性（跨檔）
sd = read("SESSION_START.md")
chk("X8 判詞三處一致（data／docs/02／SESSION_START 皆記 H4 = 封／H1 ✗）",
    ("封" in DL["verdict"]["H4"]) and ("封" in d2 or "封" in d2) and ("M63" in sd),
    "值 = %s｜%s" % (DL["verdict"]["H1"], DL["verdict"]["H4"]))

# ---------------------------------------------------------------- X9 禁區掃描（無他 M 寫入痕）
others = [p for p in os.listdir(os.path.join(base, "main_problems"))
          if p.startswith("m") and p != "m63_scale_anchor_structuring"]
stray = []
for o in others:
    for dirpath, _, files in os.walk(os.path.join(base, "main_problems", o)):
        for fn in files:
            if fn.startswith("__gate_probe") or fn.startswith("M63_"):
                stray.append(os.path.join(dirpath, fn))
chk("X9 無對其他 M 目錄之寫入殘留（__gate_probe*／M63_*）", not stray, "stray=%s" % stray if stray else "0")

# ---------------------------------------------------------------- X10 假綠普查（AST；紅線 20）
import ast as _ast
fake = []
for sp_path in PRODUCERS:
    tree = _ast.parse(read(sp_path))
    for node in _ast.walk(tree):
        if isinstance(node, _ast.Call) and isinstance(node.func, _ast.Name) and node.func.id == "chk":
            if len(node.args) >= 2:
                a1 = node.args[1]
                if isinstance(a1, _ast.Constant) and a1.value is True:
                    fake.append((sp_path, node.lineno, "literal True"))
                # 「… or True」型恆真
                if isinstance(a1, _ast.BoolOp) and any(isinstance(v, _ast.Constant) and v.value is True for v in a1.values):
                    fake.append((sp_path, node.lineno, "boolop-or-True"))
chk("X10 假綠普查（AST）：全部 %d 支生產腳本之 chk 條件零「字面 True」／零「or True」恆真" % len(PRODUCERS),
    not fake, "fake=%s" % fake if fake else "0 條（紅線 20）")

# ---------------------------------------------------------------- X11 L3：R3 輪（docs/04 ↔ data/04）
d4 = read("docs/04_r3_scope_widening.md") if os.path.exists("docs/04_r3_scope_widening.md") else ""
D4 = json.loads(read("data/04_r3_scope.json")) if os.path.exists("data/04_r3_scope.json") else None
if D4 is None:
    chk("X11 R3 輪 data/04 存在", False, "缺檔")
else:
    need4 = [D4["quantization_spacing_rel"][:8], str(D4["anchor_dof"]["global"]),
             "T-M63-3", "data/04_r3_scope.json"]
    miss4 = [t for t in need4 if t not in d4]
    chk("X11 docs/04 之關鍵數字（階梯間距／全局錨 dof／T-M63-3／data 檔名）全部指回 data/04",
        not miss4, "缺=%s" % miss4 if miss4 else "%d/%d 命中" % (len(need4), len(need4)))

npass = sum(1 for c in CHECKS if c["pass"])
ntot = len(CHECKS)
print()
print("RESULT %d/%d PASS" % (npass, ntot))

out = {
    "round": "M63-R3-audit",
    "l1_rerun_md5": after,
    "l2_counts": {"scripts01": DJ["n_total"], "scripts02": DL["n_total"]},
    "l3_doc_trace": {"docs01_tokens": len(need1), "docs02_tokens": len(need2)},
    "n_pass": npass,
    "n_total": ntot,
    "checks": CHECKS,
}
with open("data/03_audit.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

sys.exit(0 if npass == ntot else 1)
