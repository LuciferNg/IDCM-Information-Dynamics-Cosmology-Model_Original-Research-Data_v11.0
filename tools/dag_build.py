#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""dag_build.py — v11.0 文檔／腳本關係圖（DAG）建構器。

職責（只做「關係與完整性」，唔重做 RAG 的內容/符號索引）：
  1. 節點：記錄（M*/P*）、檔案（.md / .py / .json / .txt …）
  2. 邊：
     derives     記錄 → 記錄（TOPIC_MAP §二 全量清單「派生自／派生出」）
     contains    記錄 → 檔案
     refs_doc    檔案 → .md（正文提到路徑）
     refs_script 檔案 → .py
     handoff     記錄 → 記錄（register handed_off，取每對最新一條）
  3. 屬性：title/status/verdict、path/bytes/sha256/mtime
  4. 輸出：dag/dag.json（事實層）、dag/dag_state.json（摘要）
     並計算 content_hash（剔除 volatile 欄位，可驗「重跑兩次完全一致」）

用法：
  python3 tools/dag_build.py            # 建圖
  python3 tools/dag_build.py --check    # 建圖 + 完整性檢查（孤兒／斷鏈／對不上）
"""
import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
REG = Path("/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl")
OUT_DIR = REPO / "dag"
REC_RE = re.compile(r"^([mp])(\d{1,3})_")

SKIP_DIRS = {".git", "__pycache__", ".venv", "node_modules", "_backup", "data/snapshots"}
FILE_EXT = {".md", ".py", ".json", ".txt", ".yaml", ".yml", ".csv", ".tsv"}

# 路徑引用樣式
REF_ROOT = re.compile(r"(main_problems/[a-z0-9_]+/(?:docs|scripts|data)/[A-Za-z0-9_.\-]+)")
REF_REL = re.compile(r"(?:\.\./)+([a-z0-9_]+)/((?:docs|scripts|data)/[A-Za-z0-9_.\-]+)")
REF_LOCAL = re.compile(r"(?<![/\w])((?:docs|scripts|data)/[A-Za-z0-9_.\-]+\.(?:md|py|json|txt|csv|yaml|yml))")
REF_BARE_DOC = re.compile(r"(?<![/\w])([0-9]{2}_[A-Za-z0-9_\-]+\.md)")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def walk_files(rec: Path):
    for p in rec.rglob("*"):
        if not p.is_file():
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.suffix in FILE_EXT:
            yield p


def parse_topic_map(text: str):
    """由 §二 全量清單表抽 (id, title, status, parents, children)。"""
    rows = {}
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5 or not re.fullmatch(r"[MP]\d{1,3}", cells[0]):
            continue
        rid, title, status, src, dst = cells[:5]
        parents = re.findall(r"[MP]\d{1,3}", src) if "種子" not in src else []
        children = re.findall(r"[MP]\d{1,3}", dst)
        rows[rid] = {"title": title, "status": status, "parents": parents, "children": children}
    return rows


def load_register():
    """pid → 最新 handoff 目標集合；pid → 事件數、最後時間。"""
    handoffs = {}
    ev_count = Counter()
    last_ts = {}
    if not REG.exists():
        return handoffs, ev_count, last_ts
    for line in REG.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        pid = str(r.get("pid") or "")
        if not pid:
            continue
        ev_count[pid] += 1
        ts = str(r.get("ts") or "")
        if ts > last_ts.get(pid, ""):
            last_ts[pid] = ts
        if r.get("kind") == "handed_off" and r.get("target_pid"):
            key = (pid, str(r["target_pid"]))
            if ts >= handoffs.get(key, ("",))[0]:
                handoffs[key] = (ts, r.get("note") or "")
    return handoffs, ev_count, last_ts


def load_register_meta():
    """pid → {count, last_ts, last_kind, last_session}（由 register.jsonl）。"""
    meta = {}
    if not REG.exists():
        return meta
    for line in REG.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        pid = str(r.get("pid") or "")
        if not pid:
            continue
        ts = str(r.get("ts") or "")
        m = meta.setdefault(pid, {"count": 0, "last_ts": "", "last_kind": "", "last_session": ""})
        m["count"] += 1
        if ts >= m["last_ts"]:
            m["last_ts"] = ts
            m["last_kind"] = str(r.get("kind") or "")
            m["last_session"] = str(r.get("session") or "-")
    return meta


def load_register_state():
    """pid → register 的權威狀態列（sqlite 投影；唯讀開檔）。"""
    db = REG.parent / "register.sqlite"
    if not db.exists():
        return {}
    out = {}
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        con.row_factory = sqlite3.Row
        for r in con.execute("SELECT pid, state, verdict, state_source, owner, slug, flags FROM o_problem"):
            out[r["pid"]] = {"state": r["state"], "verdict": r["verdict"],
                             "state_source": r["state_source"], "owner": r["owner"],
                             "slug": r["slug"], "flags": r["flags"]}
        con.close()
    except Exception:
        return {}
    return out


def _classify_broken(broken, root: Path):
    """斷鏈目標分類：renamed（同記錄內同名檔已改名）／moved（同名檔在別記錄）／missing。"""
    name_index = {}
    for p in root.rglob("*"):
        if p.is_file() and p.suffix in FILE_EXT:
            name_index.setdefault(p.name, []).append(str(p.relative_to(REPO)))
    out = {"renamed": {}, "moved": {}, "missing": {}}
    for tgt, cnt in broken.items():
        base = os.path.basename(tgt)
        rec = tgt.split("/")[1] if tgt.count("/") > 1 else ""
        hits = [h for h in name_index.get(base, []) if h != tgt]
        same_rec = [h for h in hits if h.split("/")[1] == rec]
        if same_rec:
            out["renamed"][tgt] = {"count": cnt, "candidates": same_rec[:3]}
        elif hits:
            out["moved"][tgt] = {"count": cnt, "candidates": hits[:3]}
        else:
            out["missing"][tgt] = cnt
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="建圖後做完整性檢查")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()

    root = REPO / "main_problems"
    if not root.is_dir():
        sys.exit("找不到 main_problems/（請由 v11 repo 根執行）")

    nodes, edges = {}, []
    rec_dirs = {}

    # ── 記錄節點 + 檔案節點 ────────────────────────────────
    for rec in sorted(p for p in root.iterdir() if p.is_dir()):
        m = REC_RE.match(rec.name)
        if not m:
            continue
        rid = f"{m.group(1).upper()}{m.group(2)}"
        rec_dirs[rid] = rec
        nodes[f"rec:{rid}"] = {"id": f"rec:{rid}", "type": "record", "pid": rid,
                               "dir": str(rec.relative_to(REPO)), "docs": 0, "scripts": 0, "files": 0}
        for f in walk_files(rec):
            rel = str(f.relative_to(REPO))
            ext = f.suffix
            key = f"file:{rel}"
            nodes[key] = {"id": key, "type": "script" if ext == ".py" else ("doc" if ext == ".md" else "data"),
                          "path": rel, "record": rid, "bytes": f.stat().st_size,
                          "sha": sha256(f), "mtime": datetime.fromtimestamp(f.stat().st_mtime, timezone.utc).isoformat()}
            edges.append({"s": f"rec:{rid}", "t": key, "type": "contains"})
            nodes[f"rec:{rid}"]["files"] += 1
            if ext == ".md":
                nodes[f"rec:{rid}"]["docs"] += 1
            elif ext == ".py":
                nodes[f"rec:{rid}"]["scripts"] += 1

    # ── TOPIC_MAP：記錄級 derives 邊 ──────────────────────
    tm_path = REPO / "TOPIC_MAP.md"
    tm_rows = parse_topic_map(tm_path.read_text(encoding="utf-8")) if tm_path.exists() else {}
    for rid, meta in tm_rows.items():
        if f"rec:{rid}" in nodes:
            title = meta["title"]
            if title.endswith("…") or len(title) > 90:      # TOPIC_MAP 表格截斷 ⟹ 用 README H1
                rd = rec_dirs[rid] / "README.md"
                if rd.exists():
                    for ln in rd.read_text(encoding="utf-8", errors="replace").splitlines():
                        if ln.startswith("# "):
                            title = re.sub(r"^[MP]\d+\s*[—\-:：]+\s*", "", ln[2:].strip())
                            break
            nodes[f"rec:{rid}"].update({"title": title, "status": meta["status"],
                                        "meta_source": "topic_map"})
        for pr in meta["parents"]:
            if f"rec:{rid}" in nodes and f"rec:{pr}" in nodes:
                edges.append({"s": f"rec:{pr}", "t": f"rec:{rid}", "type": "derives"})

    # TOPIC_MAP 未收錄者：由 README H1 + register 狀態補（唔改 TOPIC_MAP，只標 meta_source）
    _handoffs0, _ev0, _last0 = load_register()
    _st = {}
    if REG.exists():
        for line in REG.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("pid") and r.get("state"):
                _st[str(r["pid"])] = r["state"]
    for rid, d in rec_dirs.items():
        nd = nodes[f"rec:{rid}"]
        if nd.get("meta_source"):
            continue
        title = ""
        rd = d / "README.md"
        if rd.exists():
            for ln in rd.read_text(encoding="utf-8", errors="replace").splitlines():
                if ln.startswith("# "):
                    title = ln[2:].strip()
                    break
        title = re.sub(r"^[MP]\d+\s*[—\-:：]+\s*", "", title)
        nd.update({"title": title or d.name, "status": _st.get(rid, ""), "meta_source": "fs+register"})

    # ── 內容引用：doc/script → doc/script ─────────────────
    path_index = {n["path"]: k for k, n in nodes.items() if "path" in n}
    name_multi = {}
    for pth in path_index:
        name_multi.setdefault(os.path.basename(pth), []).append(pth)
    rec_prefix = {rid: f"main_problems/{d.name}/" for rid, d in rec_dirs.items()}
    broken = Counter()
    basename_fixed = 0
    for key, node in list(nodes.items()):
        if "path" not in node or node["type"] not in ("doc", "script"):
            continue
        try:
            txt = (REPO / node["path"]).read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        rid = node["record"]
        found = set()
        for mm in REF_ROOT.finditer(txt):
            found.add(mm.group(1))
        for mm in REF_REL.finditer(txt):
            cand = f"main_problems/{mm.group(1)}/{mm.group(2)}"
            found.add(cand)
        for mm in REF_LOCAL.finditer(txt):
            found.add(rec_prefix.get(rid, "") + mm.group(1))
        for cand in found:
            cand = cand.replace("//", "/")
            if not os.path.splitext(cand)[1]:      # 無副檔名 = 目錄或縮寫，不入斷鏈
                continue
            tk = path_index.get(cand)
            if tk is None:
                # 同名唯一 ⟹ 視為跨記錄引用（記錄常以檔名互引，前面寫錯記錄前綴）
                hits = name_multi.get(os.path.basename(cand), [])
                if len(hits) == 1:
                    tk = path_index[hits[0]]
                    cand = hits[0]
                    basename_fixed += 1
            if tk and tk != key:
                edges.append({"s": key, "t": tk, "type": "refs_script" if cand.endswith(".py") else "refs_doc"})
            elif tk is None:
                broken[cand] += 1

    # ── register handoff：記錄 → 記錄 ─────────────────────
    handoffs, ev_count, last_ts = load_register()
    rmeta = load_register_meta()
    rstate = load_register_state()
    for (src, dst), (ts, note) in handoffs.items():
        if f"rec:{src}" in nodes and f"rec:{dst}" in nodes:
            edges.append({"s": f"rec:{src}", "t": f"rec:{dst}", "type": "handoff", "ts": ts, "note": note[:120]})
    for rid in nodes:
        if rid.startswith("rec:"):
            p = rid[4:]
            nodes[rid]["events"] = ev_count.get(p, 0)
            nodes[rid]["last_event"] = last_ts.get(p, "")
            m_ = rmeta.get(p)
            if m_:
                nodes[rid]["last_kind"] = m_["last_kind"]
                nodes[rid]["last_session"] = m_["last_session"]
            st_ = rstate.get(p)
            if st_:
                nodes[rid].update({"rl_state": st_["state"], "rl_verdict": st_["verdict"],
                                   "rl_state_source": st_["state_source"], "rl_owner": st_["owner"],
                                   "rl_flags": st_["flags"]})

    # ── 去重 + 排序 ─────────────────────────────────────
    seen, dedup = set(), []
    for e in edges:
        k = (e["s"], e["t"], e["type"])
        if k in seen:
            continue
        seen.add(k)
        dedup.append(e)
    dedup.sort(key=lambda e: (e["type"], e["s"], e["t"]))

    # ── 統計 ────────────────────────────────────────────
    ntype = Counter(n["type"] for n in nodes.values())
    etype = Counter(e["type"] for e in dedup)
    indeg = Counter(e["t"] for e in dedup)
    indeg_ref = Counter(e["t"] for e in dedup if e["type"] in ("refs_doc", "refs_script"))
    SKIP_ORPHAN = ("/README.md", "/SESSION_START.md", "/01_problem_record.md", "/final_result.md")
    docs_no_in = sum(1 for k, n in nodes.items()
                     if n["type"] == "doc" and indeg_ref.get(k, 0) == 0
                     and not n["path"].endswith(SKIP_ORPHAN))
    scripts_no_in = sum(1 for k, n in nodes.items() if n["type"] == "script" and indeg_ref.get(k, 0) == 0)

    payload = {
        "version": "v11.0",
        "repo": REPO.name,
        "nodes": dict(sorted(nodes.items())),
        "edges": dedup,
        "counts": {"nodes": len(nodes), "edges": len(dedup),
                   "nodes_by_type": dict(ntype), "edges_by_type": dict(etype),
                   "docs_without_inbound_ref": docs_no_in,
                   "scripts_without_inbound_ref": scripts_no_in,
                   "broken_ref_targets": len(broken),
                   "records_by_state": dict(sorted(Counter((n.get("rl_state") or "—") for n in nodes.values()
                                                            if n["type"] == "record").items())),
                   "records_by_verdict": dict(sorted(Counter((n.get("rl_verdict") or "—") for n in nodes.values()
                                                              if n["type"] == "record").items()))},
    }
    # hash 只覆蓋內容（sha / 結構 / 邊），剔除 mtime 與 generated_at ⟹ 重跑必同
    proj = {"nodes": {k: {kk: vv for kk, vv in v.items() if kk != "mtime"} for k, v in payload["nodes"].items()},
            "edges": payload["edges"], "counts": payload["counts"]}
    core = json.dumps(proj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    payload["content_hash"] = hashlib.sha256(core.encode()).hexdigest()

    OUT_DIR.mkdir(exist_ok=True)
    (OUT_DIR / "dag.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")

    state = {
        "version": "v11.0",
        "content_hash": payload["content_hash"],
        "counts": payload["counts"],
        "records": {rid[4:]: {k: nodes[rid].get(k) for k in ("docs", "scripts", "files", "status", "events",
                                                              "rl_state", "rl_verdict", "rl_state_source",
                                                              "rl_owner", "last_kind")}
                    for rid in nodes if rid.startswith("rec:")},
        "broken_refs": dict(sorted(broken.items(), key=lambda kv: (-kv[1], kv[0]))[:50]),
        "broken_classified": _classify_broken(broken, root),
        "orphan_docs": sorted(k[5:] for k, n in nodes.items()
                              if n["type"] == "doc" and indeg_ref.get(k, 0) == 0)[:80],
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    (OUT_DIR / "dag_state.json").write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")

    if not a.quiet:
        print(f"nodes={len(nodes)} edges={len(dedup)} hash={payload['content_hash'][:16]}")
        print("nodes_by_type:", dict(ntype))
        print("edges_by_type:", dict(etype))
        print(f"docs 無入邊（孤兒）: {docs_no_in}｜斷鏈目標: {len(broken)}")

    if a.check:
        print("\n=== 完整性檢查 ===")
        # 1) TOPIC_MAP 與檔案系統對不上
        fs_ids = {k[4:] for k in nodes if k.startswith("rec:")}
        only_map = sorted(set(tm_rows) - fs_ids)
        only_fs = sorted(fs_ids - set(tm_rows))
        print(f"TOPIC_MAP 有但無目錄: {only_map or '無'}")
        print(f"有目錄但 TOPIC_MAP 無: {only_fs or '無'}")
        # 2) 缺四件套
        missing = []
        for rid, d in sorted(rec_dirs.items()):
            need = ["README.md", "SESSION_START.md", "final_result.md"]
            lack = [n for n in need if not (d / n).exists()]
            if lack:
                missing.append(f"{rid}:{','.join(lack)}")
        print(f"缺四件套檔的記錄: {len(missing)}")
        for m_ in missing[:8]:
            print("   ", m_)
        # 3) 斷鏈樣本
        if broken:
            print("斷鏈目標（前 6）:")
            for tgt, c in broken.most_common(6):
                print(f"    {c:3d}× {tgt}")
        # 4) indegree top
        top = sorted(((k, v) for k, v in indeg.items() if k.startswith("file:")), key=lambda x: -x[1])[:5]
        print("被引用最多（前 5）:")
        for k, v in top:
            print(f"    {v:3d}  {k[5:]}")


if __name__ == "__main__":
    main()
