#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/30 — Handoff 賬目審計（read-only 掃 register.jsonl）
產物: data/30_handoff_audit.json

檢查：
  H1 出向（pid = M35）逐條列出：ts / target / kind / ref 存在？
  H2 入向（target = M35）逐條列出：來源 / 是否已回應
  H3 出向 ref 路徑是否存在（斷鏈）
  H4 版本方向：v11 → v10 是否出現（逆向，政策禁）
  H5 重複：同一 (target, ref, note 前 40 字) 出現 >1 次
  H6 入向未回應（待承接）
  H7 register 污染（pid=M35 但 ref 指向他 M 目錄）
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V11 = os.path.dirname(os.path.dirname(ROOT))          # .../IDCM-v11.0--Reality-Architecture
IDCM = os.path.dirname(V11)                          # .../IDCM-Original
REG = os.path.join(IDCM, "problem_register")

candidates = [os.path.join(REG, f) for f in ("register.jsonl", "events.jsonl", "register.events.jsonl")]
path = next((p for p in candidates if os.path.exists(p)), None)
rows = []
if path:
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except Exception:
            pass

def pid_of(r):
    return r.get("pid") or r.get("problem") or ""

def tgt_of(r):
    return r.get("target") or r.get("target_pid") or ""

out_rows = [r for r in rows if pid_of(r) == "M35" and "hand" in str(r.get("kind", r.get("event", "")))]
in_rows = [r for r in rows if tgt_of(r) == "M35" and "hand" in str(r.get("kind", r.get("event", "")))]

def ref_exists(ref):
    if not ref:
        return None
    base = ref if not ref.startswith("..") else os.path.normpath(os.path.join(V11, "main_problems", "m35_stage2_pair_extension_audit", ref))
    return os.path.exists(base) or os.path.exists(os.path.normpath(os.path.join(V11, ref)))

out_list, dangling, dup = [], [], {}
for r in out_rows:
    ref = r.get("ref", "")
    ok = ref_exists(ref)
    out_list.append({"ts": r.get("ts"), "target": tgt_of(r), "kind": r.get("kind"),
                     "ref": ref, "ref_exists": ok,
                     "note_head": (r.get("note", "") or "")[:48]})
    if ok is False:
        dangling.append(ref)
    key = (tgt_of(r), ref, (r.get("note", "") or "")[:40])
    dup[key] = dup.get(key, 0) + 1

in_list = []
for r in in_rows:
    in_list.append({"ts": r.get("ts"), "from": pid_of(r),
                    "addressed": r.get("addressed", r.get("replied", None)),
                    "note_head": (r.get("note", "") or "")[:48]})

reverse = [r for r in out_rows if "v10" in str(r.get("version", "")) or "v10" in str(r.get("target_version", ""))]

# H7：pid=M35 但 ref 不指向本目錄 ⟹ 他人以錯誤 --pid 落庫（register 污染）
SELF_TAG = "m35_stage2_pair_extension_audit"
pollution = [{"ts": r.get("ts"), "kind": r.get("kind"), "target": tgt_of(r),
              "ref": r.get("ref"), "note_head": (r.get("note", "") or "")[:80]}
             for r in rows if pid_of(r) == "M35"
             and r.get("ref") and SELF_TAG not in r["ref"]]
dups = {f"{k[0]}|{k[1]}|{k[2]}": v for k, v in dup.items() if v > 1}
unanswered = []
try:
    import subprocess
    R = os.path.join(IDCM, "problem_register", "register.py")
    out = subprocess.run(["/usr/bin/python3", R, "status", "--pid", "M35"],
                         capture_output=True, text=True, cwd=os.path.join(IDCM, "problem_register")).stdout
    m = re.search(r"待承接\s*(\d+)", out)
    pending = int(m.group(1)) if m else None
    for line in out.splitlines():
        if "[已回應]" not in line and "handed_off" in line:
            unanswered.append(line.strip()[:120])
except Exception as e:  # pragma: no cover
    pending = None
    unanswered = [f"status 讀取失敗：{e}"]

rep = {
    "register_file": path,
    "rows_total": len(rows),
    "outgoing_count": len(out_list),
    "incoming_count": len(in_list),
    "outgoing": out_list,
    "incoming": in_list,
    "dangling_refs": dangling,
    "duplicates": dups,
    "reverse_version": reverse,
    "pollution_rows": pollution,
    "unanswered": unanswered,
    "pending_from_status": pending,
    "result_line": (f"out {len(out_list)}｜in {len(in_list)}｜dangling {len(dangling)}｜"
                    f"dup {len(dups)}｜reverse {len(reverse)}｜pollution {len(pollution)}｜pending {pending}"),
}
with open(os.path.join(ROOT, "data", "30_handoff_audit.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/30 — Handoff 賬目審計 ===")
print(f"register: {path}（rows {len(rows)}）")
print(f"[出向 {len(out_list)}]")
for x in out_list:
    print(f"  {x['ts'][:19]} → {x['target']:5s} ref_ok={x['ref_exists']}  {x['note_head']}")
print(f"[入向 {len(in_list)}]")
for x in in_list:
    print(f"  {x['ts'][:19]} ← {x['from']:5s} addressed={x['addressed']}  {x['note_head']}")
print(f"[斷鏈] {dangling}")
print(f"[重複] {dups}")
print(f"[逆向] {len(reverse)}")
print(f"[未回應] {len(unanswered)}")
print(f"result_line = {rep['result_line']}")
print(f"data -> {os.path.join(ROOT,'data','30_handoff_audit.json')}")