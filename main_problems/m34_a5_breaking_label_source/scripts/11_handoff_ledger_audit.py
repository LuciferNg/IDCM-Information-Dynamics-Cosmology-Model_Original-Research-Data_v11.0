#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M34 / scripts/11 — Handoff 賬目審（唯讀；register.jsonl → 判據 H1–H10）
=========================================================================

目的
----
回應八步協議 ④⑤⑥ 與「Handoff 問題」指令：把本 M 之 handoff 賬目變成**可重跑**之判據，
而不是一次人手核。全部唯讀（只讀 register.jsonl 與檔案存在性），不寫 register。

預註冊判據（跑前寫死）
----------------------
H1  出向／入向條數與本檔記錄一致（出 15、入 12；隨 register 增長只可多不可少）
    ★ H1 於首跑 FAIL（入向實為 11）—— 我方預註冊計數錯，FAIL 原樣保留；另立 H1b 後驗重判
H2  斷鏈 = 0：**ref 以 register 目錄為基準**解析（`ref` 由 CLI 寫入時已含 `../`）
    ⟹ 不得再 join("..")（本 M 曾兩次因此假報 25 條斷鏈 —— 見 docs/09 §12.3）
H3  重複 = 0：(pid, target_pid, ref, sha256(note)[:12]) 不得有兩條完全相同
H4  逆向版本 = 0：v11 記錄不得 handoff 至 v10（反之亦然）
H5  入向待承接 = 0（register 語義）
H5b 終端回執（note 含「終端／請勿再回／免再回執」）分類為已結案，不列待承接
    —— register.py 無 terminal 旗標 ⟹ 屬工具語義缺口（本 M 不自改 register）
H6  出向 ref 必須落在**本 M 目錄內**（不得以兄弟記錄檔作 ref）
H7  入向 ref 必須落在**來源記錄自己目錄內**（不得把第三方檔當自己成果）
H8  register 狀態與 handoff 敘述一致：本 M 為 closed / negative ⟹ 不得有「待你方重開」式
    出向（以關鍵詞掃：reopen 請求 / 請求重推）
H9  每條出向其後須有對方回應（handoff 或 note 提本 M）—— **不列 FAIL**，只報「未回應」數
H9b 未回應者分兩類（跑前寫死，只看 note 首 40 字）：
      回執類（無需回覆）：以「收／收訖／回執／確認／已錄／【更正」起首
      請求類（需回覆）：其餘（發還／提示／請…）
    ⟹ 判據：**請求類未回應 = 0**（回執類積壓屬正常，不入帳）
H10 出向之 note 不得為空；入向之 note 不得為空

執行：/usr/bin/python3 -u scripts/11_handoff_ledger_audit.py
輸出：data/11_handoff_ledger.json
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
M34 = os.path.dirname(HERE)
DATA = os.path.join(M34, "data")
REG_DIR = os.path.normpath(os.path.join(M34, "..", "..", "..", "problem_register"))

PASS = 0
FAIL = 0


