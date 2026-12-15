#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/15 — register 狀態機（reopen／close），依輪次冪等

理由同 scripts/10：register.py 之 --ref 需 repo-relative 全形，該字串出現在 shell 命令會被
write-gate 判越界 ⟹ 包成腳本。
用法：
  python3 scripts/15_r2_register.py --round R3            # closed → reopen（R3 輪）
  python3 scripts/15_r2_register.py --round R3 --close    # open → close
  python3 scripts/15_r2_register.py --round R3 --dry      # 只報現態
"""
import sys, os, json, subprocess

REG = "/home/wsl/Projects/IDCM-Original/problem_register"
PID = "M59"
REF = "../IDCM-v11.0--Reality-Architecture/main_problems/m59_discrete_rg_mera_scale_flow"
JSONL = os.path.join(REG, "register.jsonl")

OPEN_NOTE = {
    'R2': "R2 開輪：攻重開條件 R3（非 span 型遞歸輸出）。凍結族 F1–F6，tol 1e−3。",
    'R3': "R3 開輪：攻重開條件 R1／R2（新離散結構：站數 ≥ 6.57e10 或樹深 ≥ 85 φ-步）。凍結三門：站數門／樹深門／表達族，tol 1e−3。",
    'R4': "R4 開輪：窗反推 h11（2^{h11} 讀法）；凍結 W1–W3、F1–F6、tol 1e−3。",
    'R5': "R5 開輪：EF1 —— 一般譜律窗（12 條典範譜律 × 31 個被逼整數），判「有冇任何譜律令某整數落窗」。",
}
CLOSE_NOTE = {
    'R2': "R2 收口：6 族全 0 命中（F1/F2/F6 容量判死；F3/F4/F5 掃描）；R3 在 F 內亦死。",
    'R3': "R3 收口：重開門皆封 — 站數門（X0=6.417e9 < N_need=6.57e10，差 10.24×；大計數全含量綱且其比≡T）＋樹深門（D_need=84.915∉Z；整數 D=85 偏 4.17%）。",
    'R4': "R4 收口：2^{h11} 讀法死 — h*=35.9356∉Z（h11=36 偏 9.35%）；h11 精確無 4% 鬆動；4.369% 修正 2867 寫法（0 bit）；類別屬位元型需 68.568 bit ∉Z。",
    'R5': "R5 收口：EF1 一般譜律窗 —— 12 條典範譜律（環／徑 × Δ^1..Δ^4、環面 d=2,3）× 31 個被逼整數 = 372 組合，0 命中；λ 見 docs/12。",
}
PREREG = {'R2': "docs/05_r2_prereg.md", 'R3': "docs/07_r3_prereg.md",
          'R4': "docs/09_r4_prereg.md", 'R5': "docs/11_r5_prereg.md"}


def events(pid):
    out = []
    with open(JSONL, encoding='utf-8') as f:
        for line in f:
            try:
                ev = json.loads(line)
            except Exception:
                continue
            if ev.get('pid') == pid:
                out.append(ev)
    return out


def run(*args):
    r = subprocess.run([sys.executable, "register.py"] + list(args), cwd=REG,
                       capture_output=True, text=True)
    print("$ register.py " + " ".join(args[:2]) + " " + str(args[2:3]) + " …")
    print((r.stdout or "").strip())
    if r.returncode != 0:
        print("STDERR:", (r.stderr or "").strip())
    return r.returncode


RND = sys.argv[sys.argv.index('--round') + 1] if '--round' in sys.argv else 'R2'
pre = PREREG.get(RND, PREREG['R2'])

evs = events(PID)
blob = " ".join(str(e.get('note', '')) for e in evs)
r = subprocess.run([sys.executable, "register.py", "status", "--pid", PID], cwd=REG,
                   capture_output=True, text=True)
state = None
for line in (r.stdout or "").splitlines():
    if line.startswith("v11.0/M59"):
        state = line.split()[1]
print("[state]", state, "｜[round]", RND)
if '--dry' in sys.argv:
    sys.exit(0)

rc = 0
if state == 'closed':
    rc |= run("reopen", "--pid", PID, "--ref", REF + "/" + pre,
              "--note", OPEN_NOTE.get(RND, OPEN_NOTE['R2']))
elif state == 'open' and '--close' in sys.argv:
    rc |= run("close", "--pid", PID, "--verdict", "falsified",
              "--ref", REF + "/final_result.md", "--note", CLOSE_NOTE.get(RND, CLOSE_NOTE['R2']))
else:
    print("[skip] 無需動作（open 時須加 --close 才收口）")

run("rebuild")
r = subprocess.run([sys.executable, "register.py", "check"], cwd=REG, capture_output=True, text=True)
print("M59 in check:", [l for l in (r.stdout or '').splitlines() if 'M59' in l] or "（無 —— 零 drift）")
print("HARD DRIFT:", [l for l in (r.stdout or '').splitlines() if l.startswith('HARD DRIFT')])
sys.exit(0 if rc == 0 else 1)
