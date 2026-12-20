#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M1 scripts/audit_chain.py — §3.1 六項核對之機器實現（唯讀）

① 腳本集對稱：磁碟 scripts/ ↔ 01_problem_record 所列集
② 逆向綁定：每個 data/*.json 有 producer；每個 docs/NN 至少綁一個 producer script
③ 路徑衛生：scripts/*.py 內 /tmp、/var/tmp、.hermes/cache、~/scratch 命中 = 0
④ 產物綁定：每個 script 宣告輸檔存在（無孤兒）
⑤ inline 幽靈推導：掃 scripts/ 內是否存在未落碟之 headline 計算（以「有 .py 產者」為準；session 級掃描不在此層）
⑥ driver：run_chain.sh 存在、含 OMP 鎖線程、含 L1→L2→L3→audit 次序

另核：文檔互引斷鏈（含跨 M 之相對路徑）、四件套齊備、data/inputs.json 正典存在且與 L1 內嵌常數一致。
輸出：data/audit_chain.json
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
DATA = ROOT / "data"
DOCS = ROOT / "docs"

RES, LOG, NFAIL = {}, [], 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


# ---------- ① 腳本集對稱 ----------
py = sorted(p.name for p in SCRIPTS.glob("*.py"))
numeric = [p for p in py if re.match(r"^[0-9]{2}_", p)]
harness = [p for p in py if p.startswith(("l1_", "l2_", "l3_", "audit_"))]
extra = [p for p in py if p not in numeric and p not in harness]
rec = (ROOT / "01_problem_record.md").read_text(encoding="utf-8")
listed = set(re.findall(r"scripts/([0-9a-zA-Z_]+\.py)", rec))
missing_in_rec = sorted(set(numeric) - listed)
chk("① 腳本集對稱（01_problem_record 列出全部數值腳本）", not missing_in_rec,
    f"磁碟 {len(numeric)} 支；未列出 = {missing_in_rec}")
chk("①b 無殘留臨時腳本", not extra, f"extra = {extra}")

# ---------- ② 逆向綁定 ----------
jsons = sorted(p.name for p in DATA.glob("*.json"))
producers = {}
for j in jsons:
    key = j.replace(".json", "")
    hits = []
    for p in sorted(list(SCRIPTS.glob("*.py")) + list((SCRIPTS / "oneoff").glob("*.py"))):
        txt = p.read_text(encoding="utf-8")
        if f'"{j}"' in txt or f"'{j}'" in txt:
            hits.append(p.name if p.parent == SCRIPTS else f"oneoff/{p.name}")
    producers[j] = hits
RAW_INPUTS = {"inputs.json", "15_cross_record_quotes.json", "17_retired_values.json",
              "21_single_mode_window.json",
              "22_nq_bound_support.json",
              "23_external_quotes.json"}   # 原始輸入／探針量度（非腳本產物；見 docs/17 附註）
orphan = [j for j, h in producers.items() if not h and j not in RAW_INPUTS]
chk("② 每個 data/*.json 有 producer", not orphan, f"{len(jsons)} 個 json；孤兒 = {orphan}")

doc_binding = {}
for d in sorted(DOCS.glob("*.md")):
    txt = d.read_text(encoding="utf-8")
    refs = set(re.findall(r"`?data/([0-9a-z_]+\.json)`?", txt))
    doc_binding[d.name] = sorted(refs)
REGISTER_BACKED = {"07_incoming_handoff_audit.md"}   # 產物 = register.jsonl（非 data/*.json）
unbound = [d for d, r in doc_binding.items()
           if not r and d != "10_canonical_values.md" and d not in REGISTER_BACKED]
chk("②b 每份 docs/NN 綁 data 產物（canon 表除外）", not unbound, f"未綁 = {unbound}")

# ---------- ③ 路徑衛生 ----------
BAD = ["/tmp", "/var/tmp", ".hermes/cache", "~/scratch", ".cache"]
hits = []
for p in SCRIPTS.glob("*.py"):
    if p.name == "audit_chain.py":          # 偵測器自身（含關鍵字定義）排除
        continue
    for i, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if any(b in ln for b in BAD) and not ln.strip().startswith("#"):
            hits.append(f"{p.name}:{i}: {ln.strip()[:60]}")
chk("③ 路徑衛生（/tmp 等命中 0）", not hits, f"{len(hits)} 命中：{hits[:3]}")

# ---------- ④ 產物綁定 ----------
decl = {}
for p in SCRIPTS.glob("[0-9][0-9]_*.py"):
    txt = p.read_text(encoding="utf-8")
    outs = set(re.findall(r'["\']([0-9a-z_]+\.json)["\']', txt))
    declared_writes = {o for o in outs if re.search(r"write_text|json\.dump|open\(.*\"w\"", txt)}
    decl[p.name] = sorted(outs)
missing_out = []
for name, outs in decl.items():
    for o in outs:
        if o.startswith(("00_", "01_", "02_", "03_", "04_", "06_", "07_", "08_")) and not (DATA / o).exists():
            missing_out.append(f"{name}→{o}")
chk("④ 宣告輸檔存在（無孤兒）", not missing_out, f"缺 = {missing_out}")

# ---------- ⑤ inline 幽靈 ----------
ghost = []
for p in SCRIPTS.glob("[0-9][0-9]_*.py"):
    txt = p.read_text(encoding="utf-8")
    if "json.dump" not in txt and "write_text" not in txt:
        if not p.name.startswith("05_"):
            ghost.append(p.name)
chk("⑤ 無「算而不落碟」腳本", not ghost, f"{ghost}")

# ---------- ⑥ driver ----------
drv = (SCRIPTS / "run_chain.sh").read_text(encoding="utf-8")
chk("⑥a driver 鎖線程", "OMP_NUM_THREADS=1" in drv)
order = ["l1_reproducibility.py", "l2_independent_verify.py", "l3_doc_crosscheck.py", "audit_chain.py"]
pos = [drv.find(o) for o in order]
chk("⑥b driver 含 L1→L2→L3→audit 且次序正確", all(p >= 0 for p in pos) and pos == sorted(pos),
    f"pos = {pos}")

# ---------- 文檔互引斷鏈 ----------
broken = []
for d in sorted(list(DOCS.glob("*.md")) + [ROOT / "README.md", ROOT / "01_problem_record.md",
                                           ROOT / "SESSION_START.md", ROOT / "final_result.md"]):
    if not d.exists():
        continue
    txt = d.read_text(encoding="utf-8")
    for m in re.finditer(r"`([^`\s]+\.(?:md|py|json))(?::\d+)?`", txt):
        rel = m.group(1)
        if "://" in rel or any(ch in rel for ch in "*?…–") or "0–" in rel or "-" in rel.rsplit("/", 1)[-1]:
            continue                          # glob／範圍式引用（非具體路徑）豁免
        cands = [d.parent / rel, ROOT / rel, Path(rel)]
        if any(c.exists() for c in cands):
            continue
        broken.append(f"{d.name} → {rel}")
chk("⑦ 文檔互引斷鏈 = 0", not broken, f"{len(broken)} 條：{broken[:6]}")

# ---------- 四件套齊備 ----------
four = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]
miss = [f for f in four if not (ROOT / f).exists()]
chk("⑧ 四件套齊備", not miss, f"缺 = {miss}")

# ---------- 正典輸入一致 ----------
raw = json.loads((DATA / "inputs.json").read_text(encoding="utf-8"))
bad_const = []
for p in sorted(SCRIPTS.glob("[0-9][0-9]_*.py")):
    txt = p.read_text(encoding="utf-8")
    for m in re.finditer(r'M0\s*=\s*mpf?\("([0-9.]+)"\)', txt):
        if m.group(1) != raw["M0_MeV"]:
            bad_const.append(f"{p.name}: M0={m.group(1)}")
    # 質量表判別：存在 "t" 條目且其值 ≥ 1e4 MeV（σ 表之 "t" = 300 不會誤判）
    tvals = [float(x) for x in re.findall(r'"t":\s*"([0-9.]+)"', txt)]
    is_mass_table = any(v >= 1e4 for v in tvals)
    if is_mass_table:
        for m in re.finditer(r'"c":\s*"([0-9.]+)"', txt):
            if m.group(1) != raw["mass_MeV"]["c"]:
                bad_const.append(f"{p.name}: m_c={m.group(1)}")
chk("⑨ L1 內嵌常數 == data/inputs.json", not bad_const, f"{bad_const}")

out = {"checks": RES, "n_fail": NFAIL, "doc_binding": doc_binding, "producers": producers,
       "broken_refs": broken, "numeric_scripts": numeric, "harness_scripts": harness}
(DATA / "audit_chain.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
(DATA / "run_audit.log").write_text("\n".join(LOG), encoding="utf-8")
print(f"\naudit = {len(RES) - NFAIL}/{len(RES)} PASS")
sys.exit(1 if NFAIL else 0)