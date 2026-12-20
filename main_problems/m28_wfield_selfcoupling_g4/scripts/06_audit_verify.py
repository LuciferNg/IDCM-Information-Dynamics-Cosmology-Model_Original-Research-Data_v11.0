#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M28 scripts/06 — 審計哈尼斯（audit-verify 六項核對 + 四件套/register/版本閘）

SKIP 清單（硬規則）：本腳本自身、l2_／l3_（由 driver 另行執行，不屬 L1 跑集）、
                     run_chain.sh（driver）、任何 append／寫入工具（本 M 無）。
零寫入外部；只寫 data/06_audit_verify.json ＋ data/run_06_audit.log。
"""
import ast
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")
REG = "/home/wsl/Projects/IDCM-Original/problem_register/register.py"

PASS = 0
FAIL = 0
LINES = []
SKIP = {"06_audit_verify.py", "l2_independent_verify.py", "l3_doc_crosscheck.py"}

DECLARED_L1 = [
    "00_repro_gate.py", "01_mdelta_provenance.py", "02_amplitude_sigma.py",
    "03_channels.py", "04_b2_branch.py", "05_final_audit.py",
    "07_sector_twist.py", "08_p8_population.py", "09_wall_tension.py", "10_p5_uniqueness.py",
    "11_string_tension.py", "12_p11_slip_rate.py", "13_residual_adjudication.py",
    "14_layer_rederivation.py", "15_threshold_degeneracy.py", "16_ban_audit.py",
]
DECLARED_L2 = "l2_independent_verify.py"
DECLARED_L3 = "l3_doc_crosscheck.py"


def say(s=""):
    LINES.append(s)
    print(s)


def chk(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        say("  ✅ %-62s %s" % (name, detail))
    else:
        FAIL += 1
        say("  🔴 %-62s %s" % (name, detail))
    return bool(cond)


def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


say("=" * 84)
say("M28 scripts/06 — 審計哈尼斯（六項核對 + 帳本 + 版本閘）")
say("=" * 84)

# ---------------------------------------------------------------- ① 腳本集對稱
say("\n§① 腳本集對稱（磁碟 ↔ 宣告）")
disk_all = sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "*.py")))
disk_l1 = [n for n in disk_all if re.match(r"^\d\d_", n) and n != "06_audit_verify.py"]
chk("①a 磁碟 L1 集 == 宣告 L1 集", disk_l1 == sorted(DECLARED_L1),
    "disk=%d｜decl=%d" % (len(disk_l1), len(DECLARED_L1)))
chk("①b L2／L3 各一支且在碟", DECLARED_L2 in disk_all and DECLARED_L3 in disk_all,
    "%s / %s" % (DECLARED_L2 in disk_all, DECLARED_L3 in disk_all))
extra = sorted(set(disk_all) - set(DECLARED_L1) - {DECLARED_L2, DECLARED_L3} - SKIP)
chk("①c 無未宣告腳本（差集空）", extra == [], "%s" % extra)
chk("①d SKIP 清單顯式（自身/l2/l3）", SKIP == {"06_audit_verify.py", "l2_independent_verify.py", "l3_doc_crosscheck.py"},
    "%s" % sorted(SKIP))

# ---------------------------------------------------------------- ② 逆向綁定
say("\n§② 逆向綁定（headline 數字 → producer script 在碟且含簽名）")
BIND = [
    ("g₄ = 16/41", "00_repro_gate.py", "16/41"),
    ("λ_C = 2/123", "00_repro_gate.py", "2/123"),
    ("m_h = 4M₀/√123", "01_mdelta_provenance.py", "sqrt(123)"),
    ("M_thr = 64/41", "02_amplitude_sigma.py", "Mred_thr"),
    ("a·m_h = −2/(41π)", "02_amplitude_sigma.py", "41 * mp.pi"),
    ("σ_low = 8πa²", "02_amplitude_sigma.py", "8 * mp.pi * a_C ** 2"),
    ("七通道判死", "03_channels.py", "判死"),
    ("Σγ 半整數 = 88", "04_b2_branch.py", "S_half"),
    ("176 = 4N_d", "04_b2_branch.py", "S_half_full"),
    ("扭結譜 = 4sin²(π(j+½)/88)", "07_sector_twist.py", "D_a.T @ D_a"),
    ("h 丰度四源判死", "08_p8_population.py", "四源全判死"),
    ("域壁張力 σ（kink 積分）", "09_wall_tension.py", "sigma_energy"),
    ("P5 角色唯一性（四枚舉）", "10_p5_uniqueness.py", "四種指派中恰一組存活"),
    ("弦張力 μ 與 Gμ", "11_string_tension.py", "2 * mp.pi * M0 ** 2"),
    ("P11 相滑為 BC 類（trace 176）", "12_p11_slip_rate.py", "tr L"),
    ("P4 三讀法唯一存活", "13_residual_adjudication.py", "三讀法恰一存活"),
    ("Layer D 重定（m_h = √8M₀）", "14_layer_rederivation.py", "m_h² = 8λv²"),
    ("P14 閾值身份 μ²=γ_22", "15_threshold_degeneracy.py", "μ² = Σγ_even − Σγ_odd"),
    ("禁區審計＋κ 裁定", "16_ban_audit.py", "kappa_crit = mp.sin"),
    ("獨立重算（第一原理）", "05_final_audit.py", "A10"),
]
for label, script, sig in BIND:
    fp = os.path.join(HERE, script)
    ok = os.path.exists(fp) and sig in rd(fp)
    chk("② %s ← %s" % (label, script), ok, "簽名 %r" % sig)

# ---------------------------------------------------------------- ③ 路徑衛生
say("\n§③ 路徑衛生（scripts 內禁 /tmp、/var/tmp、快取、/mnt 讀寫）")
BAD_PAT = ["/tmp/", "/var/tmp", ".hermes/cache", "~/scratch", "/mnt/c", "/mnt/d"]
hits = []
for n in disk_all:
    if n in SKIP:
        continue
    t = rd(os.path.join(HERE, n))
    for pat in BAD_PAT:
        if pat in t:
            hits.append((n, pat))
chk("③ 路徑衛生違規 = 0（掃 %d 支，排除 SKIP）" % (len(disk_all) - len(SKIP)), hits == [], "%s" % hits)

# ---------------------------------------------------------------- ④ 產物綁定
say("\n§④ 產物綁定（data/*.json ↔ producer；宣告輸檔存在）")
PRODUCT = {
    "00_repro_gate.json": "00_repro_gate.py",
    "01_mdelta_provenance.json": "01_mdelta_provenance.py",
    "02_amplitude_sigma.json": "02_amplitude_sigma.py",
    "03_channels.json": "03_channels.py",
    "04_b2_branch.json": "04_b2_branch.py",
    "05_final_audit.json": "05_final_audit.py",
    "07_sector_twist.json": "07_sector_twist.py",
    "08_p8_population.json": "08_p8_population.py",
    "09_wall_tension.json": "09_wall_tension.py",
    "10_p5_uniqueness.json": "10_p5_uniqueness.py",
    "11_string_tension.json": "11_string_tension.py",
    "12_p11_slip_rate.json": "12_p11_slip_rate.py",
    "13_residual_adjudication.json": "13_residual_adjudication.py",
    "14_layer_rederivation.json": "14_layer_rederivation.py",
    "15_threshold_degeneracy.json": "15_threshold_degeneracy.py",
    "16_ban_audit.json": "16_ban_audit.py",
    "l2_independent_verify.json": "l2_independent_verify.py",
    "l3_doc_crosscheck.json": "l3_doc_crosscheck.py",
}
for prod, script in PRODUCT.items():
    p = os.path.join(DATA, prod)
    exists = os.path.exists(p)
    declared = prod in rd(os.path.join(HERE, script))
    chk("④ %s ← %s" % (prod, script), exists and declared,
        "存在=%s｜腳本宣告=%s" % (exists, declared))
orphan_json = sorted(set(os.path.basename(p) for p in glob.glob(os.path.join(DATA, "*.json")))
                     - set(PRODUCT) - {"06_audit_verify.json"})
chk("④ 無孤兒 data/*.json", orphan_json == [], "%s" % orphan_json)

# ---------------------------------------------------------------- ⑤ inline 幽靈推導
say("\n§⑤ inline 幽靈推導（session 內曾算出 headline 者必須落碟）")
GHOST = [
    ("λ_B/λ_C = 90.0068…（execute_code 探針）", "00_repro_gate.py", "90.0068177310888998734"),
    ("m_h/16-41 自洽探針", "01_mdelta_provenance.py", "lam_from_mC"),
    ("半整數 Σγ = 88（探針 88.0）", "04_b2_branch.py", "S_half"),
    ("全半整數 176 = 4N_d（探針）", "04_b2_branch.py", "S_half_full"),
    ("t 積分 vs cosθ 雙路線（探針）", "05_final_audit.py", "sigma_via_t"),
    ("y_f 表（m_f/M₀）", "04_b2_branch.py", "fermions"),
]
for label, script, sig in GHOST:
    fp = os.path.join(HERE, script)
    chk("⑤ %s ← %s" % (label, script), os.path.exists(fp) and sig in rd(fp), "簽名 %r" % sig)

# ---------------------------------------------------------------- ⑥ driver
say("\n§⑥ driver（run_chain.sh 所跑集 == 宣告集）")
drv = os.path.join(HERE, "run_chain.sh")
dtxt = rd(drv) if os.path.exists(drv) else ""
ran = re.findall(r"^run\s+\S+\s+(\S+\.py)", dtxt, re.M)
ran = [os.path.basename(x) for x in ran]
chk("⑥a driver 存在且可解析", bool(ran), "run 行 = %d" % len(ran))
chk("⑥b driver 集 == 宣告 L1+L2+L3+audit",
    sorted(set(ran)) == sorted(DECLARED_L1 + [DECLARED_L2, DECLARED_L3, "06_audit_verify.py"]),
    "%s" % sorted(set(ran)))
chk("⑥c driver 鎖單線程（OMP/OPENBLAS/MKL = 1）",
    all(k in dtxt for k in ["OMP_NUM_THREADS=1", "OPENBLAS_NUM_THREADS=1", "MKL_NUM_THREADS=1"]), "已鎖")
chk("⑥d driver 預設 dry-run（--go 才執行）", "--go" in dtxt and "dry-run" in dtxt, "已實作")

# ---------------------------------------------------------------- ⑦ 四件套
say("\n§⑦ 四件套狀態同步（partial）")
FOUR = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]
missing = [f for f in FOUR if not os.path.exists(os.path.join(ROOT, f))]
chk("⑦a 四件套齊備", missing == [], "%s" % missing)
sync = {}
for f in FOUR:
    t = rd(os.path.join(ROOT, f))
    sync[f] = ("partial" in t)
chk("⑦b 四件套皆載 partial", all(sync.values()), "%s" % sync)
chk("⑦c final_result 有 verdict 行", "verdict = partial" in rd(os.path.join(ROOT, "final_result.md")), "有")
chk("⑦d README 有結果節（非空殼）", "## 結果" in rd(os.path.join(ROOT, "README.md")), "有")

# ---------------------------------------------------------------- ⑧ register
say("\n§⑧ register 帳本（狀態／verdict／incoming）")
try:
    out = subprocess.run(["/usr/bin/python3", REG, "status", "--pid", "M28"],
                         capture_output=True, text=True,
                         cwd="/home/wsl/Projects/IDCM-Original/problem_register").stdout
except Exception as e:  # noqa: BLE001
    out = f"ERR {e}"
chk("⑧a register 狀態 = partial", "partial" in out, out.strip().split("\n")[1] if "\n" in out else out[:60])
m = re.search(r"待承接\s*(\d+)", out)
pending = int(m.group(1)) if m else -1
chk("⑧b incoming 待承接 = 0", pending == 0, "待承接 = %s" % pending)

# ---------------------------------------------------------------- ⑨ 版本閘
say("\n§⑨ 版本閘（read-gate 無 BLOCK；本 M 未寫 v10.0）")
try:
    rg = subprocess.run(["/usr/bin/python3", REG, "read-gate"],
                        capture_output=True, text=True,
                        cwd="/home/wsl/Projects/IDCM-Original/problem_register")
    rg_out, rg_rc = rg.stdout + rg.stderr, rg.returncode
except Exception as e:  # noqa: BLE001
    rg_out, rg_rc = f"ERR {e}", -1
chk("⑨a read-gate 無 BLOCK（exit 0）", rg_rc == 0, "exit=%s" % rg_rc)
# ⑨b 改【內容法】：舊法以 mtime > (00_repro_gate 之 mtime − 3d) 判「本 M 寫入痕」，
#     隨日曆膨脹（他 agent 於 v10.0 合法工作亦計入；2026-12-20 誤報 1623 條）⟹ 作廢。
#     改掃 v10.0 內含本 M 獨有標記之檔案（跨版本寫入之真偵測）。
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
TOKENS = ["78.9157047912", "m28_wfield_selfcoupling"]
v10_hits = []
for pat in TOKENS:
    try:
        r = subprocess.run(["/usr/bin/grep", "-rl", "--include=*.md", "--include=*.py",
                            "--include=*.json", "-e", pat, V10],
                           capture_output=True, text=True, timeout=300)
        v10_hits += [x for x in r.stdout.splitlines() if x.strip()]
    except Exception as e:  # noqa: BLE001
        v10_hits.append("ERR %s" % e)
v10_hits = sorted(set(v10_hits))
chk("⑨b v10.0 無本 M 獨有標記（內容法；mtime 舊法作廢）", v10_hits == [], "命中 = %d" % len(v10_hits))

# ---------------------------------------------------------------- ⑩ 引用存在
say("\n§⑩ 引用 → 存在（README／docs 內 docs/*.md 與 scripts/*.py 引用）")
txt_all = rd(os.path.join(ROOT, "README.md")) + rd(os.path.join(ROOT, "final_result.md"))
for d in sorted(glob.glob(os.path.join(DOCS, "*.md"))):
    txt_all += rd(d)
refs = set(re.findall(r"(docs/[0-9A-Za-z_\-]+\.md)", txt_all)) | set(re.findall(r"(scripts/[0-9A-Za-z_\-]+\.py)", txt_all))
dangling = [r for r in sorted(refs) if not os.path.exists(os.path.join(ROOT, r))]
chk("⑩ 引用斷鏈 = 0（%d 條）" % len(refs), dangling == [], "%s" % dangling)

# ---------------------------------------------------------------- ⑪ 硬編碼
say("\n§⑪ chk(..., True) 硬編碼掃描（L1 全支）")
bad = []
for n in disk_l1 + [DECLARED_L2, DECLARED_L3]:
    fp = os.path.join(HERE, n)
    tree = ast.parse(rd(fp))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "chk":
            if len(node.args) >= 2 and isinstance(node.args[1], ast.Constant) and node.args[1].value is True:
                bad.append((n, node.lineno))
chk("⑪ chk(..., True) = 0", bad == [], "%s" % bad)

# ---------------------------------------------------------------- ⑫ 對帳
say("\n§⑫ 逐 product PASS/FAIL 對帳（L1+L2+L3）")
tally = {}
for prod in ["00_repro_gate.json", "01_mdelta_provenance.json", "02_amplitude_sigma.json",
             "03_channels.json", "04_b2_branch.json", "05_final_audit.json",
             "07_sector_twist.json", "08_p8_population.json", "09_wall_tension.json",
             "10_p5_uniqueness.json", "11_string_tension.json", "12_p11_slip_rate.json",
             "13_residual_adjudication.json", "14_layer_rederivation.json",
             "15_threshold_degeneracy.json", "16_ban_audit.json",
             "l2_independent_verify.json", "l3_doc_crosscheck.json"]:
    p = os.path.join(DATA, prod)
    if not os.path.exists(p):
        tally[prod] = None
        continue
    d = json.loads(rd(p))
    tally[prod] = (d.get("pass"), d.get("fail"))
    say("  %-32s pass=%s fail=%s" % (prod, d.get("pass"), d.get("fail")))
ok = all(v is not None and v[1] == 0 for v in tally.values())
chk("⑫ 全部 product fail = 0", ok, "%s" % {k: v for k, v in tally.items() if v and v[1]})

out = {
    "skip_list": sorted(SKIP),
    "declared": {"L1": DECLARED_L1, "L2": DECLARED_L2, "L3": DECLARED_L3},
    "tally": {k: (list(v) if v else None) for k, v in tally.items()},
    "pass": PASS, "fail": FAIL, "checks": PASS + FAIL,
    "verdict": "audit %d/%d" % (PASS, PASS + FAIL),
}
with open(os.path.join(DATA, "06_audit_verify.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_06_audit.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

say("\n" + "=" * 84)
say("RESULT: %d/%d PASS" % (PASS, PASS + FAIL))
sys.exit(0 if FAIL == 0 else 1)
