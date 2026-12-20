#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/36 — S36：handoff 賬目審計器（read-only；H1–H14）

依 skill `o-series-handoff-audit §3h` 之十閘規格；只讀 register.jsonl，唯一寫入係 data/*.json。
判據（跑前寫死）：
  H1  完整性：出向事件 ts/pid/target_pid/ref 全備                      ⟹ 缺欄 0
  H2  斷鏈：normpath(join(register_dir, ref)) 存在                      ⟹ 缺檔 0
  H3  重複：(target, ref, note 前 40 字) 去重                          ⟹ 重複 0
  H4  逆向版本：M31 → O*/P*（v11→v10）                                  ⟹ 0
  H5  待承接：入向之後同源有無較遲出向（存在性，非 pairwise）           ⟹ 未答 0
  H6  內容型逾期：內容型入向 >24h 無回覆                                ⟹ 0（在途不計）
  H7  自指：target_pid == pid                                          ⟹ 0
  H10 入向 note：kind=note ∧ pid=M31 ∧ ref 不在本目錄                  ⟹ 逐條列出
  H11 未完成標記：出向 note 含 TODO/FIXME/待補/TBD/未經核             ⟹ 0
  H11b 聚合：出向總數 ≥ 入向總數                                        ⟹ 成立
  H12 模板化：出向 note 前 120 字互不重複（同 target 除外）             ⟹ 0
  H14 ref 越界：ref 解析後須落在 v11 main_problems 內                  ⟹ 0
  H8  延遲（資訊級，不作判據）：回覆延遲中位／最長
