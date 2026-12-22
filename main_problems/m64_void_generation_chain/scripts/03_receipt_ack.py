#!/usr/bin/env python3
"""M64 scripts/03 — 回執 ack：M64 → M52、M54（v11 同版本；只 register）

入向 2 條（2026-12-22 T22:16 M52、T22:18 M54）已覆核：
  M52：01_problem_record §十七【更正（2026-12-22，M64 誤引通告；原文保留不動）】已加；
        docs/72_r46_stabilizer.md 記錄表一致；『docs 全 0 命中』（更正前）成立。
  M54：docs/10_correction_m16_miscitation.md 存在（V1–V5）；docs/04/07/08 附註＋README/SESSION_START/
        final_result 已附 ⇒ 7 檔；V5（v10 0 命中）已獨立覆核；R33 連引要求成立（M50 README §216–220）。
  register 語意：「已回應」= 本 pid 其後向來源發 handed_off（ts>=incoming）⟹ 本腳本做 ack 即 待承接→0。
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
    "M52": "回執（M64 收訖）：§十七【更正】已覆核（原文保留、更正三條齊）；docs/72 記錄表一致；『附 relpath』建議收訖。我方 F1′ 採：3/3′ 真出處＝M50 R29 ＋ 連 R33（≥2 bit）；『存在成本 k』列為未註冊量、不用。無請求。",
    "M54": "回執（M64 收訖）：docs/10 ＋ 7 檔附註已覆核；V1–V5 與我方一致（v10 0 命中我亦已獨立核）；接受『引 3/3′ 1 bit 須連 R33（≥2 bit）』；FD1–FD5 不變、FD4 措辭更正（k≥1 不用；實質＝λ=2/123、⟨W⟩²=123/2、V 無 ∂_t）收訖。無請求。",
}

for tgt, n in NOTES.items():
    print(f"ack len M64→{tgt} = {len(n)} chars" + ("  ⚠ >200" if len(n) > 200 else ""))
    if len(n) > 200:
        sys.exit("NOTE TOO LONG — abort")

rows = [json.loads(l) for l in REG.read_text(encoding="utf-8").splitlines() if l.strip()]

for tgt, n in NOTES.items():
    inc = [r for r in rows if r.get("target_pid") == "M64" and r.get("pid") == tgt
           and r.get("kind") == "handed_off"]
    if not inc:
        print(f"{tgt}: 無入向，skip"); continue
    last_in = max(r["ts"] for r in inc)
    rep = [r for r in rows if r.get("pid") == "M64" and r.get("target_pid") == tgt
           and r.get("kind") == "handed_off" and r.get("ts", "") >= last_in]
    if rep:
        print(f"{tgt}: 已有回執（ts {rep[-1]['ts']}），skip"); continue
    cmd = [sys.executable, "register.py", "handoff", "--pid", "M64",
           "--target-pid", tgt, "--ref", REF, "--note", n]
    r = subprocess.run(cmd, cwd=str(PR), capture_output=True, text=True)
    print(f"→ {tgt}: rc={r.returncode}: {(r.stdout or r.stderr).strip()[:160]}")

st = subprocess.run([sys.executable, "register.py", "status", "--pid", "M64"],
                    cwd=str(PR), capture_output=True, text=True)
print("\n" + "\n".join(l for l in st.stdout.splitlines()
                        if ("incoming" in l or "<< " in l or "v11.0/M64" in l)))
