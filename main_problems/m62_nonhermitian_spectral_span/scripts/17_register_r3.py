"""scripts/17 — R3 register 同步（progress → close；verdict 維持 falsified）"""
import json
import os
import subprocess
import sys

REG = os.path.join(os.environ["HOME"], "Projects", "IDCM-Original", "problem_register")
M62 = os.path.join(os.environ["HOME"], "Projects", "IDCM-Original",
                   "IDCM-v11.0--Reality-Architecture", "main_problems", "m62_nonhermitian_spectral_span")
FR = os.path.join(M62, "final_result.md")
D10 = os.path.join(M62, "docs", "10_r3_capacity_withdrawal.md")


def run(args):
    p = subprocess.run([sys.executable, "register.py"] + args, cwd=REG, capture_output=True, text=True)
    print("$ register.py " + args[0])
    print((p.stdout or "").strip())
    if (p.stderr or "").strip():
        print("[stderr] " + p.stderr.strip())
    return p.returncode


kinds = []
for line in open(os.path.join(REG, "register.jsonl")):
    line = line.strip()
    if not line:
        continue
    try:
        o = json.loads(line)
    except json.JSONDecodeError:
        continue
    if o.get("pid") == "M62":
        kinds.append(o.get("kind"))
print(f"[current] M62 kinds = {kinds}")
if kinds[-1] == "closed":
    print("[skip] 已 closed")
else:
    run(["progress", "--pid", "M62", "--verdict", "falsified", "--ref", D10,
         "--note", ("R3：撤回 R1 之「非厄米 sup ≤1e5」——整類 105 象徵實測 sup=2.4647e6（6.39 dex），"
                    "缺口 14.25 dex，仍零命中。死因改判【量化步距牆】：幾何族相鄰候選 ×≥1/r ≥ csc²(π/88)=span(88)=784.96，"
                    "窗只 ±0.1% ⟹ 差 3.9e5；k*∉ℤ。負控制排除弱連結（∝ε 非 ε^k）與非互易幾何。16 檢查 0 FAIL。")])
    run(["close", "--pid", "M62", "--verdict", "falsified", "--ref", FR,
         "--note", ("R3 收口：容量上界自我撤回（誠實優先），死因由容量改為量化步距；判詞 falsified 不變。"
                    "六條路線死因最終只剩【容量唔够】或【量化／整數步距跨過靶】。"
                    "全記錄 161 檢查 0 FAIL（71＋43＋31＋16）。總述不變：缺口 = 1 外部量測（M₀）。")])

print()
run(["status", "--pid", "M62"])
