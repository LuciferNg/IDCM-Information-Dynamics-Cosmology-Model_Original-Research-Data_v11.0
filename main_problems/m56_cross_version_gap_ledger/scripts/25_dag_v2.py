#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / GN15 — 基準 v2 之求解 DAG 重算

節點 = v2 live（S/D/B；= v1 剩 live 之 S/D/B ＋ 18 新項之 S/D/B）
邊   = D1 依賴（data/05_states.json 之 依賴 欄）
     ＋ D2 交接（register handed_off/merged；CLI query 取，唔直讀 jsonl）
算法 = 同 scripts/06_dag.py（Tarjan SCC → 凝縮 → 拓撲 → 最長鏈）
"""
import json
import os
import subprocess
import sys
from collections import defaultdict, deque

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PR = "/home/wsl/Projects/IDCM-Original/problem_register"
V2 = os.path.join(ROOT, "data", "21_baseline_v2.json")
STATES = os.path.join(ROOT, "data", "05_states.json")
OUT = os.path.join(ROOT, "data", "25_dag_v2.json")

LIVE = ("S", "D", "B")
NEW_LIVE = {
    "O74": ("S", []), "O79": ("S", []), "O82": ("S", ["O86"]), "O89": ("X", []),
    "O91": ("B", []), "O172": ("S", ["O40"]), "O261": ("S", ["O247", "O253", "O173"]),
    "O263": ("S", ["O81"]), "O264": ("S", ["O212"]), "O265": ("S", []),
    "O267": ("S", []), "P16": ("S", []), "P17": ("S", ["O83", "O256"]),
    "P18": ("S", ["O212"]), "P19": ("S", []), "P20": ("S", []),
    "O121/recurrence": ("S", ["O121"]), "O144/P4": ("S", ["O144"]),
}


def tarjan(nodes, adj):
    index, low, on, stack, sccs, cnt = {}, {}, {}, [], [], [0]
    sys.setrecursionlimit(20000)

    def strong(v):
        index[v] = low[v] = cnt[0]; cnt[0] += 1
        stack.append(v); on[v] = True
        for w in adj.get(v, ()):
            if w not in index:
                strong(w); low[v] = min(low[v], low[w])
            elif on.get(w):
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop(); on[w] = False; comp.append(w)
                if w == v:
                    break
            sccs.append(comp)

    for v in sorted(nodes):
        if v not in index:
            strong(v)
    return sccs


def main():
    st = json.load(open(STATES, encoding="utf-8"))
    v1 = {r["pid"]: r for r in st["mains"] + st["subs"]}
    b2 = json.load(open(V2, encoding="utf-8"))

    # 現況 live 者：由 v2 之 18 新 ＋ v1 剩 live
    live = {}
    RECLASS = {"O17": "S", "O129": "S", "O141": "S", "P15": "H"}
    for p, r in v1.items():
        k = RECLASS.get(p, r["態"])
        if k in LIVE and p not in NEW_LIVE:
            live[p] = {"態": k, "依賴": list(r.get("依賴") or [])}
    for p, (k, dep) in NEW_LIVE.items():
        if k in LIVE:
            live[p] = {"態": k, "依賴": dep}

    needs = defaultdict(set)
    for k, v in live.items():
        for d in v["依賴"]:
            if d != k:
                needs[k].add(d)

    # D2 交接（CLI json）
    r = subprocess.run(["/usr/bin/python3", "register.py", "query", "--kind",
                        "handed_off,merged", "--limit", "0", "--json"],
                       cwd=PR, capture_output=True, text=True)
    n_d2 = 0
    for line in r.stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        ev = json.loads(line)
        a, bb = ev.get("pid"), ev.get("target_pid")
        if not a or not bb or a == bb or a not in live:
            continue
        if bb in live or (bb or "").startswith("M"):
            if bb not in needs[a]:
                needs[a].add(bb)
                n_d2 += 1

    allnodes = set(live) | {b for s in needs.values() for b in s}
    adj = {n: sorted(needs.get(n, ())) for n in allnodes}
    sccs = tarjan(allnodes, adj)
    scc_of = {v: i for i, c in enumerate(sccs) for v in c}
    multi = [c for c in sccs if len(c) > 1]

    cadj = defaultdict(set)
    for a in allnodes:
        for b in adj[a]:
            if scc_of[a] != scc_of[b]:
                cadj[scc_of[a]].add(scc_of[b])
    indeg = {i: 0 for i in range(len(sccs))}
    for a, bs in cadj.items():
        for b in bs:
            indeg[b] += 1
    depth = {i: 0 for i in range(len(sccs))}
    par = {i: None for i in range(len(sccs))}
    q = deque([i for i in range(len(sccs)) if indeg[i] == 0])
    topo = []
    while q:
        i = q.popleft(); topo.append(i)
        for j in sorted(cadj.get(i, ())):
            if depth[j] < depth[i] + 1:
                depth[j] = depth[i] + 1; par[j] = i
            indeg[j] -= 1
            if indeg[j] == 0:
                q.append(j)
    head = max(range(len(sccs)), key=lambda i: (depth[i], len(sccs[i]))) if sccs else None
    cpath, cur = [], head
    while cur is not None:
        cpath.append(cur); cur = par.get(cur)
    cpath.reverse()
    cp = [x for i in cpath for x in sorted(sccs[i])]

    nedges = sum(len(v) for v in needs.values())
    print("M56/GN15 — 基準 v2 DAG（needs = 要閉 A 需先有 B）")
    print("活缺口 %d（S %d／D %d／B %d）｜節點 %d｜邊 %d（D2 交接新增 %d）"
          % (len(live), sum(1 for v in live.values() if v["態"] == "S"),
             sum(1 for v in live.values() if v["態"] == "D"),
             sum(1 for v in live.values() if v["態"] == "B"),
             len(allnodes), nedges, n_d2))
    print("SCC %d｜非平凡環 %d" % (len(sccs), len(multi)))
    for c in sorted(multi, key=len, reverse=True)[:10]:
        print("   環 %d：%s" % (len(c), " ↔ ".join(sorted(c))))
    print("關鍵路徑 %d 節點：" % len(cp))
    print("   " + " → ".join(cp))
    json.dump({"live": len(live), "nodes": len(allnodes), "edges": nedges,
               "d2_new": n_d2, "scc": len(sccs),
               "cycles": [sorted(c) for c in multi],
               "critical_path": cp},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("data → %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
