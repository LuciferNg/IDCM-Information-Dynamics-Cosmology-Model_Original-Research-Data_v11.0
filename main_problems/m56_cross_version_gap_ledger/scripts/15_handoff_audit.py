#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / handoff 審計（精確掃描 register.jsonl，非 status 截斷）

逐條列：入向（target_pid=M56）、出向（pid=M56 且 kind=handed_off/merged）、
withdrawn；核 ref 是否存在；核「已回應」判據（其後有出向 handoff 或 close）。
"""
import json
import os
import sys

PR = "/home/wsl/Projects/IDCM-Original/problem_register"
REG = os.path.join(PR, "register.jsonl")
ME = "M56"


def main():
    rows = [json.loads(l) for l in open(REG, encoding="utf-8") if l.strip()]
    inc, out, wd, notes = [], [], [], []
    for i, r in enumerate(rows):
        if r.get("target_pid") == ME and r.get("pid") != ME:
            inc.append((i, r))
        if r.get("pid") == ME and r.get("kind") == "handed_off":
            out.append((i, r))
        if r.get("pid") == ME and r.get("kind") == "handoff_withdrawn":
            wd.append((i, r))
        if r.get("target_pid") == ME and r.get("pid") == ME:
            notes.append((i, r))

    def ref_ok(ref):
        if not ref:
            return None
        p = ref if os.path.isabs(ref) else os.path.normpath(os.path.join(PR, ref))
        return os.path.exists(p)

    print("M56 handoff 審計（register: %d events）" % len(rows))
    print()
    print("== 入向（→ M56）= %d ==" % len(inc))
    for i, r in inc:
        # 已回應判據：其後（index > i）有 M56 → 該來源 之 handoff，或有 M56 close
        resp = [x for j, x in out if j > i and x.get("target_pid") == r.get("pid")]
        closed = [x for j, x in enumerate(rows) if j > i and x.get("pid") == ME
                  and x.get("kind") == "closed"]
        mark = "已回應" if (resp or closed) else "⚠ 待承接"
        print("  [%s] %s  %s → M56" % (mark, r.get("ts"), r.get("pid")))
        print("      kind=%s ref=%s (exists=%s)" % (r.get("kind"), r.get("ref"), ref_ok(r.get("ref"))))
        print("      note: %s" % (r.get("note") or "")[:160])
    print()
    print("== 出向（M56 →）= %d ==" % len(out))
    for i, r in out:
        print("  %s  M56 → %s  ref=%s (exists=%s)"
              % (r.get("ts"), r.get("target_pid"), r.get("ref"), ref_ok(r.get("ref"))))
        print("      note: %s" % (r.get("note") or "")[:160])
    print()
    print("== handoff_withdrawn = %d ==" % len(wd))
    for i, r in wd:
        print("  %s → %s : %s" % (r.get("ts"), r.get("target_pid"), (r.get("note") or "")[:120]))
    print()
    print("== 自指（pid=target=M56）= %d ==" % len(notes))
    for i, r in notes:
        print("  %s kind=%s: %s" % (r.get("ts"), r.get("kind"), (r.get("note") or "")[:100]))
    print()
    pend = []
    for i, r in inc:
        resp = [x for j, x in out if j > i and x.get("target_pid") == r.get("pid")]
        closed = [x for j, x in enumerate(rows) if j > i and x.get("pid") == ME
                  and x.get("kind") == "closed"]
        if not (resp or closed):
            pend.append(r.get("pid"))
    print("待承接 = %d %s" % (len(pend), " ".join(pend)))
    # 其他記錄提及 M56（非 handoff，例如 note 內文）——只報數
    mention = [r for r in rows if r.get("pid") != ME and ME in (r.get("note") or "")
               and r.get("target_pid") != ME]
    print("其他記錄 note 內文提及 M56 = %d（不屬 handoff，供參考）" % len(mention))
    return 0


if __name__ == "__main__":
    sys.exit(main())
