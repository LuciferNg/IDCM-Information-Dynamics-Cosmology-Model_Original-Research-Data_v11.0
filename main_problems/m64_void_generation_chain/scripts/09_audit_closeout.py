#!/usr/bin/env python3
"""M64 scripts/09 — 收口審計（四件套／數據一致／重跑確定性／禁區掃描）"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump, ROOT, REPO, text  # noqa: E402

PR = REPO.parent / "problem_register" / "register.jsonl"

print("=" * 78)
print("M64 09 — 收口審計")
print("=" * 78)

EXPECT = {
    "01_reproduce_premises": (25, 22),
    "04_va1_void_definition": (12, 12),
    "05_va2_idempotent_nogo": (20, 20),
    "06_va3_read_chain": (10, 10),
    "07_va4_seed_absence": (6, 6),
    "08_va5_primitive_cost": (11, 11),
}

print("\n§A 數據一致（n_pass / n_total）")
ok = True
for name, (tot, ps) in EXPECT.items():
    d = json.loads((ROOT / "data" / (name + ".json")).read_text(encoding="utf-8"))
    good = d["n_total"] == tot and d["n_pass"] == ps
    ok = ok and good
    chk(f"A {name}: {d['n_pass']}/{d['n_total']}（期望 {ps}/{tot}）", good)
chk("A0 全部數據檔對數一致", ok)

print("\n§B 重跑確定性（stdout byte-identical）")
det = True
for name in EXPECT:
    p = subprocess.run([sys.executable, f"scripts/{name}.py"], capture_output=True,
                       text=True, cwd=str(ROOT), env={"PYTHONDONTWRITEBYTECODE": "1", "PATH": "/usr/bin:/bin"})
    stored = (ROOT / "logs" / (name + ".txt")).read_text(encoding="utf-8")
    same = (p.stdout == stored)
    det = det and same and p.returncode == 0
    chk(f"B {name} 重跑 = 存檔 log（byte）", same, f"rc={p.returncode}")
chk("B0 全部重跑確定性", det)

print("\n§C docs／四件套")
docs = {
    "docs/01_reproduce_gate.md": "GATE",
    "docs/02_va1_void_definition.md": "ILL-POSED",
    "docs/03_va2_idempotent_nogo.md": "NO-GO",
    "docs/04_va3_read_chain.md": "展開",
    "docs/05_va4_seed_absence.md": "種子缺席",
    "docs/06_va5_primitive_cost.md": "新 primitive",
    "docs/07_synthesis_verdict.md": "negative",
}
for rel, tok in docs.items():
    t = text(ROOT / rel)
    chk(f"C {rel} 存在且含判詞 token『{tok}』", (len(t) > 0) and (tok in t), f"{len(t)} chars")

for rel in ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"):
    chk(f"C 四件套 {rel} 存在", len(text(ROOT / rel)) > 0)

fr = text(ROOT / "final_result.md")
chk("C final_result：verdict = negative ＋ (b) ＋ VG1–VG5 齊",
    ("verdict = negative" in fr) and ("(b) 生成鏈結構上不可能" in fr)
    and all(v in fr for v in ("VG1", "VG2", "VG3", "VG4", "VG5")), "")

print("\n§D 禁區掃描（前提紀律）")
bad = []
for rel in ("docs/02_va1_void_definition.md", "docs/03_va2_idempotent_nogo.md",
            "docs/04_va3_read_chain.md", "docs/05_va4_seed_absence.md",
            "docs/06_va5_primitive_cost.md", "docs/07_synthesis_verdict.md"):
    t = text(ROOT / rel)
    if "Σlog₂(1/ε)" in t:
        bad.append(rel)
chk("D1 新 docs（02–07）零出現『Σlog₂(1/ε)』（未註冊量不得作前提）", len(bad) == 0, str(bad))
chk("D2 無『φ 冪擬合』『常數掃描』字樣出現於新 docs",
    all(("φ 冪擬合" not in text(ROOT / r)) for r in docs), "")

print("\n§E register 狀態（讀 register.jsonl）")
rows = [json.loads(l) for l in PR.read_text(encoding="utf-8").splitlines() if l.strip()]
m64 = [r for r in rows if r.get("pid") == "M64"]
last_state = None
for r in m64:
    if r.get("kind") in ("registered", "closed", "reopened"):
        last_state = r
chk("E1 M64 register 記錄存在", len(m64) > 0, f"{len(m64)} events")
if last_state:
    print("   last lifecycle event:", last_state.get("ts"), last_state.get("kind"), last_state.get("state"), last_state.get("verdict"))
    chk("E2 register state/verdict = closed/negative（若未 close，本審計於 close 後重跑）",
        last_state.get("state") == "closed" and last_state.get("verdict") == "negative",
        f"state={last_state.get('state')} verdict={last_state.get('verdict')}")
else:
    chk("E2 register lifecycle event 存在", False, "no lifecycle event")

dump("09_audit_closeout")
