#!/usr/bin/env python3
"""M64 scripts/02 — 誤引 handoff：M64 → M54、M52（v11 同版本；只發 register，唔改對方檔）

背景：M64 重現閘 R5 FAIL（見 docs/01_reproduce_gate.md）。
  M54 `01_problem_record.md` §三 F1／§一 與 M52 `01_problem_record.md` §十七
  引「M16：k = Σlog₂(1/ε)；k = 0 唔係不動點 ⟹ k ≥ 1；1 bit = 3/3′ 手性」= 誤引。
  M16 記錄面 61 檔（.md/.py）0 命中；M16 自身 k = 度集基數／成員數 = 3。
  真出處 3/3′ 之 1 bit = Out(A₅) ≅ ℤ₂ → M50 R29（同輪成本上調 ≥ 2 bit）。
  「存在成本 k = Σlog₂(1/ε)」v11 無原始出處 = 未註冊量。

本腳本：
  · 兩目標各 2 條 note（每條 ≤200 字；防 register build 硬截斷）
  · 先查 register.jsonl 有無已發（idempotent；已發即 skip）
  · 發完讀回 jsonl 核 note 長度與尾句（未截斷）
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT
while not (REPO / "main_problems").is_dir():
    REPO = REPO.parent
PR = REPO.parent / "problem_register"
REG = PR / "register.jsonl"
REF = "../IDCM-v11.0--Reality-Architecture/main_problems/m64_void_generation_chain/docs/01_reproduce_gate.md"

NOTES = {
    "M54": [
        "誤引通告（§三 F1／§一；M64 重現閘）：你引『M16：k=Σlog₂(1/ε)；k=0 唔係不動點 ⟹ k≥1；1 bit=3/3′ 手性』係誤引——M16 樹 61 檔 0 命中，其 k=度集基數=3；M55 追加之三已撤回同款引用。",
        "續上：真出處 3/3′ 1 bit=M50 R29（同輪成本上調 ≥2 bit）；『存在成本 k=Σlog₂(1/ε)』v11 無原始出處。請 append-only 更正此二處；FD4 判詞是否受影響請你自裁（M64 判：λ=2/123、⟨W⟩²=123/2、V 無 ∂_t 皆不依賴 k）。詳 M64 docs/01_reproduce_gate.md。",
    ],
    "M52": [
        "誤引通告（§十七 概念附註；M64 重現閘，v11）：你寫『存在成本 = bit 容量 k = Σ log₂(1/ε)（M16 準則）』係誤引——M16 樹 61 檔 0 命中，其 k=度集基數=3；M55 追加之三已撤回同款引用。",
        "續上：『虛空不穩定之操作版 k≥1；最小=1 bit=3/3′ 手性』中 3/3′ 真出處=M50 R29（該輪成本上調：{3/3′}+{88 直積 ℤ₂} ≥2 bit，非 1 bit）。『存在成本 k』v11 無原始出處。請 append-only 更正。詳 M64 docs/01_reproduce_gate.md。",
    ],
}

for tgt, parts in NOTES.items():
    for i, p in enumerate(parts, 1):
        print(f"note len M64→{tgt} #{i} = {len(p)} chars" + ("  ⚠ >200" if len(p) > 200 else ""))
        if len(p) > 200:
            sys.exit("NOTE TOO LONG — abort before sending")


def existing(tgt):
    n = 0
    for line in REG.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get("pid") == "M64" and r.get("target_pid") == tgt and r.get("kind") == "handed_off":
            if "誤引通告" in (r.get("note") or "") or "續上" in (r.get("note") or ""):
                n += 1
    return n


for tgt, parts in NOTES.items():
    have = existing(tgt)
    print(f"\n→ target {tgt}: already sent {have}/{len(parts)}")
    if have >= len(parts):
        print("   skip（已發）")
        continue
    for i, p in enumerate(parts, 1):
        if i <= have:
            continue
        cmd = [sys.executable, "register.py", "handoff", "--pid", "M64",
               "--target-pid", tgt, "--ref", REF, "--note", p]
        r = subprocess.run(cmd, cwd=str(PR), capture_output=True, text=True)
        print(f"   send #{i} rc={r.returncode}: {(r.stdout or r.stderr).strip()[:160]}")

# 讀回核（note 長度／尾句）
print("\n讀回 register.jsonl 核：")
rows = [json.loads(l) for l in REG.read_text(encoding="utf-8").splitlines() if l.strip()]
mine = [r for r in rows if r.get("pid") == "M64" and r.get("kind") == "handed_off"]
for r in mine:
    n = r.get("note") or ""
    print(f"  {r['ts'][:19]} → {r.get('target_pid')}  len={len(n)}  trunc={'yes' if len(n) == 200 else 'no'}  tail=…{n[-24:]}")
print("total M64 handoffs =", len(mine))