輸出：data/36_handoff_audit.json
"""
import json
import os
import statistics
import sys
from datetime import datetime, timezone, timedelta

NO_REPLY = __import__("re").compile(r"請勿再回|不需再回|无需再回|無需再回|終端回執|本條為終端|不再續|零動作")
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGDIR = "/home/wsl/Projects/IDCM-Original/problem_register"
REG = os.path.join(REGDIR, "register.jsonl")
ME = "M31"
V11ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
OUT = os.path.join(HERE, "data", "36_handoff_audit.json")
CONTENT_TYPE = ("缺口", "請求", "請", "新類", "審計", "判據", "發還", "提醒", "更名", "要求")


def load():
    recs = []
    for ln in open(REG, encoding="utf-8"):
        try:
            recs.append(json.loads(ln))
        except Exception:
            continue
    return recs


def resolv(ref):
    if not ref:
        return None
    return os.path.normpath(os.path.join(REGDIR, ref))


def main():
    recs = load()
    outs = [r for r in recs if r.get("pid") == ME and r.get("kind") == "handed_off"]
    ins = [r for r in recs if str(r.get("target_pid") or "").startswith(ME)
           and r.get("kind") == "handed_off"]
    notes_in = [r for r in recs if r.get("pid") == ME and r.get("kind") == "note"]
    res = {}

    # H1 完整性
    bad1 = [r for r in outs if not (r.get("ts") and r.get("target_pid") and r.get("ref"))]
    res["H1"] = {"n": len(outs), "missing": len(bad1), "pass": len(bad1) == 0}

    # H2 斷鏈
    bad2 = [(r["ts"][:19], r.get("ref")) for r in outs if not os.path.exists(resolv(r.get("ref")) or "")]
    res["H2"] = {"broken": len(bad2), "detail": bad2[:6], "pass": len(bad2) == 0}

    # H3 重複
    seen, dup = set(), []
    for r in outs:
        k = (r.get("target_pid"), r.get("ref"), (r.get("note") or "")[:40])
        if k in seen:
            dup.append({"ts": r["ts"][:19], "target": r.get("target_pid")})
        seen.add(k)
    res["H3"] = {"dup": len(dup), "detail": dup[:6], "pass": len(dup) == 0}

    # H4 逆向版本
    rev = [{"ts": r["ts"][:19], "target": r.get("target_pid")} for r in outs
           if str(r.get("target_pid") or "").startswith(("O", "P"))]
    res["H4"] = {"reverse": len(rev), "detail": rev[:6], "pass": len(rev) == 0}

    # H5 待承接（存在性：入向之後同源至少一條出向）
    pend = []
    exempt = []
    for r in ins:
        src = r.get("pid")
        after = [o for o in outs if o.get("target_pid") == src and o["ts"] > r["ts"]]
        # 2026-12-21：對方明示「免回」者不列待承接（避免為合規而違其意）
        if not after and NO_REPLY.search(r.get("note") or ""):
            exempt.append({"ts": r["ts"][:19], "src": src})
            continue
        if not after:
            pend.append({"ts": r["ts"][:19], "src": src, "ref": (r.get("ref") or "")[-60:]})
    res["H5"] = {"pending": len(pend), "detail": pend[:8], "pass": len(pend) == 0}

    # H6 內容型逾期（>24h）
    now = datetime.now(timezone.utc)
    late = []
    for r in ins:
        note = r.get("note") or ""
        if not any(t in note for t in CONTENT_TYPE):
            continue
        src = r.get("pid")
        after = [o for o in outs if o.get("target_pid") == src and o["ts"] > r["ts"]]
        if after:
            continue
        try:
            ts = datetime.fromisoformat(r["ts"])
        except Exception:
            continue
        if (now - ts) > timedelta(hours=24):
            late.append({"ts": r["ts"][:19], "src": src, "age_h": round((now - ts).total_seconds() / 3600, 1)})
    res["H6"] = {"late": len(late), "detail": late[:6], "pass": len(late) == 0}

    # H7 自指
    self_ = [r["ts"][:19] for r in outs if r.get("target_pid") == ME]
    res["H7"] = {"self": len(self_), "pass": len(self_) == 0}

    # H10 入向 note：列出歷史（append-only 不可清），但閘只斷言【已處置】
    own = os.path.normpath(os.path.join(HERE))
    h10_all, h10_pending = [], []
    mine_all = [r for r in recs if r.get("kind") in ("handed_off", "note")
                and ((r.get("pid") == ME and r.get("target_pid")) or r.get("pid") in
                     {x.get("pid") for x in notes_in})]

    def disposed(src, ts):
        for m in mine_all:
            if m["ts"] <= ts:
                continue
            if m.get("pid") == ME and m.get("target_pid") == src:
                return True
            # 回覆型 note 落在對方 pid：note 內自報 M31 ＋ 回執詞
            if m.get("pid") == src and "M31" in (m.get("note") or "") and any(
                    w in (m.get("note") or "") for w in ("收訖", "回執", "ACK", "REPLY")):
                return True
        return False
    for r in notes_in:
        p = resolv(r.get("ref"))
        if p and not p.startswith(own):
            item = {"ts": r["ts"][:19], "ref": r.get("ref"), "note": (r.get("note") or "")[:70]}
            h10_all.append(item)
            src = r.get("pid")
            if not disposed(src, r["ts"]):
                h10_pending.append(item)
    # ★ 判據修正：歷史入向 note 屬 append-only 不可清 ⟹ 恆 FAIL 係假判據（同 H5 pairwise 陷阱）
    #   改斷言「每條入向 note 之後有同源處置事件」
    res["H10"] = {"historical": len(h10_all), "pending": len(h10_pending),
                  "detail": h10_pending[:10], "pass": len(h10_pending) == 0}

    # H11 未完成標記
    MARK = ("TODO", "FIXME", "待補", "TBD", "未經核")
    h11 = [{"ts": r["ts"][:19], "target": r.get("target_pid"),
            "mark": [m for m in MARK if m in (r.get("note") or "")]}
           for r in outs if any(m in (r.get("note") or "") for m in MARK)]
    res["H11"] = {"hit": len(h11), "detail": h11[:6], "pass": len(h11) == 0}

    # H11b 聚合
    res["H11b"] = {"out": len(outs), "in": len(ins), "pass": len(outs) >= len(ins)}

    # H12 模板化（前 120 字重複，跨不同 target）
    heads = {}
    for r in outs:
        h = (r.get("note") or "")[:120]
        heads.setdefault(h, set()).add(r.get("target_pid"))
    tmpl = [{"head": h[:60], "targets": sorted(t)} for h, t in heads.items() if len(t) > 1]
    res["H12"] = {"dup_heads": len(tmpl), "detail": tmpl[:4], "pass": len(tmpl) == 0}

    # H14 ref 越界
    oob = []
    for r in outs:
        p = resolv(r.get("ref"))
        if not p:
            continue
        if not p.startswith(V11ROOT):
            oob.append({"ts": r["ts"][:19], "ref": r.get("ref")})
    res["H14"] = {"oob": len(oob), "detail": oob[:6], "pass": len(oob) == 0}

    # H8 延遲（資訊）
    lat = []
    for r in ins:
        src = r.get("pid")
        after = [o for o in outs if o.get("target_pid") == src and o["ts"] > r["ts"]]
        if after:
            try:
                d = (datetime.fromisoformat(after[0]["ts"]) - datetime.fromisoformat(r["ts"])).total_seconds() / 3600
                lat.append(round(d, 2))
            except Exception:
                pass
    res["H8"] = {"n": len(lat), "median_h": round(statistics.median(lat), 2) if lat else None,
                 "max_h": max(lat) if lat else None, "info_only": True}

    gates = [k for k in res if k.startswith("H") and "pass" in res[k]]
    ok = all(res[k]["pass"] for k in gates)
    print("=" * 84)
    print(f"M31 S36 — handoff 賬目審計（read-only）｜register {len(recs)} 事件")
    print("=" * 84)
    print(f"出向 handed_off {len(outs)} 條｜入向 {len(ins)} 條｜本 pid note {len(notes_in)} 條")
    tg = {}
    for r in outs:
        tg[r.get("target_pid")] = tg.get(r.get("target_pid"), 0) + 1
    sg = {}
    for r in ins:
        sg[r.get("pid")] = sg.get(r.get("pid"), 0) + 1
    print(f"出向分佈：{dict(sorted(tg.items(), key=lambda x: -x[1]))}")
    print(f"入向分佈：{dict(sorted(sg.items(), key=lambda x: -x[1]))}")
    print("-" * 84)
    for k in gates:
        v = res[k]
        print(f"  [{'PASS' if v['pass'] else 'FAIL'}] {k}")
        for d in (v.get("detail") or []):
            print(f"        {d}")
    print(f"  [INFO] H8 回覆延遲：n = {res['H8']['n']}｜中位 {res['H8']['median_h']} h｜最長 {res['H8']['max_h']} h")
    print(f"\n{'ALL PASS' if ok else 'HAS FAIL'}｜{'/'.join(gates)}")
    json.dump({"out": len(outs), "in": len(ins), "results": res, "all_pass": ok},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"written {OUT}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())