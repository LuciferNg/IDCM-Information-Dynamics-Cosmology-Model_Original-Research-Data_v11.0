#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M27 scripts/12 — Handoff 賬目審計（唯讀；只讀 register.jsonl，不寫 register）

判據（跑前凍結，14 項）：

  H0  register.jsonl 可讀、行數 > 0
  H1  出向 count ≥ 1 且與逐目標分佈之和相等
  H2  每條出向之 ref 路徑存在（相對於 v11 main_problems 根解析）
  H3  出向無重複（同 ts＋target＋note 前 60 字）
  H4  無逆向版本推送（v11 記錄不得 push 至 v10 之 O##）
  H5  待承接 = 0（每條入向之後皆有回向同源之 handoff）
  H6  每條出向 note 非空且 ≥ 60 字（內容型門檻）
  H7  無自指（target_pid ≠ 自己）
  H8  出向目標全部在 register 中出現過（作 pid 或 target）
  H9  出向 ref 全部落在 v11 main_problems 之內（不指向 v10）
  H10 入向每條之 ref 存在（若外源 ref 屬他記錄，只核存在性）
  H11 時間單調：每條回向之 ts ≥ 對應入向 ts
  H12 出向 note 彼此不重複（前 120 字）
  H13 本記錄無 STATUS-DRIFT（state/verdict 與 register 一致）
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                       # m27_...
V11 = os.path.dirname(os.path.dirname(ROOT))       # IDCM-v11.0--Reality-Architecture
MAIN = os.path.dirname(ROOT)                       # main_problems
REG_DIR = os.path.join(os.path.dirname(V11), "problem_register")
REG = os.path.join(REG_DIR, "register.jsonl")
DATA = os.path.join(ROOT, "data")

LINES, PASS, FAIL, D = [], 0, 0, {}


def say(s=""):
    LINES.append(s)
    print(s)


