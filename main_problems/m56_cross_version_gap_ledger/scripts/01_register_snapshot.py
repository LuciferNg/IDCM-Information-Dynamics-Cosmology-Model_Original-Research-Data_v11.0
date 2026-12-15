#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / GA1 — register 全量快照（重現閘）

獨立重算：唔 import register.py、唔讀 register.sqlite，直接由 register.jsonl
（append-only 權威）replay 出 o_problem 投影，與 register.py::replay 之語義一致：
  · 首次出現（有 slug 或 title）⟹ 建 row，state 預設 registered，created_ts = 該事件 ts
  · 其後每個事件：state/verdict/owner/slug/title/keywords/state_source 之非 None 值覆寫
    （handed_off 之 owner 係收件方，唔覆寫）
  · kind=alias / collision / collision_resolved / posthoc 各行其道（見 replay）
  · alias 目標且 state=merged 之 row 由 status 排除（與 cmd_status 同）
  · version_of：row 有顯式 version 則用；否則系列默認 O/P→v10.0、M→v11.0

唯一 import = stdlib json（SESSION_START「零 import」= 免第三方/免 register.py；
json 為讀 jsonl 之必需，此處明示）。輸出：
  stdout   —— 人讀表 + 對閘結果
  data/01_register_snapshot.json —— 全量 pid × state × verdict（GA1 產物，供 GL1–GL6）

用法：/usr/bin/python3 scripts/01_register_snapshot.py [--expect] [--json PATH]
  --expect  比對 SESSION_START §二 之 2026-12-14 基準；任何一項對唔上 ⟹ exit 1
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REG = "/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl"

# ---- SESSION_START §二 基準（2026-12-14） ----
EXPECT = {
    "v10.0": {"total": 520, "closed": 220, "open": 87, "partial": 139,
              "registered": 69, "retracted": 4},
    "v11.0": {"total_pid": 44, "closed": 23, "falsified": 11, "negative": 6,
              "closed_plain": 6, "partial": 24, "merged": 1, "registered": 1},
}

SERIES_VERSION = {"O": "v10.0", "P": "v10.0", "M": "v11.0"}


def series_of(pid):
    if not pid:
        return None
    head = pid[0]
    if head in ("O", "P", "M"):
        return head
    return None


def version_of(row):
    if row.get("version"):
        return row["version"]
    s = series_of(row["pid"])
    if s is None:
        return None
    return SERIES_VERSION[s]


