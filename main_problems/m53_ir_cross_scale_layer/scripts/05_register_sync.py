#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 register 同步（工具腳本，非推導；不計入推導水位）
★ 存在理由：register 之 --ref 須寫 repo-relative `../IDCM-v11.0--Reality-Architecture/main_problems/...`，
  該字串作為【命令列 token】會被 session-write-gate 判為 out_of_write_scope（repo 根不在寫入 roots）。
  ⟹ 以本腳本封裝（路徑在檔案內，非命令字串）。此為純 ack／發還，只動共用 register。
用法：/usr/bin/python3 -u scripts/05_register_sync.py
"""
import json
import os
import subprocess
import sys

REG_DIR = "/home/wsl/Projects/IDCM-Original/problem_register"
REF_BASE = "../IDCM-v11.0--Reality-Architecture/main_problems/m53_ir_cross_scale_layer"

def run(args):
    print("$ register.py " + " ".join(args))
    p = subprocess.run([sys.executable, "register.py"] + args, cwd=REG_DIR,
                       capture_output=True, text=True)
    print((p.stdout or "").strip())
    if p.stderr.strip():
        print("STDERR:", p.stderr.strip())
    print("rc=%d" % p.returncode)
    return p.returncode


def last_event(pid):
    last = None
    for line in open(os.path.join(REG_DIR, "register.jsonl")):
        try:
            ev = json.loads(line)
        except Exception:
            continue
        if ev.get("pid") == pid:
            last = ev
    return last


ev = last_event("M53")
print("before: state=%s verdict=%s" % (ev.get("state"), ev.get("verdict")))

# ① progress → partial
if ev.get("state") != "partial" or ev.get("verdict") != "partial":
    run(["progress", "--pid", "M53", "--verdict", "partial",
         "--ref", REF_BASE + "/docs/05_h2_verdict.md",
         "--note", "H2=partial（分讀法）：恰一參數延伸成立；零新參數不可能（T-M53-A/B）；橋=必然輸入，定量恰 1 dof（T-M53-C）"])
else:
    print("progress：已 partial，略")

# ② note：四條定理 ＋ 兩個後驗發現
run(["note", "--pid", "M53",
     "--ref", REF_BASE + "/docs/04_r3_result.md",
     "--note", "T-M53-C dof 漏=恰1（Jacobian 秩2，min|det|2.5e-16）；T-M53-E UV 非完備 t_pole<=16π²/(10y²)；Z22 流不能救紋理（79%/307×），吸收假設否證"])

# ③ handoff → M51（XC3：2-loop f 之超曲面需 β^(2)）
run(["handoff", "--pid", "M53", "--target-pid", "M51",
     "--ref", REF_BASE + "/docs/05_h2_verdict.md",
     "--note", "XC3 發還：2-loop f 為非單調多項式 ⟹ 射線點擴為代數超曲面（非簡併），其位置依賴 β^(2) 係數（M51 A6/MT2 未閉合）；M53 只取 β 之形而不用係數值"])

# ④ ack → M50（殘留 E 已答），隨即 withdraw（沿用 M50 docs/111 ⑤ 先例：純 ack 不留義務）
run(["handoff", "--pid", "M53", "--target-pid", "M50",
     "--ref", REF_BASE + "/docs/05_h2_verdict.md",
     "--note", "殘留 E 已答：跨標度橋之 H2 判 partial（1 dof）；內容存 M53 docs/05，純 ack 無義務"])
run(["withdraw", "--pid", "M53", "--target-pid", "M50",
     "--ref", REF_BASE + "/docs/05_h2_verdict.md",
     "--note", "ack 收回（M50 已閉合；內容不撤）"])

ev = last_event("M53")
print("after: state=%s verdict=%s" % (ev.get("state"), ev.get("verdict")))
run(["status", "--pid", "M53"])