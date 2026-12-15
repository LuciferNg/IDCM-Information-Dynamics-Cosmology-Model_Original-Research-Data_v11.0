"""scripts/14 — 向 M30 通報 R2 收口（R62-a／R62-c 已閉，缺口清單應更新）"""
import json
import os
import subprocess
import sys

REG = os.path.join(os.environ["HOME"], "Projects", "IDCM-Original", "problem_register")
M62 = os.path.join(os.environ["HOME"], "Projects", "IDCM-Original",
                   "IDCM-v11.0--Reality-Architecture", "main_problems", "m62_nonhermitian_spectral_span")
D07 = os.path.join(M62, "docs", "07_r62a_metric_no_go.md")

# 已發過 R2 通報即 skip
path = os.path.join(REG, "register.jsonl")
seen = False
for line in open(path):
    line = line.strip()
    if not line:
        continue
    try:
        o = json.loads(line)
    except json.JSONDecodeError:
        continue
    if o.get("pid") == "M62" and o.get("kind") == "handed_off" and o.get("owner") == "M30" \
            and "R2" in (o.get("note") or ""):
        seen = True
print("[seen R2 handoff]", seen)
if not seen:
    p = subprocess.run([sys.executable, "register.py", "handoff", "--pid", "M62",
                        "--target-pid", "M30", "--ref", D07,
                        "--note", ("R2 收口通報（請更新缺口清單）：R62-a 已閉（定理 G：∀ 正定內積 G，κ_G(H) ≥ R_λ；"
                                   "min_G κ_G = R_λ，G=S†S 達成；不變內積 45 維 ⟹ dof 44）；"
                                   "R62-c 已閉（死於整數牆：2^88 容量够但 log2T=68.568∉ℤ；自由指數 4·3^42 dev 0.0218% "
                                   "但 λ_loc=1.98 ⟹ 噪音）。R62-b 屬 M55 不動。⟹ M30 缺口清單可移除 a/c。")],
                       cwd=REG, capture_output=True, text=True)
    print(p.stdout.strip())
    print(p.stderr.strip())
    print(f"[exit {p.returncode}]")
