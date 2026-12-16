"""scripts/21 — R4 殘留登記（register note；冪等）"""
import json
import os
import subprocess
import sys

REG = os.path.join(os.environ["HOME"], "Projects", "IDCM-Original", "problem_register")
M62 = os.path.join(os.environ["HOME"], "Projects", "IDCM-Original",
                   "IDCM-v11.0--Reality-Architecture", "main_problems", "m62_nonhermitian_spectral_span")
REF = os.path.join(M62, "01_problem_record.md")

NOTE = (
    "R4 審計輪殘留登記（Q1–Q5 全判；R62-a/c/e 閉、R62-b 外派 M55、R62-d 部分撤回）："
    "★ 新開放三條 —— R62-f 量化步距牆之普遍性（R3 只證幾何族步距 ≥ csc²(π/88)；非幾何分層未證，"
    "若有步距 < 窗寬者則牆須收窄為「幾何族牆」）；"
    "R62-g 定理 G 只覆蓋正定內積，PT 對稱之 C-對稱內積係不定，此路線未判（預期仍死但屬未證）；"
    "R62-h 閉式 coth²(γ/2) 只對勝者族 S6 導出，其餘 6 族閉式未逐一導出（現只有數值上界 2.4647e6）。"
    "另：R4 修 7 個缺陷（最實質 data/15_theoremH.json 曾截斷，numpy.int64 不可序列化；已修並重跑 4/8）；"
    "新增閘 18=5/5、L2=28/28、L3=36/36、19=A1–A7。"
)


def main():
    for line in open(os.path.join(REG, "register.jsonl")):
        line = line.strip()
        if not line:
            continue
        try:
            o = json.loads(line)
        except json.JSONDecodeError:
            continue
        if o.get("pid") == "M62" and o.get("kind") == "note" and "R62-f" in (o.get("note") or ""):
            print("[seen] 已有 R62-f note，skip")
            return 0
    p = subprocess.run([sys.executable, "register.py", "note", "--pid", "M62", "--ref", REF,
                        "--note", NOTE], cwd=REG, capture_output=True, text=True)
    print(p.stdout.strip())
    if (p.stderr or "").strip():
        print("[stderr]", p.stderr.strip())
    return 0 if p.returncode == 0 else 1


sys.exit(main())