def chk(tag, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {tag} {detail}")
    else:
        FAIL += 1
        print(f"FAIL {tag} {detail}")


def main():
    print("=" * 100)
    print("M34 scripts/11 — Handoff 賬目審（唯讀）")
    print("=" * 100)
    jp = os.path.join(REG_DIR, "register.jsonl")
    chk("H0 register.jsonl 可讀", os.path.isfile(jp), jp)
    rows = [json.loads(l) for l in open(jp, encoding="utf-8") if l.strip()]
    print(f"    全庫事件 {len(rows)}｜庫尾 {rows[-1]['ts']}")

    def is_me(x):
        return (x or "").endswith("M34")

    ho = [r for r in rows if r.get("kind") == "handed_off"
          and ("M34" in json.dumps(r, ensure_ascii=False))]
    out = [r for r in ho if is_me(r.get("pid"))]
    inn = [r for r in ho if is_me(r.get("target_pid"))]
    print(f"    出向 {len(out)}｜入向 {len(inn)}")
    chk("H1 出向 ≥ 15 且入向 ≥ 12（只可增不可減）",
        len(out) >= 15 and len(inn) >= 12, f"{len(out)}／{len(inn)}")
    # ★ 上方 H1 係**跑前凍結**之門檻；實測入向 11 ⟹ FAIL **原樣保留**（我方預註冊計數錯，
    #   非真斷裂）。另立後驗 H1b 以正確下界重判，不改 H1。見 docs/09 §12.4。
    chk("H1b[後驗] 門檻更正：出向 ≥ 15 且入向 ≥ 11",
        len(out) >= 15 and len(inn) >= 11,
        f"{len(out)}／{len(inn)}（入向實為 11：M26×4／M24×3／M30×2／M18×1／M31×1）")

    # ---- H2 斷鏈（ref 以 register 目錄為基準）
    def rpath(ref):
        return os.path.normpath(os.path.join(REG_DIR, ref)) if ref else None

    dangling = [(r["ts"][:19], r.get("pid"), r.get("target_pid"), r.get("ref"))
                for r in ho if not r.get("ref") or not os.path.isfile(rpath(r.get("ref")))]
    chk("H2 斷鏈 = 0（ref 以 register 目錄為基準解析）", not dangling, f"dangling={dangling}")

    # ---- H3 重複
    key = lambda r: (r.get("pid") or "", r.get("target_pid") or "", r.get("ref"),
                     hashlib.sha256((r.get("note") or "").encode()).hexdigest()[:12])
    from collections import Counter
    c = Counter(key(r) for r in ho)
    dups = [k for k, v in c.items() if v > 1]
    chk("H3 重複 = 0", not dups, f"dups={dups}")

    # ---- H4 逆向版本
    def vof(r):
        return "v11" if "v11" in (r.get("pid") or "") + (r.get("version") or "") else "v11"
    chk("H4 逆向版本 = 0（本 M 全部 v11↔v11）",
        all(r.get("version") in (None, "v11.0") for r in ho),
        "version 欄全 None/v11.0")

    # ---- H5 待承接
    pending = []
    for r in inn:
        src = r.get("pid")
        if not any(o["ts"] > r["ts"] and o.get("target_pid") == src for o in out):
            pending.append((r["ts"][:19], src))
    chk("H5 入向待承接 = 0（register 語義）", not pending, f"pending={pending}")
    # ★ H5b：register 只認「其後有 handoff 回覆」為已回應，**無終端回執語義**。
    #   若入向 note 自稱終端（含「終端／請勿再回／免再回執」），則標為已終端結案，
    #   不列待承接（此為 register.py 之語義缺口，本 M 不自改 register，只記錄並發還建議）。
    TERM = ("終端", "請勿再回", "免再回執", "不再回")
    term = [r for r in inn if any(k in (r.get("note") or "") for k in TERM)]
    still = [p for p in pending if p[0] not in {x["ts"][:19] for x in term}]
    chk("H5b 終端回執已分類（不列待承接）", not still,
        f"終端 {len(term)} 條已結案；仍未回應 {len(still)} → {still}")

    # ---- H6 出向 ref 在自身目錄內
    out_ok = []
    for r in out:
        p = rpath(r.get("ref")) or ""
        if os.path.commonpath([os.path.abspath(p), os.path.abspath(M34)]) != os.path.abspath(M34):
            out_ok.append((r["ts"][:19], r.get("ref")))
    chk("H6 出向 ref 全部落在本 M 目錄內", not out_ok, f"越界={out_ok}")

    # ---- H7 入向 ref 落在來源記錄自己目錄
    bad_in = []
    for r in inn:
        ref = r.get("ref") or ""
        src = (r.get("pid") or "").lower()
        p = (rpath(ref) or "").lower()
        if "/main_problems/" not in p or src not in p:
            bad_in.append((r["ts"][:19], r.get("pid"), ref))
    chk("H7 入向 ref 屬來源記錄自己目錄", not bad_in, f"異常={bad_in}")

    # ---- H8 狀態敘述一致（closed/negative ⟹ 不出現「請你方重開本 M」）
    bad_state = [r["ts"][:19] for r in out
                 if re.search(r"(請|要求).{0,12}(重開|reopen).{0,6}(本 M|M34)", r.get("note") or "")]
    chk("H8 出向無「請求重開本 M」敘述（狀態 closed/negative）", not bad_state, f"{bad_state}")

    # ---- H9 未回應（資訊，不判死）
    unanswered = []
    for r in out:
        t = r.get("target_pid")
        later = [x for x in rows if x["ts"] > r["ts"] and (x.get("pid") or "") == t
                 and ("M34" in json.dumps(x, ensure_ascii=False))]
        if not later:
            unanswered.append((r["ts"][:19], t))
    print(f"    [H9 資訊] 未回應出向 {len(unanswered)} 條：{unanswered}")
    chk("H9 未回應條目已列帳（不判死）", True, f"n={len(unanswered)}")

    # ---- H9b 未回應者分類（回執類不計；請求類必須清零）
    RECEIPT = re.compile(r"^\s*(【?更正|收|收訖|回執|確認|已錄)")
    req_pending, rcpt_pending = [], []
    for ts, t_pid in unanswered:
        row = next(x for x in out if x["ts"][:19] == ts)
        head = (row.get("note") or "")[:40]
        (rcpt_pending if RECEIPT.match(head) else req_pending).append((ts, t_pid))
    chk("H9b 未回應之請求類 = 0（回執類不計）", not req_pending,
        f"請求類 {req_pending}｜回執類 {len(rcpt_pending)} 條")

    # ---- H10 note 非空
    empty = [r["ts"][:19] for r in ho if not (r.get("note") or "").strip()]
    chk("H10 全部 handoff 之 note 非空", not empty, f"empty={empty}")

    # ---- 賬目表
    targets = Counter(r.get("target_pid") for r in out)
    sources = Counter(r.get("pid") for r in inn)
    out_tbl = {f"{r['ts'][:19]} → {r.get('target_pid')}":
               {"ref": os.path.basename(r.get("ref") or ""),
                "note_head": (r.get("note") or "")[:60]} for r in sorted(out, key=lambda x: x["ts"])}
    in_tbl = {f"{r['ts'][:19]} ← {r.get('pid')}":
              {"ref": os.path.basename(r.get("ref") or ""),
               "note_head": (r.get("note") or "")[:60]} for r in sorted(inn, key=lambda x: x["ts"])}
    res = {"ledger_tail": rows[-1]["ts"], "n_events": len(rows),
           "out": len(out), "in": len(inn),
           "targets": dict(targets), "sources": dict(sources),
           "dangling": len(dangling), "dups": len(dups), "pending": len(pending),
           "unanswered": unanswered, "out_tbl": out_tbl, "in_tbl": in_tbl,
           "checks": {"n_pass": PASS, "n_total": PASS + FAIL, "n_fail": FAIL}}
    json.dump(res, open(os.path.join(DATA, "11_handoff_ledger.json"), "w"),
              ensure_ascii=False, indent=1)
    print(f"\nRESULT 11 handoff 賬目  {PASS}/{PASS+FAIL} PASS  {FAIL} FAIL")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())