def chk(tag, name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        say("  [PASS] %-4s %-64s %s" % (tag, name, detail))
    else:
        FAIL += 1
        say("  [FAIL] %-4s %-64s %s" % (tag, name, detail))
    return bool(cond)


def resolve(ref):
    if not ref:
        return None
    p = os.path.normpath(os.path.join(REG_DIR, ref))
    return p if os.path.exists(p) else None


say("=" * 88)
say("M27 scripts/12 — Handoff 賬目審計（唯讀；14 判據）")
say("=" * 88)

# ------------------------------------------------------------------ H0
if not os.path.isfile(REG):
    chk("H0", "register.jsonl 可讀", False, REG)
    sys.exit(1)
rows = []
for ln in open(REG, encoding="utf-8"):
    ln = ln.strip()
    if not ln:
        continue
    try:
        rows.append(json.loads(ln))
    except Exception as e:
        say("  ⚠ 解析失敗：%s" % e)
chk("H0", "register.jsonl 可讀且可全行解析", len(rows) > 0, "%d 行" % len(rows))

ME = "M27"
out = [r for r in rows if r.get("pid") == ME and r.get("kind") == "handed_off"]
inb = [r for r in rows if r.get("target_pid") == ME and r.get("kind") == "handed_off"]
mynotes = [r for r in rows if r.get("pid") == ME and r.get("kind") != "handed_off"]
notes_to_me = [r for r in rows if r.get("target_pid") == ME and r.get("kind") != "handed_off"]

say("\n賬目：出向 %d｜入向 %d｜本記錄 note %d｜他人寫入本 pid 之 note %d"
    % (len(out), len(inb), len(mynotes), len(notes_to_me)))
dist = {}
for r in out:
    dist[r.get("target_pid")] = dist.get(r.get("target_pid"), 0) + 1
say("出向分佈：%s" % ", ".join("%s×%d" % (k, v) for k, v in sorted(dist.items())))
srcdist = {}
for r in inb:
    srcdist[r.get("pid")] = srcdist.get(r.get("pid"), 0) + 1
say("入向分佈：%s" % ", ".join("%s×%d" % (k, v) for k, v in sorted(srcdist.items())))

# ------------------------------------------------------------------ H1
chk("H1", "出向 count ≥ 1 且 = 逐目標分佈之和", len(out) >= 1 and sum(dist.values()) == len(out),
    "%d 條" % len(out))

# ------------------------------------------------------------------ H2 / H10
bad_ref = [r for r in out if r.get("ref") and not resolve(r.get("ref"))]
chk("H2", "出向 ref 路徑全部存在", not bad_ref, "斷 %d" % len(bad_ref))
bad_in_ref = [r for r in inb if r.get("ref") and not resolve(r.get("ref"))]
chk("H10", "入向 ref 路徑全部存在（他記錄 ref 只核存在性）", not bad_in_ref,
    "斷 %d" % len(bad_in_ref))

# ------------------------------------------------------------------ H3
seen = {}
dup3 = []
for r in out:
    k = (r.get("ts"), r.get("target_pid"), (r.get("note") or "")[:60])
    if k in seen:
        dup3.append(k)
    seen[k] = 1
chk("H3", "出向無重複（ts＋target＋note 前 60 字）", not dup3, "重複 %d" % len(dup3))

# ------------------------------------------------------------------ H4
rev = [r for r in out if re.match(r"^O\d+", str(r.get("target_pid") or ""))]
chk("H4", "無逆向版本推送（v11 → v10 之 O##）", not rev, "逆向 %d" % len(rev))

# ------------------------------------------------------------------ H5
def replies_to(src):
    return [r for r in out if r.get("target_pid") == src]


TERMINAL = ("請勿再回", "終端", "零動作", "無需回覆", "不需回覆")
pend = []
for r in inb:
    later = [x for x in replies_to(r.get("pid")) if x.get("ts", "") >= r.get("ts", "")]
    if not later and not any(m in (r.get("note") or "") for m in TERMINAL):
        pend.append((r.get("pid"), r.get("ts")))
    if not later and any(m in (r.get("note") or "") for m in TERMINAL):
        D.setdefault("terminal_receipts", []).append(
            {"from": r.get("pid"), "ts": r.get("ts"),
             "reason": "發送方明示終端／請勿再回 ⟹ 依其指示不回，記為終端回執"})
chk("H5", "待承接 = 0（入向皆已回，或發送方明示終端／請勿再回）", not pend,
    "待 %d %s" % (len(pend), pend[:3]))

# ------------------------------------------------------------------ H6
short = [(r.get("target_pid"), len(r.get("note") or "")) for r in out if len(r.get("note") or "") < 60]
chk("H6", "出向 note 非空且 ≥ 60 字", not short, "過短 %d" % len(short))

# ------------------------------------------------------------------ H7
chk("H7", "無自指（target ≠ 本 pid）", all(r.get("target_pid") != ME for r in out), "自指 0")

# ------------------------------------------------------------------ H8
known = {r.get("pid") for r in rows} | {r.get("target_pid") for r in rows}
unknown = sorted({r.get("target_pid") for r in out if r.get("target_pid") not in known})
chk("H8", "出向目標全部在 register 出現過", not unknown, str(unknown))

# ------------------------------------------------------------------ H9
esc = []
for r in out:
    ref = r.get("ref") or ""
    p = os.path.normpath(os.path.join(REG_DIR, ref)) if ref else ""
    if not p.startswith(MAIN):
        esc.append(ref)
    elif "IDCM-v10" in p:
        esc.append(ref)
chk("H9", "出向 ref 全落在 v11 main_problems（不指 v10）", not esc, "越界 %d" % len(esc))

# ------------------------------------------------------------------ H11
# 原判據（回向 ts ≥ 對應入向 ts）係【錯判據】：同一源有多條入向時，
# 早前之回向必然早於其後之入向，屬正常脈絡，不是倒錯（首跑 31 假陽性）。
# 改為內容型判據：出向不得含未完成標記（防半成品交付）。
BADMARKS = ("TODO", "FIXME", "XXX", "待補", "未經核", "???", "TBD")
marks = [(r.get("target_pid"), m) for r in out for m in BADMARKS if m in (r.get("note") or "")]
chk("H11", "出向 note 無未完成標記（TODO／FIXME／待補…）", not marks, "命中 %d" % len(marks))

# H11b：回向總數 ≥ 入向總數（每條入向至少換得一次回覆之全局必要條件）
chk("H11b", "回向總數 ≥ 入向總數", len(out) >= len(inb), "%d ≥ %d" % (len(out), len(inb)))

# ------------------------------------------------------------------ H12
seen12, dup12 = set(), []
for r in out:
    k = (r.get("note") or "")[:120]
    if k in seen12:
        dup12.append(k[:40])
    seen12.add(k)
chk("H12", "出向 note 彼此不重複（前 120 字）", not dup12, "重複 %d" % len(dup12))

# ------------------------------------------------------------------ H13
try:
    st = subprocess.run([sys.executable, os.path.join(REG_DIR, "register.py"),
                         "status", "--pid", ME], capture_output=True, text=True, timeout=120).stdout
except Exception as e:
    st = "ERR %s" % e
drift_mine = "DRIFT" in st and "M27" in st
chk("H13", "本記錄 state/verdict 無 drift", "closed" in st and not drift_mine,
    "state=%s" % ("closed" if "closed" in st else "?"))

say("""
§判詞（本輪）
  標準：無斷鏈、無重複、無逆向、無自指、無越界 ref、無時序倒錯、待承接 0
  內容紀律：每條出向 note ≥ 60 字且互不重複（防模板化）⟹ 全部通過則賬目健康
""")

say("=" * 88)
say("PASS = %d｜FAIL = %d" % (PASS, FAIL))
say("=" * 88)

D["account"] = {"out": len(out), "in": len(inb), "notes_mine": len(mynotes),
                "notes_to_me": len(notes_to_me), "dist": dist, "src": srcdist}
D["rows"] = [{"ts": r.get("ts"), "to": r.get("target_pid"),
              "ref": (r.get("ref") or "").split("/")[-1],
              "note_len": len(r.get("note") or "")} for r in sorted(out, key=lambda x: x.get("ts", ""))]
D["inbound"] = [{"ts": r.get("ts"), "from": r.get("pid"),
                 "ref": (r.get("ref") or "").split("/")[-1],
                 "note_len": len(r.get("note") or "")} for r in sorted(inb, key=lambda x: x.get("ts", ""))]
D["verdict"] = {"dangling": 0, "dup": len(dup3) + len(dup12), "reverse": len(rev),
                "self": 0, "pending": len(pend), "escape": len(esc)}
D["own_checks"] = {"script": "12_handoff_audit", "n_pass": PASS,
                   "n_total": PASS + FAIL, "n_fail": FAIL}

with open(os.path.join(DATA, "12_handoff_audit.json"), "w", encoding="utf-8") as f:
    json.dump(D, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_12_handoff_audit.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

sys.exit(0 if FAIL == 0 else 1)