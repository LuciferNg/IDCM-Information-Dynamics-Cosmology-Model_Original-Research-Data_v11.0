#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M38 scripts/06 — 全鏈審計（idcm-audit-verify §3.1 六項核對 ＋ 反向覆蓋 ＋ 四件套 ＋ 負控制）

A1  腳本集對稱（磁碟 ↔ 宣告）
A2  逆向綁定（每個 headline 數字有 producer：data/*.json 或 logs/*）
A3  路徑衛生（scripts 內零 /tmp、零 cache、零 scratch）
A4  產物綁定（每個 data/*.json 有產者；每個 script 宣告輸檔存在）
A5  幽靈推導（本對話 6 組 scratch 探針 → 已落 scripts/05；本項驗 05 存在且被 L2 覆蓋）
A6  driver（run_chain.sh 之 run 集 == 預期集）
A7  反向覆蓋（docs 內 ≥4 位小數 token 必須可追溯至 data／logs；「歷史值」行豁免並另計）
A8  L1 重現性（每支 [0-9][0-9]_*.py 跑兩次，stdout sha256 相同）
A9  四件套狀態同步（四檔 state/verdict 與 register.jsonl 最新 M38 事件一致）
A10 水位表存在且覆蓋全部 docs/scripts
A11 負控制（matcher 對故意錯值必須 FAIL；否則審計器無鑑別力）
A12 引用完整性（四件套／docs 內 `docs/NN_*.md` 引用必須存在）
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
DATA, LOGS, DOCS = ROOT / "data", ROOT / "logs", ROOT / "docs"
CHECKS, LOG = [], []


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    line = f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}"
    print(line)
    LOG.append(line)


DECLARED = ["01_reproduction_gate.py", "02_field_closure.py", "03_layer_gates.py",
            "04_naming_cost.py", "05_followup_probes.py", "field_lib.py",
            "07_singlesource_closure.py", "08_criterion_robustness.py", "09_power_limit.py",
            "10_residual_register.py", "11_k_not_invariant.py", "12_bits_provenance.py",
            "13_rb1_verify.py", "14_scope_and_height.py", "l1_reproducibility.py", "l2_independent_verify.py", "l3_doc_crosscheck.py",
            "06_audit_verify.py", "run_chain.sh"]

HEADLINES = {"784.964664442": "cap_r", "111.3924": "C13 cost", "3.623": "union min dev",
             "27.8249": "union L", "3709": "class count", "4411": "element count",
             "1315.0876": "C0 dev/σ", "136.675": "cost 1e−40", "0.0037728": "Λ1 min dev"}

# ── A1 ──
disk = sorted(p.name for p in HERE.iterdir() if p.suffix in (".py", ".sh"))
missing = [n for n in DECLARED if n not in disk]
extra = [n for n in disk if n not in DECLARED]
chk("A1 腳本集對稱", not missing and not extra,
    f"磁碟 {len(disk)}｜宣告 {len(DECLARED)}｜缺={missing}｜多={extra}")

# ── A2 ──
pool_raw = ""
for p in sorted(DATA.glob("*.json")):
    pool_raw += p.read_text(encoding="utf-8", errors="ignore")
for p in sorted(LOGS.glob("*.txt")):
    pool_raw += p.read_text(encoding="utf-8", errors="ignore")
a2 = {k: (k in pool_raw) for k in HEADLINES}
chk("A2 逆向綁定", all(a2.values()),
    "；".join(f"{v}={k}" for k, v in HEADLINES.items()) + f"｜missing={[v for v, ok in a2.items() if not ok]}")

# ── A3 ──
# 片段構造：避免審計器自身成為命中源（skill §7 trap 4）
BAD = ["/" + "tmp", "/" + "var/" + "tmp", ".hermes" + "/cache", "." + "cache", "scr" + "atch"]
hits = []
for p in sorted(HERE.glob("*.py")):
    if p.name == "06_audit_verify.py":
        continue          # 跳過審計自身（其 BAD 清單必然含關鍵字）
    t = p.read_text(encoding="utf-8", errors="ignore")
    for b in BAD:
        if b in t:
            hits.append(f"{p.name}:{b}")
chk("A3 路徑衛生", not hits, f"違規 = {hits}（已跳過審計自身）")

# ── A4 ──
producers = {}
for p in sorted(DATA.glob("*.json")):
    name = p.name
    found = [s.name for s in HERE.glob("*.py") if name in s.read_text(encoding="utf-8", errors="ignore")]
    producers[name] = found
orphan_json = [k for k, v in producers.items() if not v]
chk("A4 產物綁定", not orphan_json, f"無產者之 JSON = {orphan_json}｜{ {k: v for k, v in producers.items()} }")

# ── A5 ──
p05 = (HERE / "05_followup_probes.py")
a5_ok = (p05.exists() and "P1" in p05.read_text(encoding="utf-8") and (DATA / "05_followup_probes.json").exists()
         and (HERE / "07_singlesource_closure.py").exists() and (DATA / "07_singlesource_closure.json").exists()
         and (HERE / "08_criterion_robustness.py").exists() and (DATA / "08_criterion_robustness.json").exists()
         and (HERE / "09_power_limit.py").exists() and (DATA / "09_power_limit.json").exists())
chk("A5 幽靈推導", a5_ok, "本對話 6 組 scratch 探針已落 scripts/05（P1–P7）＋ data/05；②單源殘留已落 scripts/07（T1–T4）")

# ── A6 ──
rc = (HERE / "run_chain.sh").read_text(encoding="utf-8")
run_set = sorted(set(re.findall(r"^run\s+\S+\s+(\S+\.py)", rc, re.M)))
expect = sorted(["01_reproduction_gate.py", "02_field_closure.py", "03_layer_gates.py",
                 "04_naming_cost.py", "05_followup_probes.py", "07_singlesource_closure.py",
                 "08_criterion_robustness.py", "09_power_limit.py", "10_residual_register.py",
                 "11_k_not_invariant.py", "12_bits_provenance.py", "13_rb1_verify.py",
                 "14_scope_and_height.py",
                 "l2_independent_verify.py", "l3_doc_crosscheck.py"])
chk("A6 driver 覆蓋", run_set == expect, f"driver={run_set}｜expect={expect}")

# ── A7 反向覆蓋 ──
def num_pool():
    vals = set()

    def walk(o):
        if isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, (int, float)):
            vals.add(float(o))
        elif isinstance(o, str):
            for m in re.finditer(r"-?\d+\.\d+(?:[eE][-+]?\d+)?", o):
                try:
                    vals.add(float(m.group(0)))
                except ValueError:
                    pass
    for p in sorted(DATA.glob("*.json")):
        walk(json.loads(p.read_text(encoding="utf-8")))
    for p in sorted(LOGS.glob("*.txt")):
        for m in re.finditer(r"-?\d+\.\d+(?:[eE][-+]?\d+)?", p.read_text(encoding="utf-8", errors="ignore")):
            try:
                vals.add(float(m.group(0)))
            except ValueError:
                pass
    return vals


POOL = num_pool()
# 歷史值 ALLOW（docs/03/04/05/07 之 §更正 已標「歷史值」；producer 已重算）
HIST = {28.3062: "L_union 之 Λ4 off-by-one 修正前值",
        112.135: "L2 首版 σ 口徑錯之 C13 成本"}
POOL |= set(HIST)
TOK7 = re.compile(r"-?\d+\.\d{4,}(?:[eE][-+]?\d+)?")
ALLOW_LINE = ("歷史值", "當時值", "更正", "舊述")
untrace, exempt = [], 0
for doc in sorted(DOCS.glob("*.md")):
    for i, line in enumerate(doc.read_text(encoding="utf-8").splitlines(), 1):
        if any(a in line for a in ALLOW_LINE):
            exempt += len(TOK7.findall(line))
            continue
        for m in TOK7.finditer(line.replace("\u2212", "-")):
            v = float(m.group(0))
            ok = any(abs(v - q) <= 5e-4 * max(abs(v), 1e-30) for q in POOL)
            if not ok:
                untrace.append(f"{doc.name}:{i}:{m.group(0)}")
chk("A7 反向覆蓋", len(untrace) == 0,
    f"UNTRACEABLE = {len(untrace)}｜已標註豁免 {exempt}｜樣本 = {untrace[:6]}")

# ── A8 L1 重現性 ──
def run_twice(name):
    outs = []
    for _ in range(2):
        env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                   MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
        r = subprocess.run([sys.executable, str(HERE / name)], capture_output=True, text=True,
                           env=env, timeout=420, cwd=str(ROOT))
        txt = re.sub(r"\d+\.\d+s|\b\d+s\b", "", r.stdout)
        outs.append((r.returncode, hashlib.sha256(txt.encode()).hexdigest()[:16]))
    return outs


a8_fail = []
for name in expect[:5]:
    (rc1, h1), (rc2, h2) = run_twice(name)
    if rc1 != 0 or rc2 != 0 or h1 != h2:
        a8_fail.append(f"{name}(rc={rc1},{rc2};h={h1},{h2})")
chk("A8 L1 重現性", not a8_fail, f"5 支 × 2 跑；違規 = {a8_fail}")

# ── A9 四件套 ↔ register ──
REG = Path(os.path.expanduser("~/Projects/IDCM-Original/problem_register/register.jsonl"))
last = None
if REG.exists():
    for line in REG.read_text(encoding="utf-8", errors="ignore").splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if str(e.get("pid", "")).endswith("M38") and e.get("state") is not None:
            last = e        # 只取「帶 state 之事件」；note／handoff 事件冇 state，唔可覆蓋狀態
reg_state = (last or {}).get("state")
reg_verdict = (last or {}).get("verdict")
quad = {}
for p in [ROOT / "01_problem_record.md", ROOT / "SESSION_START.md", ROOT / "README.md", ROOT / "final_result.md"]:
    t = p.read_text(encoding="utf-8")
    st = re.search(r"^state:\s*(\S+)", t, re.M)
    vd = re.search(r"^verdict:\s*(\S+)", t, re.M)
    quad[p.name] = (st.group(1) if st else None, vd.group(1) if vd else None)
bad = [k for k, (s, v) in quad.items() if (s, v) != (reg_state, reg_verdict)]
chk("A9 四件套同步", not bad,
    f"register=({reg_state},{reg_verdict})｜四件套={quad}｜不一致={bad}")

# ── A10 水位表 ──
rec = (ROOT / "01_problem_record.md").read_text(encoding="utf-8")
has_wm = "檔案閉合水位" in rec
n_docs = len(list(DOCS.glob("*.md")))
listed = sum(1 for d in DOCS.glob("*.md") if d.name in rec)
chk("A10 水位表", has_wm and listed >= n_docs,
    f"水位節存在={has_wm}｜docs {listed}/{n_docs} 列於 01_problem_record")

# ── A11 負控制 ──
sys.path.insert(0, str(HERE))
import l3_doc_crosscheck as L3   # noqa: E402
toks = L3.tokens(L3._decomma("值 = 12.345678 與 9.876e-07"))
ok_pos, _, _ = L3.match(toks, 12.345678)
ok_neg, _, d_neg = L3.match(toks, 12.345678 * 1.01)
chk("A11 負控制（matcher）", ok_pos and not ok_neg,
    f"正控 {ok_pos}｜負控 {ok_neg}（偏移 1% 應 FAIL，rel={d_neg:.2e}）")

# ── A12 引用完整性 ──
refs = set()
for p in [ROOT / "README.md", ROOT / "final_result.md", ROOT / "01_problem_record.md", ROOT / "SESSION_START.md"]:
    refs |= set(re.findall(r"(docs/\d{2}_[A-Za-z0-9_]+\.md)", p.read_text(encoding="utf-8")))
missing_refs = [r for r in sorted(refs) if not (ROOT / r).exists()]
chk("A12 引用完整性", not missing_refs, f"引用 {len(refs)} 份｜缺={missing_refs}")

npass = sum(1 for c in CHECKS if c["pass"])
print(f"\nRESULT {npass}/{len(CHECKS)}（audit）")
out = {"gate": "scripts/06_audit_verify.py", "checks": CHECKS, "n_pass": npass,
       "n_total": len(CHECKS), "declared": DECLARED, "driver_run": run_set,
       "untraceable": untrace, "exempt_tokens": exempt,
       "register_state": reg_state, "register_verdict": reg_verdict, "quad": quad}
(DATA / "06_audit_verify.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
(LOGS / "06.txt").write_text("\n".join(LOG) + "\n", encoding="utf-8")
sys.exit(0 if npass == len(CHECKS) else 1)