def load():
    rows = []
    with open(REG, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def replay(rows):
    """回傳 (problems dict, alias list, event stats)"""
    probs = {}
    aliases = []
    stats = {"events": len(rows), "kind": {}, "closed_events": 0,
             "closed_closed_events": 0, "closed_neg_events": 0}
    for r in rows:
        k = r.get("kind")
        stats["kind"][k] = stats["kind"].get(k, 0) + 1
        pid = r.get("pid")
        if k == "alias":
            aliases.append({"scope": r.get("owner"), "label": r.get("slug"),
                            "pid": pid, "note": r.get("note"), "ts": r.get("ts")})
            continue
        if k in ("collision", "collision_resolved"):
            continue
        if pid is None:
            continue
        if k == "posthoc":
            if pid in probs:
                have = {x for x in (probs[pid].get("flags") or "").split(",") if x}
                have.add("posthoc")
                probs[pid]["flags"] = ",".join(sorted(have))
            continue
        if k == "closed":
            stats["closed_events"] += 1
            if (r.get("verdict") or "") == "closed":
                stats["closed_closed_events"] += 1
            if (r.get("verdict") or "") in ("negative", "falsified"):
                stats["closed_neg_events"] += 1
        if pid not in probs:
            if not (r.get("slug") or r.get("title")):
                continue
            probs[pid] = {
                "pid": pid,
                "num": r.get("num"),
                "slug": r.get("slug") or pid,
                "title": r.get("title") or "(no title)",
                "keywords": r.get("keywords"),
                "owner": r.get("owner"),
                "state": r.get("state") or "registered",
                "verdict": r.get("verdict"),
                "flags": None,
                "created_ts": r.get("ts"),
                "last_ts": r.get("ts"),
                "state_source": r.get("state_source"),
                "version": r.get("version"),
                "n_events": 1,
            }
        else:
            p = probs[pid]
            p["n_events"] = p.get("n_events", 1) + 1
            p["last_ts"] = r.get("ts") or p["last_ts"]
            owner_transfer = k != "handed_off"
            for key in ("state", "verdict", "owner", "slug", "title", "keywords",
                        "state_source", "version"):
                if key == "owner" and not owner_transfer:
                    continue
                if r.get(key) is not None:
                    p[key] = r[key]
    for p in probs.values():
        p["version"] = version_of(p)
    return probs, aliases, stats


def main():
    argv = sys.argv[1:]
    do_expect = "--expect" in argv
    out_json = os.path.join(ROOT, "data", "01_register_snapshot.json")
    if "--json" in argv:
        out_json = argv[argv.index("--json") + 1]

    rows = load()
    probs, aliases, stats = replay(rows)
    alias_pids = {a["pid"] for a in aliases}

    # cmd_status 之排除規則
    listed = [p for p in probs.values()
              if not (p["state"] == "merged" and p["pid"] in alias_pids)]

    print("M56/GA1 — register 全量快照（jsonl replay，獨立於 sqlite）")
    print("來源：%s" % REG)
    print("事件數 = %d｜問題 row 數 = %d｜status 列出 = %d（排除 alias 目標之 merged %d）"
          % (len(rows), len(probs), len(listed), len(probs) - len(listed)))
    print()

    byver = {}
    for p in listed:
        byver.setdefault(p["version"], []).append(p)

    CHECK = {}
    for ver in sorted(byver, key=lambda x: (x is None, x)):
        ps = byver[ver]
        st = {}
        vd = {}
        for p in ps:
            st[p["state"]] = st.get(p["state"], 0) + 1
            vd[p["verdict"] or "-"] = vd.get(p["verdict"] or "-", 0) + 1
        print("== %s ==  rows=%d  pid=%d" % (ver, len(ps), len({p["pid"] for p in ps})))
        print("  state  : " + "  ".join("%s=%d" % kv for kv in sorted(st.items())))
        print("  verdict: " + "  ".join("%s=%d" % kv for kv in sorted(vd.items())))
        # 負面結案率（closed 事件 + verdict in negative/falsified）
        neg = sum(1 for p in ps if p["verdict"] in ("negative", "falsified"))
        clo = st.get("closed", 0)
        if clo:
            print("  closed 中之負面 = %d/%d = %.1f%%" % (neg, clo, 100.0 * neg / clo))
        CHECK[ver] = {"rows": len(ps), "pid": len({p["pid"] for p in ps}),
                      "state": st, "verdict": vd, "neg_in_closed": neg}
        print()

    print("== 事件級（唔可與 pid 級混用；陷阱②）==")
    print("  closed 事件 = %d｜其中 verdict=closed %d｜verdict∈(negative,falsified) %d"
          % (stats["closed_events"], stats["closed_closed_events"],
             stats["closed_neg_events"]))
    print()

    # --- 對閘 ---
    if do_expect:
        print("== 對閘（SESSION_START §二，2026-12-14 基準）==")
        bad = []
        c10 = CHECK.get("v10.0", {})
        e10 = EXPECT["v10.0"]
        if c10.get("rows") != e10["total"]:
            bad.append("v10 total: 實 %.0f ≠ 期 %d" % (c10.get("rows", -1), e10["total"]))
        for k in ("closed", "open", "partial", "registered", "retracted"):
            got = c10.get("state", {}).get(k, 0)
            if got != e10[k]:
                bad.append("v10 %s: 實 %d ≠ 期 %d" % (k, got, e10[k]))
        c11 = CHECK.get("v11.0", {})
        e11 = EXPECT["v11.0"]
        if c11.get("pid") != e11["total_pid"]:
            bad.append("v11 pid: 實 %.0f ≠ 期 %d" % (c11.get("pid", -1), e11["total_pid"]))
        s11 = c11.get("state", {})
        v11 = c11.get("verdict", {})
        for k, exp in (("closed", e11["closed"]), ("partial", e11["partial"]),
                       ("merged", e11["merged"]), ("registered", e11["registered"])):
            got = s11.get(k, 0)
            if got != exp:
                bad.append("v11 state %s: 實 %d ≠ 期 %d" % (k, got, exp))
        if v11.get("falsified", 0) != e11["falsified"]:
            bad.append("v11 falsified: 實 %d ≠ 期 %d" % (v11.get("falsified", 0), e11["falsified"]))
        if v11.get("negative", 0) != e11["negative"]:
            bad.append("v11 negative: 實 %d ≠ 期 %d" % (v11.get("negative", 0), e11["negative"]))
        if v11.get("closed", 0) != e11["closed_plain"]:
            bad.append("v11 closed(plain): 實 %d ≠ 期 %d" % (v11.get("closed", 0), e11["closed_plain"]))
        if bad:
            print("  🔴 對唔上 %d 項 ⟹ 停手，register 已變，先重取基準：" % len(bad))
            for b in bad:
                print("    · " + b)
        else:
            print("  ✅ 全部對上（v10 520/220/87/139/69/4；v11 44/23/24/1/1 + 11 falsified + 6 negative）")
        print()

    payload = {
        "generated": "stdlib jsonl replay by m56/scripts/01_register_snapshot.py",
        "register": REG,
        "events": len(rows),
        "kind_counts": stats["kind"],
        "event_level": {"closed_events": stats["closed_events"],
                        "closed_closed": stats["closed_closed_events"],
                        "closed_negative_or_falsified": stats["closed_neg_events"]},
        "per_version": CHECK,
        "problems": sorted(probs.values(), key=lambda p: (p["version"] or "", p["pid"])),
    }
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=1)
    print("data → %s" % out_json)

    if do_expect and bad:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
