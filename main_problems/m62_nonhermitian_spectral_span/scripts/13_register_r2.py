"""scripts/13 — R2 register 同步（progress → close；verdict 維持 falsified）"""
import json
import os
import subprocess
import sys

REG = os.path.join(os.environ["HOME"], "Projects", "IDCM-Original", "problem_register")
M62 = os.path.join(os.environ["HOME"], "Projects", "IDCM-Original",
                   "IDCM-v11.0--Reality-Architecture", "main_problems", "m62_nonhermitian_spectral_span")
FR = os.path.join(M62, "final_result.md")
D07 = os.path.join(M62, "docs", "07_r62a_metric_no_go.md")
D08 = os.path.join(M62, "docs", "08_r62c_state_count.md")


def run(args):
    p = subprocess.run([sys.executable, "register.py"] + args, cwd=REG, capture_output=True, text=True)
    print("$ register.py " + " ".join(a if not a.startswith(os.environ["HOME"]) else "~…" for a in args))
    if p.stdout.strip():
        print(p.stdout.strip())
    if p.stderr.strip():
        print("[stderr] " + p.stderr.strip())
    print(f"[exit {p.returncode}]")
    return p.returncode


def kinds():
    path = os.path.join(REG, "register.jsonl")
    ks = []
    for line in open(path):
        line = line.strip()
        if not line:
            continue
        try:
            o = json.loads(line)
        except json.JSONDecodeError:
            continue
        if o.get("pid") == "M62":
            ks.append(o.get("kind"))
    return ks


k = kinds()
print(f"[current] M62 kinds = {k}")
if k[-1] == "closed":
    print("[skip] 已 closed")
else:
    run(["progress", "--pid", "M62", "--verdict", "falsified", "--ref", D07,
         "--note", ("R2：R62-a 判閉 —— 定理 G：∀ 正定內積 G，κ_G(H) ≥ R_λ(H)，min_G κ_G = R_λ（G=S†S 已達 1e−13）；"
                    "不變內積維數 45（三路）= dof 44 ⟹ 「唯一內積」假。R62-c 判死於整數牆（2^88 容量够，log2T=68.568∉ℤ）；"
                    "自由指數近命中 4·3^42 dev 0.0218% 但 λ_loc=1.98 ⟹ 噪音。31 檢查 0 FAIL。")])
    run(["close", "--pid", "M62", "--verdict", "falsified", "--ref", FR,
         "--note", ("R2 收口：Q4 由定性「描述量」升級為【無條件下界】——任何內積下 reach ≥ 譜層（3.7124 dex），"
                    "min 恰等於譜層 ⟹ non-Hermitian 永不能供更小標度比。R62-c 死於整數／丟番圖牆（非容量）。"
                    "全記錄 134 檢查 0 FAIL（R1 103 ＋ R2 31）。總述不變：缺口 = 1 外部量測（M₀ = defect anchor）。")])

print()
run(["status", "--pid", "M62"])
