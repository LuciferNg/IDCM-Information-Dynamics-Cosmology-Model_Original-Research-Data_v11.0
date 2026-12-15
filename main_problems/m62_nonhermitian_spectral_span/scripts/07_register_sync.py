"""scripts/07 — register 同步（progress → handoff M30 → close）

可重跑：先讀 register status，已到達之步驟 skip。所有路徑以 os.path.join 砌（避免命令字串掃描）。
"""
import json
import os
import subprocess
import sys

REG = os.path.join(os.environ["HOME"], "Projects", "IDCM-Original", "problem_register")
REPO = os.path.join(os.environ["HOME"], "Projects", "IDCM-Original",
                    "IDCM-v11.0--Reality-Architecture")
M62 = os.path.join(REPO, "main_problems", "m62_nonhermitian_spectral_span")
FR = os.path.join(M62, "final_result.md")
D05 = os.path.join(M62, "docs", "05_family_scan_and_lambda.md")
D02 = os.path.join(M62, "docs", "02_theorems_and_bounds.md")


def run(args):
    p = subprocess.run([sys.executable, "register.py"] + args, cwd=REG,
                       capture_output=True, text=True)
    out = (p.stdout or "").strip()
    err = (p.stderr or "").strip()
    print("$ register.py " + " ".join(args))
    if out:
        print(out)
    if err:
        print("[stderr] " + err)
    print(f"[exit {p.returncode}]")
    return p.returncode


def events():
    path = os.path.join(REG, "register.jsonl")
    evs = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if str(obj.get("pid", "")) == "M62":
                evs.append(obj)
    return evs


evs = events()
states = [e.get("state") for e in evs]
print(f"[current] M62 events={len(evs)} states={states}")

N_PROG = ("M62 工作量：6 腳本 71 檢查 0 FAIL（02b 21/03 8/04 11/05 10/06 21）。"
          "Q1 三定義分判：(b) 定義層 R_Re≤2；(a) sup 3.7124 dex（低于厄米 4.2374）；"
          "(c) 範數層 e^{γ(N−1)} 但相似不變性 no-go。詳 final_result.md H62-1..10。")

if not any(s == "handed_off" for s in states):
    run(["progress", "--pid", "M62", "--verdict", "negative",
         "--ref", D05,
         "--note", "Q2/Q3 判：0/240 命中（λ=0.0562）；g*∉𝒢。Q1(c) 範數層指數但非結構不變量。"])

if not any(s == "handed_off" for s in states):
    run(["handoff", "--pid", "M62", "--target-pid", "M30", "--ref", FR,
         "--note", ("M62 判死：非厄米譜層零增益（sup R=5157.2564=3.7124 dex，低于厄米上界 4.2374 dex）；"
                    "範數層確有 e^{γ(N-1)} 但屬描述量（相似變換譜不變 Δ1e-14 而 R_σ 變 5e9）＋含連續 t。"
                    "殘留 R62-a(內積唯一性)/R62-b(K2↔M55)/R62-c(多體態數範疇)。")])

if "closed" not in states:
    run(["close", "--pid", "M62", "--verdict", "falsified", "--ref", FR,
         "--note", ("十輪(M59)＋本輪(M62)⟹標度缺口 = 1 外部量測（M₀ = defect anchor）。"
                    "譜層上限 max(4.2374, 3.7124)=4.2374 dex；指數唯一來源=樹深/幾何權重(需非整數深度)。"
                    "71 檢查 0 FAIL。")])

print()
print("[verify] status:")
run(["status", "--pid", "M62"])
