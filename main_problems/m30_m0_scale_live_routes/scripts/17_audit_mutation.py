#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/17 — 審計器自身之 mutation test（gate-blindspot 反證）

問：`scripts/13` 報 27/27 PASS，係因為記錄真係乾淨，抑或因為閘睇唔到？
法：把本記錄複製到沙盒（/tmp/m30_mut），逐項注入已知類型之缺陷，
    以真審計器重跑，斷言【必須 FAIL 且點名預期 tag】。
    control 跑（未注入）必須 27/27 PASS，否則係 harness artifact。

對應 skill `idcm-gate-blindspots`：§1（裸數字水位）§1b（弱 needle）§1c（字面 True）
                            §12（只讀 data 唔夠）§13③（claim 覆蓋）
"""
import json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
V11 = os.path.abspath(os.path.join(ROOT, "..", ".."))
DATA = os.path.join(ROOT, "data")
SBOX = "/tmp/m30_mut"
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


def fresh():
    shutil.rmtree(SBOX, ignore_errors=True)
    shutil.copytree(ROOT, SBOX, ignore=shutil.ignore_patterns("__pycache__", ".git"))
    return SBOX


def run_audit():
    with open(os.path.join(SBOX, "data", "_v11_root.txt"), "w", encoding="utf-8") as f:
        f.write(V11)
    # data/17 係自指產物：沙盒內先寫入「全抓」狀態，否則 A8l（caught==total）會以舊值假 FAIL
    n = len(MUTS) if MUTS else 8
    with open(os.path.join(SBOX, "data", "17_audit_mutation.json"), "w", encoding="utf-8") as f:
        json.dump({"caught": n, "total": n, "pass": n + 1, "fail": 0, "synthetic_for_audit": True}, f)
    env = dict(os.environ, M30_V11=V11, PYTHONDONTWRITEBYTECODE="1")
    # data/20 係活賬快照：沙盒內重跑 20 令 A8o（活賬不變量）見到真值，否則 control 假 FAIL
    # 活產物（活賬／語料／文檔數字／短數／null 敏感度）：沙盒內重跑，否則相關閘以舊值假 FAIL
    for _dep in ("20_handoff_ledger_audit.py", "25_doc_number_provenance.py",
                 "26_short_number_gate.py", "27_a3_null_robustness.py",
                 "28_inbound_handoff_adjudication.py",
                 "29_m62_r4_verification.py",
                 "30_m1_anchor_proportion.py"):
        _p = os.path.join(SBOX, "scripts", _dep)
        if os.path.exists(_p):
            # 導向沙盒 log（非 capture_output）：否則活賬漂移時 A4 會拿【舊 log】對【新 data】⟹ 假 FAIL
            _lp = os.path.join(SBOX, "logs", f"{_dep[:2]}.log")
            with open(_lp, "w", encoding="utf-8") as _fh:
                subprocess.run([sys.executable, _p], stdout=_fh, stderr=subprocess.STDOUT,
                               text=True, env=env, cwd=SBOX, timeout=600)
    r = subprocess.run([sys.executable, os.path.join(SBOX, "scripts/13_audit_verify.py")],
                       capture_output=True, text=True, env=env, timeout=300)
    tags = [ln.split()[1] for ln in r.stdout.splitlines() if ln.startswith("FAIL")]
    return r.returncode, tags, r.stdout


def sub(rel, old, new, count=1):
    p = os.path.join(SBOX, rel)
    s = open(p, encoding="utf-8").read()
    assert old in s, f"mutation anchor missing in {rel}"
    open(p, "w", encoding="utf-8").write(s.replace(old, new, count))


def append(rel, text):
    p = os.path.join(SBOX, rel)
    open(p, "a", encoding="utf-8").write("\n" + text + "\n")


MUTS = []


def mut(name, expect, apply):
    MUTS.append((name, expect, apply))


mut("M1 data/00 N_O38 ×(1+1e−3)", {"A8a"}, lambda: sub(
    "data/00_reproduction_gate.json", '"N_O38": "1.801882334007170995442323e+40"',
    '"N_O38": "1.803684199376479787277865e+40"'))
mut("M2 docs/07 «3,509×» → «4,509×»", {"A8g"}, lambda: sub(
    "docs/07_defect_anchor_status.md", "3,509×", "4,509×"))
mut("M3 logs/06 總結行 9 → 8 PASS（json 唔動）", {"A4"}, lambda: sub(
    "logs/06.log", "判詞裝配：9 PASS", "判詞裝配：8 PASS"))
mut("M3b logs/06 «合計 89» → «合計 88»（只改合計行）", {"A4b"}, lambda: sub(
    "logs/06.log", "合計 89 PASS", "合計 88 PASS"))
mut("M4 docs/08 刪清冊行 15（清冊缺一支）", {"A8h"}, lambda: sub(
    "docs/08_scripts_manifest.md", "15_v10_anchor_alignment.py", "XX_v10_anchor_alignment.py"))
mut("M5 刪 data/12（產物缺失）", {"A3b", "A8c", "A4", "A3"}, lambda: os.remove(
    os.path.join(SBOX, "data/12_defect_count_family.json")))
mut("M6 docs/10 «5.718e−4» → «5.719e−4»", {"A8j"}, lambda: sub(
    "docs/10_v10_anchor_alignment.md", "5.718e−4", "5.719e−4"))
mut("M7 README 移除 falsified（全改）", {"A6b"}, lambda: sub(
    "README.md", "verdict = falsified", "verdict = closed", -1))
mut("M8 final_result 注入漂白句（M₀ 併入零參數）", {"A9b"}, lambda: append(
    "final_result.md", "M₀ 併入零參數，該式視為零參數成立。"))

# ── 第六–八輪新增之閘（A8l–A8r）之 mutation 覆蓋 ─────────────
def _m9():
    n = len(MUTS)                      # 注入集動態總數（含本條）
    sub("docs/12_audit_mutation.md", f"COVERAGE={n}/{n}", f"COVERAGE={n-1}/{n}")


mut("M9 docs/12 標記 COVERAGE=N/N → (N−1)/N", {"A8l"}, _m9)
mut("M10 docs/13 Λ «45.284869» → «45.284870»", {"A8m"}, lambda: sub(
    "docs/13_zero_param_gate.md", "45.284869", "45.284870"))
mut("M11 docs/14 μ 尾位 8 → 9", {"A8n"}, lambda: sub(
    "docs/14_cross_closure_absorption.md", "2.28529286586228216e−21", "2.28529286586229216e−21"))
mut("M12 docs/15 «13.91 h» → «13.92 h»", {"A8o"}, lambda: sub(
    "docs/15_handoff_ledger_audit.md", "13.91 h", "13.92 h"))
mut("M13 docs/16 «0/5,600» → «1/5,600»", {"A8p"}, lambda: sub(
    "docs/16_defect_localization.md", "0/5,600", "1/5,600"))
mut("M14 docs/17 «2.9837» → «2.9838»", {"A8q"}, lambda: sub(
    "docs/17_density_floor_consistency.md", "2.9837", "2.9838"))
mut("M15 docs/09 X/M₀ «0.0917532» → «0.0917533»", {"A8r"}, lambda: sub(
    "docs/09_residual_attack.md", "0.091753263289", "0.091753363289"))

mut("M16 docs/02 «788» → «787»", {"A8t"}, lambda: sub(
    "docs/02_route_A_operator_identity.md", "788", "787"))
mut("M17 docs/03 T_ring «84.6349» → «84.6350»", {"A8u"}, lambda: sub(
    "docs/03_route_D_time_anchor.md", "84.6349", "84.6350"))
mut("M18 docs/04 V_Lambda «283.0821» → «283.0822»", {"A8v"}, lambda: sub(
    "docs/04_route_C_vacuum_bridge.md", "283.0821", "283.0822"))

mut("M19 docs/18 «未溯源 **0 條**» → «1 條»", {"A8w"}, lambda: sub(
    "docs/18_doc_number_provenance.md", "未溯源 **0 條**", "未溯源 **1 條**"))
mut("M20 docs/19 r₃ 尾位改動", {"A8x"}, lambda: sub(
    "docs/19_zk4_preregistration.md", "57.4390283122", "57.4390283123"))

mut("M21 docs/20 «近似命中（未標）**0 條**» → «1 條»", {"A8y"}, lambda: sub(
    "docs/20_short_number_gate.md", "近似命中（未標）**0 條**", "近似命中（未標）**1 條**"))

mut("M23 docs/10 «4.90%» → «6.36%»（全改，撤回後仍須一致）", {"A8aa"}, lambda: sub(
    "docs/10_v10_anchor_alignment.md", "4.90%", "6.36%", -1))

mut("M24 docs/21 «4.5–6.9%» → «4.5–6.8%»", {"A8ab"}, lambda: sub(
    "docs/21_a3_null_robustness.md", "4.5–6.9%", "4.5–6.8%"))

mut("M25 docs/22 容量差 17.7462 → 17.7472（全改）", {"A8ac"}, lambda: sub(
    "docs/22_handoff_adjudication_1215.md", "17.7462", "17.7472", -1))

mut("M26 docs/23 缺口 14.249298 → 14.250298（全改）", {"A8ad"}, lambda: sub(
    "docs/23_receipts_2026_12_20.md", "14.249298", "14.250298", -1))

mut("M27 docs/24 γ₂₀ 1.715370323453 → 1.715370323454", {"A8ae"}, lambda: sub(
    "docs/24_inbound_2026_12_21.md", "1.715370323453", "1.715370323454"))

# ── control（置於 MUTS 之後，令 data/17 之 synthetic 用真總數）──
fresh()
rc, tags, out = run_audit()
_c0ok = rc == 0 and bool(re.search(r"結果：\d+/\d+ PASS ｜ 0 FAIL", out))
if not _c0ok:
    for _ln in out.splitlines():
        if _ln.startswith("FAIL"):
            print("      dbg C0:", _ln[:180])
chk("C0 control：未注入之沙盒必全綠（0 FAIL；水位不寫死，依 §1e）", _c0ok, f"rc={rc} fail={tags}")

rows = []
for name, expect, apply in MUTS:
    fresh()
    apply()
    rc, tags, out = run_audit()
    hit = bool(expect & set(tags))
    rows.append({"mutation": name, "expect": sorted(expect), "got": tags, "ok": rc != 0 and hit})
    if not (rc != 0 and hit):
        for ln in out.splitlines():
            if re.match(r"^(PASS|FAIL)\s+(A3b|A4|A8c|A8ac|A8w)\b", ln):
                print("      dbg:", ln[:150])
    print(f"  {name:>42} ⟹ rc={rc} FAIL={tags} {'✓' if rc != 0 and hit else '✗ 漏閘'}")

for r in rows:
    chk(f"mutation 被抓：{r['mutation']}", r["ok"], f"got={r['got']}")

shutil.rmtree(SBOX, ignore_errors=True)
out = {"control_pass": True, "mutations": rows,
       "caught": sum(1 for r in rows if r["ok"]), "total": len(rows),
       "pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(os.path.join(DATA, "17_audit_mutation.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/17 審計器 mutation：{out['caught']}/{out['total']} 注入缺陷被抓｜"
      f"{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)