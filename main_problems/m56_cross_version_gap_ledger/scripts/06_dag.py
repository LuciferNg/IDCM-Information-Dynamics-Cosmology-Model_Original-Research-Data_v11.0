#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / GL5 — 求解 DAG（節點＝缺口，邊＝「需先有」）

`needs[A] = {B}` 語義：**要閉 A，需先有 B**。
邊來源（分開記，唔混算）：
  D1 依賴  —— 分類帳 `依賴` 欄（本項剩餘部分需先有該 pid 之結果）
  D2 交接  —— register `handed_off` / `merged`：A --handoff--> B 表示 A 之殘餘交 B
              ⟹ 要閉 A 需 B 之答案 ⟹ needs[A] += B（方向相反於事件方向，此處明示）

算法：Tarjan 強連通分量（SCC）→ 凝縮圖 → Kahn 拓撲 → 最長鏈（關鍵路徑）。
環唔截斷、唔隱藏：環內節點單獨列出，並在凝縮圖上以 SCC 為單元排層。

輸出：data/06_dag.json；stdout：SCC／層級（可並行集）／關鍵路徑／孤立節點。
"""
import json
import os
import sys
from collections import defaultdict, deque

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REG = "/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl"
STATES = os.path.join(ROOT, "data", "05_states.json")
OUT = os.path.join(ROOT, "data", "06_dag.json")

LIVE = ("S", "D", "B")


def tarjan(nodes, adj):
    index = {}
    low = {}
    onstack = {}
    stack = []
    sccs = []
    counter = [0]
    sys.setrecursionlimit(10000)

    def strong(v):
        index[v] = low[v] = counter[0]
        counter[0] += 1
        stack.append(v)
        onstack[v] = True
        for w in adj.get(v, ()):
            if w not in index:
                strong(w)
                low[v] = min(low[v], low[w])
            elif onstack.get(w):
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                onstack[w] = False
                comp.append(w)
                if w == v:
                    break
            sccs.append(comp)

    for v in sorted(nodes):
        if v not in index:
            strong(v)
    return sccs


def main():
    st = json.load(open(STATES, encoding="utf-8"))
    nodes = {}
    for r in st["mains"]:
        nodes[r["pid"]] = {"態": r["態"], "置信": r["置信"], "判據": r["判據"],
                           "依賴": r["依賴"], "儀器": r["儀器/狀態"], "kind": "main"}
    for r in st["subs"]:
        nodes.setdefault(r["pid"], {"態": r["態"], "置信": "-", "判據": r["note"],
                                    "依賴": [], "儀器": "", "kind": "sub"})
    live = {k: v for k, v in nodes.items() if v["態"] in LIVE}

    needs = defaultdict(set)
    ekind = {}
    n_d1 = n_d2 = 0
    for k, v in live.items():
        for d in v["依賴"]:
            if d != k:
                needs[k].add(d)
                ekind[(k, d)] = "D1:依賴"
                n_d1 += 1

    v11 = {k for k in nodes if k.startswith("M")}
    with open(REG, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            if r.get("kind") not in ("handed_off", "merged"):
                continue
            a, b = r.get("pid"), r.get("target_pid")
            if not a or not b or a == b or a not in live:
                continue
            if b in live or b in v11:
                if b not in needs[a]:
                    needs[a].add(b)
                    ekind[(a, b)] = "D2:交接(閉A需B)"
                    n_d2 += 1

    allnodes = set(live) | {b for s in needs.values() for b in s}
    adj = {n: sorted(needs.get(n, ())) for n in allnodes}

    sccs = tarjan(allnodes, adj)
    scc_of = {}
    for i, comp in enumerate(sccs):
        for v in comp:
            scc_of[v] = i
    multi = [c for c in sccs if len(c) > 1]
    selfloops = [c for c in sccs if len(c) == 1 and c[0] in adj.get(c[0], ())]

    # 凝縮圖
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
        i = q.popleft()
        topo.append(i)
        for j in sorted(cadj.get(i, ())):
            if depth[j] < depth[i] + 1:
                depth[j] = depth[i] + 1
                par[j] = i
            indeg[j] -= 1
            if indeg[j] == 0:
                q.append(j)
    unreached = [i for i in range(len(sccs)) if i not in topo]

    head = max(range(len(sccs)), key=lambda i: (depth[i], len(sccs[i]))) if sccs else None
    cpath = []
    cur = head
    while cur is not None:
        cpath.append(cur)
        cur = par.get(cur)
    cpath.reverse()
    cpath_nodes = []
    for i in cpath:
        cpath_nodes.extend(sorted(sccs[i]))

    layer = defaultdict(list)
    for i, comp in enumerate(sccs):
        layer[depth[i]].extend(sorted(comp))

    print("M56/GL5 — 求解 DAG（needs = 「要閉 A 需先有 B」）")
    print("活缺口 %d（S %d／D %d／B %d）＋ 依賴目標 %d｜節點 %d｜邊 %d（D1 %d／D2 %d）"
          % (len(live), sum(1 for v in live.values() if v["態"] == "S"),
             sum(1 for v in live.values() if v["態"] == "D"),
             sum(1 for v in live.values() if v["態"] == "B"),
             len(allnodes - set(live)), len(allnodes), n_d1 + n_d2, n_d1, n_d2))
    print("SCC：%d（單點 %d）｜非平凡環 %d｜自環 %d｜未入拓撲 %d"
          % (len(sccs), len(sccs) - len(multi), len(multi), len(selfloops), len(unreached)))
    for c in sorted(multi, key=len, reverse=True)[:12]:
        print("   環 %d：%s" % (len(c), " ↔ ".join(sorted(c))))
    print()
    print("關鍵路徑（凝縮圖最長鏈，%d 節點／深度 %d）："
          % (len(cpath_nodes), depth[head] if head is not None else 0))
    print("   " + " → ".join(cpath_nodes))
    print()
    print("可並行集（按凝縮深度；L0 = 無前置，可即開）：")
    for L in sorted(layer):
        xs = layer[L]
        print("  L%d（%2d）：%s" % (L, len(xs), " ".join(xs)))
    print()
    iso = [n for n in allnodes if not needs.get(n) and not any(n in s for s in needs.values())]
    print("孤立節點（無前無後）= %d：%s" % (len(iso), " ".join(sorted(iso))))
    print()
    json.dump({"nodes": {n: nodes.get(n, {"態": "v11M-target", "kind": "v11M"}) for n in allnodes},
               "live": sorted(live), "needs": {k: sorted(v) for k, v in needs.items()},
               "edge_kind": {"%s<-%s" % k: v for k, v in ekind.items()},
               "scc_multi": [sorted(c) for c in multi],
               "depth": {s: depth[scc_of[s]] for s in allnodes},
               "layer": {str(k): sorted(v) for k, v in layer.items()},
               "critical_path": cpath_nodes, "isolated": sorted(iso)},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("data → %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
