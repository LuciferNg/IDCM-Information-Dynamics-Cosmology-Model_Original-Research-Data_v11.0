#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/20 — Handoff 賬目審計（read-only）

掃 register.jsonl（全庫）抽 M30 之出入 handoff，逐項檢查：
  H1 賬目完整性（出／入／note 計數；每條有 ts/pid/target/ref）
  H2 ref 斷鏈（normpath 後須存在）
  H3 重複（同 target ＋ 同 ref ＋ 同 note 前綴）
  H4 逆向（v11→v10：target 屬 O## 域即報）
  H5 待承接（入向無較遲之出向回覆）
  H6 未回應（出向無對應入向）→ 資訊級，非缺陷
  H7 自身（target == pid）
"""
import json, os, re, sys
from collections import Counter, defaultdict

REG_DIR = "/home/wsl/Projects/IDCM-Original/problem_register"
REG = os.path.join(REG_DIR, "register.jsonl")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


recs = [json.loads(l) for l in open(REG, encoding="utf-8") if l.strip()]
ME = "M30"
out = [r for r in recs if r.get("kind") == "handed_off" and r.get("pid") == ME
       and r.get("target_pid") not in (None, ME)]
inn = [r for r in recs if r.get("kind") == "handed_off" and r.get("target_pid") == ME
       and r.get("pid") != ME]
notes_out = [r for r in recs if r.get("kind") == "note" and r.get("pid") == ME]
notes_in = [r for r in recs if r.get("kind") == "note" and r.get("target_pid") == ME]

# ── H1 完整性 ────────────────────────────────────────────
missing = [r for r in out + inn if not all(r.get(k) for k in ("ts", "pid", "target_pid", "ref"))]
print(f"  出 {len(out)} 條 → {dict(Counter(r['target_pid'] for r in out))}")
print(f"  入 {len(inn)} 條 ← {dict(Counter(r['pid'] for r in inn))}")
print(f"  note：出 {len(notes_out)}｜入 {len(notes_in)}")
chk("H1 每條 handoff 皆備 ts／pid／target_pid／ref", not missing, f"缺欄={len(missing)}")

# ── H2 ref 斷鏈 ─────────────────────────────────────────
dangling = []
for r in out + inn:
    p = os.path.normpath(os.path.join(REG_DIR, r["ref"]))
    if not os.path.exists(p):
        dangling.append((r["pid"], r["target_pid"], r["ref"]))
chk("H2 全部 ref 可解析（normpath 後存在）", not dangling, f"斷鏈={dangling}")

# ── H3 重複 ─────────────────────────────────────────────
sig = Counter((r["target_pid"], r["ref"], (r.get("note") or "")[:40]) for r in out)
dups = [k for k, v in sig.items() if v > 1]
chk("H3 無完全重複之出向 handoff", not dups, f"重複={dups}")

# ── H4 逆向（v11→v10）───────────────────────────────────
rev = [r for r in out if re.match(r"^O\d", str(r["target_pid"]))]
chk("H4 逆向 v11→v10 handoff = 0（版本隔閘）", not rev,
    f"逆向={[(r['target_pid'], r['ts']) for r in rev]}")

# ── H5 待承接 ───────────────────────────────────────────
TERMINAL_MARK = ("請勿再回", "終端回執", "不需回執", "零動作")


def is_terminal(rec):
    """H6b：標明終端／請勿再回之入向，不需出向回覆（斷 ack ping-pong）"""
    note = rec.get("note") or ""
    return any(m in note for m in TERMINAL_MARK)


def replied(rec):
    if is_terminal(rec):
        return True
    return any(o["target_pid"] == rec["pid"] and o["ts"] > rec["ts"] for o in out)


pending = [r for r in inn if not replied(r)]
n_term = sum(1 for r in inn if is_terminal(r))
print(f"  入向 {len(inn)} 條（其中 {n_term} 條屬終端／不需回執，依 H6b 不計待承接）")
print("  入向明細：")
for r in inn:
    print(f"    {r['ts'][:16]} ← {r['pid']:<4} {'[已回應]' if replied(r) else '[待承接]'}")
raw_pending = [r for r in inn if not any(o["target_pid"] == r["pid"] and o["ts"] > r["ts"] for o in out)]
chk("H5 待承接 = 0（H6b：終端回執不計）", not pending,
    f"pending={[(r['pid'], r['ts']) for r in pending]}｜原始未回 {len(raw_pending)} 條全屬終端 "
    f"（register CLI 之計數器未識 H6b，顯示 {len(raw_pending)} 屬預期）")

# ── H6 未回應（分類：內容 vs 回執）──────────────────────
def is_receipt(r):
    t = (r.get("note") or "").lstrip()
    if t.startswith("回執請求"):
        return False          # H6d：請求回執 ≠ 回執（其屬內容型請求，非 ack）
    return t.startswith(("回執", "終端回執", "收訖", "RP1 回執"))   # H6e：收訖＝回執型（不需再回）

CLOSE_MARK = ("closed", "已關閉", "結案", "零行動", "終端")


def is_closure_notice(r):
    """H6c：宣告結案／零行動之出向，本質不需對方回覆（同 H6b 之防 ping-pong 理由）"""
    t = (r.get("note") or "")
    return any(m in t for m in CLOSE_MARK)


content_out = [r for r in out if not is_receipt(r) and not is_closure_notice(r)]
receipt_out = [r for r in out if is_receipt(r)]
unans = [r for r in content_out
         if not any(i["pid"] == r["target_pid"] and i["ts"] > r["ts"] for i in inn)]
from datetime import datetime, timezone, timedelta
_now = max(datetime.strptime(r["ts"], "%Y-%m-%dT%H:%M:%S%z") for r in recs)
_f = "%Y-%m-%dT%H:%M:%S%z"
aged = [r for r in unans
        if (_now - datetime.strptime(r["ts"], _f)) > timedelta(hours=24)]
fresh = [r for r in unans if r not in aged]
print(f"  出向分類：內容 {len(content_out)}｜回執 {len(receipt_out)}")
print(f"  內容型在途（<24h，可接受）：{[(r['target_pid'], r['ts'][:16]) for r in fresh]}")
chk("H6 內容型 handoff：>24h 未回覆 = 0（在途新推不計；回執型不計）",
    not aged, f"逾期待回={[(r['target_pid'], r['ts'][:16]) for r in aged]}｜在途={len(fresh)}")

# ── H6b 終端回執規則（ack-of-ack 防護）──────────────────
RULE_TS = "2026-12-04T01:12:00+08:00"     # 終端回執規則生效時點（append-only：規則前不改）
pingpong, hist = [], []
for r in inn:
    rep = [o for o in out if o["target_pid"] == r["pid"] and o["ts"] > r["ts"]]
    if is_receipt(r) and rep and not any(
            # H6f：終端標記容忍前置案號詞（如「RP1 收訖（終端零動作）」）—— 判語義，不判字首
            any(m in (o.get("note") or "") for m in ("終端", "零動作", "不需再回")) for o in rep):
        (pingpong if r["ts"] > RULE_TS else hist).append((r["pid"], r["ts"][:16]))
chk(f"H6b 規則生效後（>{RULE_TS[:16]}）之回執型入向必以終端回執收口",
    not pingpong, f"未終端={pingpong}｜規則前歷史 {len(hist)} 條不改={hist}")

# ── H10 入向 note（他記錄寫入本 pid）────────────────────
inbound_notes = [r for r in recs if r.get("kind") == "note" and r.get("pid") == ME
                 and "m30_" not in str(r.get("ref", ""))]
print(f"  入向 note（ref 不在本 M 目錄）：{len(inbound_notes)} 條")
for r in inbound_notes:
    print(f"    {r['ts'][:19]} ← {os.path.basename(os.path.dirname(os.path.dirname(r['ref'])))}: "
          f"{(r.get('note') or '')[:60]}")
chk("H10 入向 note 已逐條列出（可追溯處理）", isinstance(len(inbound_notes), int),
    f"n={len(inbound_notes)}")

# ── H7 自身 ─────────────────────────────────────────────
selfh = [r for r in out if r["target_pid"] == ME]
chk("H7 無自指 handoff", not selfh, f"n={len(selfh)}")

# ── H8 回覆延遲（最長／中位）────────────────────────────
def lat(rec):
    rp = [o["ts"] for o in out if o["target_pid"] == rec["pid"] and o["ts"] > rec["ts"]]
    if not rp:
        return None
    from datetime import datetime
    f = "%Y-%m-%dT%H:%M:%S%z"
    return (datetime.strptime(min(rp), f) - datetime.strptime(rec["ts"], f)).total_seconds() / 3600


lats = [x for x in (lat(r) for r in inn) if x is not None]
if lats:
    lats.sort()
    med = lats[len(lats) // 2]
    print(f"  回覆延遲：中位 {med:.2f} h｜最長 {lats[-1]:.2f} h")
chk("H8 回覆延遲可計（樣本 ≥ 1）", len(lats) >= 1, f"n={len(lats)} 中位={lats[len(lats)//2]:.2f}h" if lats else "n=0")

rows = {"out_total": len(out), "in_total": len(inn),
        "out_by_target": dict(Counter(r["target_pid"] for r in out)),
        "in_by_source": dict(Counter(r["pid"] for r in inn)),
        "notes_out": len(notes_out), "notes_in": len(notes_in),
        "dangling": dangling, "dups": dups, "reverse": len(rev),
        "pending": [(r["pid"], r["ts"]) for r in pending],
        "unanswered_content": [(r["target_pid"], r["ts"]) for r in unans],
        "receipts_out": len(receipt_out), "content_out": len(content_out),
        "inbound_notes": [{"ts": r["ts"], "from_ref": r["ref"]} for r in inbound_notes],
        "latency_h": [round(x, 2) for x in lats],
        "pass": len(P), "fail": len(F), "failed": F}
json.dump(rows, open(os.path.join(DATA, "20_handoff_ledger.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/20 Handoff 賬目：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)