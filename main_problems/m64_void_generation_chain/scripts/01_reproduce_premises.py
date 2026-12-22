#!/usr/bin/env python3
"""M64 — 重現閘（SESSION_START §二）：五項前提純讀核

純讀／純 Fraction；零 import 上游腳本；零寫入上游目錄。
判五項前提（唔對 = 停手：前提變咗，本 M 範圍要重審）：

  [R1] M54：Der(A) = 0 記錄存在；六類 forcer 全否；FD4 一次性
  [R2] M55：率層三腿封；tick = 2π/(88ω_ring) 係單位（0.96176 Gyr）
  [R3] O213 R5：箭頭 = decimation many-to-one；κ 閘極冪等（P²=P／F²=F）
  [R4] O243：真空一階／二階／拓撲相變三線 no-go
  [R5] M16：k = Σlog₂(1/ε)；k = 0 唔係不動點 ⟹ k ≥ 1；最小實現 1 bit = 3/3′ 手性

另加 S1–S4 精確算術核（Fraction，全部由結構數重算）。
"""
from fractions import Fraction
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT
while not (REPO / "main_problems").is_dir():
    if REPO.parent == REPO:
        break
    REPO = REPO.parent
V10 = REPO.parent / "IDCM-v10.0--It-From-Beat"

M54 = REPO / "main_problems" / "m54_resistance_forcer"
M55 = REPO / "main_problems" / "m55_tick_cost_conservation"
M16 = REPO / "main_problems" / "m16_group_selection_principle"
O213 = V10 / "open_problems_fresh" / "o213_world_dynamics"
O243 = V10 / "open_problems_fresh" / "o243_phase_transition_no_go"

RES = []


def chk(tag, cond, detail=""):
    RES.append({"tag": tag, "pass": bool(cond), "detail": detail})
    print(f"[{'PASS' if cond else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else ""))
    return bool(cond)


def text(p):
    try:
        return Path(p).read_text(encoding="utf-8")
    except OSError:
        return ""


print("=" * 78)
print("M64 重現閘 — 五項前提純讀核（SESSION_START §二）")
print("=" * 78)
print("REPO =", REPO)
print("V10  =", V10)

# ────────────────────────────── R1 M54 ──────────────────────────────
print("\n§R1 M54（forcer 存在性／Der(A)=0／FD4）")
m54_fr = text(M54 / "final_result.md")
m54_07 = text(M54 / "docs" / "07_synthesis_verdict.md")
chk("R1a M54 final_result 存在", len(m54_fr) > 0, f"{len(m54_fr)} chars")
chk("R1b M54：Der(A) = 0 記錄存在", ("Der(A) = 0" in m54_fr) and ("Der(A) = 0" in m54_07),
    "final_result 與 docs/07 皆見")
cls = ["N1", "N1′", "N2", "N2′", "N3", "N5"]
chk("R1c M54：六類 forcer 全否（紀錄字面）",
    ("六類全否" in m54_fr) and ("N6" in m54_07) and all(c in m54_fr for c in cls),
    "六類全否 ＋ N6 不可導出")
chk("R1d M54：FD4 = 一次性（V 無 ∂_t）",
    ("FD4" in m54_fr) and ("一次性" in m54_fr) and ("V 無 ∂_t" in m54_07),
    "FD4 一次性 ＋ V 無 ∂_t")

# ────────────────────────────── R2 M55 ──────────────────────────────
print("\n§R2 M55（率層三腿封／tick 係單位）")
m55_fr = text(M55 / "final_result.md")
chk("R2a M55 final_result 存在", len(m55_fr) > 0, f"{len(m55_fr)} chars")
chk("R2b M55：率層三腿封", ("三條腿" in m55_fr) and ("腿 1" in m55_fr) and ("腿 2" in m55_fr) and ("腿 3" in m55_fr),
    "腿1 維度／腿2 守恆／腿3 語義")
chk("R2c M55：tick 係【單位】非生成元",
    ("係【單位】" in m55_fr) and ("唔係【生成元】" in m55_fr) and ("tick 只係單位" in m55_fr),
    "三處字面一致")
chk("R2d M55：tick 數值 0.96176 Gyr（2π/(88ω_ring)）",
    ("0.96176" in m55_fr) and ("2π/(88ω_ring)" in m55_fr),
    "0.96176 Gyr")
chk("R2e M55：150/150 PASS 記錄", "150/150" in m55_fr, "")

# ────────────────────────────── R3 O213 R5 ──────────────────────────────
print("\n§R3 O213 R5（箭頭 = decimation many-to-one；κ 閘極冪等）")
o213_rec = text(O213 / "01_problem_record.md")
o213_06 = text(O213 / "docs" / "06_arrow_directionality.md")
chk("R3a O213 01_problem_record 存在", len(o213_rec) > 0, f"{len(o213_rec)} chars")
chk("R3b O213 R5：decimation many-to-one", "decimation many-to-one" in o213_rec, "")
chk("R3c O213 R5：κ 閘極冪等（記錄原文）", "κ 閘極冪等" in o213_rec, "")
chk("R3d O213 docs/06：P² = P 與 F(F(x)) = F(x)",
    ("P^2 = P" in o213_06) and ("F(F(x)) = F(x)" in o213_06),
    "投影 P 冪等 ＋ 硬閾值閘極冪等")

# ────────────────────────────── R4 O243 ──────────────────────────────
print("\n§R4 O243（三線相變 no-go）")
o243_fr = text(O243 / "final_result.md")
chk("R4a O243 final_result 存在", len(o243_fr) > 0, f"{len(o243_fr)} chars")
chk("R4b O243：一階／二階／拓撲三線 no-go",
    ("一階 No-Go" in o243_fr) and ("二階 No-Go" in o243_fr) and ("拓撲 No-Go" in o243_fr),
    "三線齊")
chk("R4c O243：69/69 PASS", "69/69" in o243_fr, "")

# ────────────────────────────── R5 M16 ──────────────────────────────
print("\n§R5 M16（k = Σlog₂(1/ε)；k = 0 唔係不動點；1 bit = 3/3′ 手性）")
m16_fr = text(M16 / "final_result.md")
chk("R5a M16 final_result 存在", len(m16_fr) > 0, f"{len(m16_fr)} chars")

# 掃 M16 記錄面（.md ＋ .py；排除 data/ 與 logs/）
m16_files = []
for p in sorted(M16.rglob("*")):
    if not p.is_file():
        continue
    rel = p.relative_to(M16).parts
    if rel[0] in ("data", "logs"):
        continue
    if p.suffix in (".md", ".py"):
        m16_files.append(p)
m16_blob = "\n".join(text(p) for p in m16_files)

PAT_KEPS = [
    r"log[₂2]\s*\(\s*1\s*/\s*ε\s*\)",
    r"log_?[₂2]\s*\(\s*1\s*/\s*(?:\\varepsilon|epsilon)",
    r"Σ\s*log[_₂2]?\s*\(\s*1\s*/\s*",   # Σlog₂(1/ε) 形；唔包 Σlog d
]
PAT_K0 = [
    r"k\s*=\s*0\s*唔係不動點",
    r"k\s*=\s*0\s*不是不動點",
    r"k=0\s*唔係不動點",
]
PAT_CHIR = ["3/3′", "3/3'", "Out(A₅)", "Out(A_5)"]


def count_hits(blob, pats):
    n = 0
    for pat in pats:
        n += len(re.findall(pat, blob))
    return n


h_keps = count_hits(m16_blob, PAT_KEPS)
h_k0 = count_hits(m16_blob, PAT_K0)
h_chir = sum(m16_blob.count(s) for s in PAT_CHIR)
print(f"  M16 記錄面檔數 = {len(m16_files)}")
print(f"  hits: Σlog₂(1/ε) = {h_keps} ｜ k=0 唔係不動點 = {h_k0} ｜ 3/3′/Out(A₅) = {h_chir}")

chk("R5b M16 樹含『k = Σlog₂(1/ε)』", h_keps > 0, f"hits={h_keps}（期望 > 0）")
chk("R5c M16 樹含『k = 0 唔係不動點 ⟹ k ≥ 1』", h_k0 > 0, f"hits={h_k0}（期望 > 0）")
chk("R5d M16 樹含『1 bit = 3/3′ 手性／Out(A₅)』", h_chir > 0, f"hits={h_chir}（期望 > 0）")

# M16 自身之 k 係另一對象（度集基數／成員數）
m16_k_is_deg = ("k = B−1 = 3" in m16_fr) or ("成員數 k = 3" in m16_blob)
print(f"  M16 自身之 k：『k = B−1 = 3／成員數 k = 3』 = {m16_k_is_deg}")

# 旁證：M55 追加之三 已載「M16 退回 ZZ2：同名不同物…撤回」
m55_retract = ("同名不同物" in m55_fr) and ("誤引" in m55_fr)
chk("R5e 旁證：M55 追加之三 已記錄『同名不同物／誤引→撤回』", m55_retract,
    "M55 final_result 追加之三（2026-12-19）")

# ────────────────────────────── S 精確算術核（Fraction）──────────────────────────────
print("\n§S 精確算術核（Fraction，結構數重算）")
Nd = 44
B = 4
s1_dim = Fraction(Nd * (Nd - 1), 2)
s1_tgt = Fraction(Nd + 90)
chk("S1 C(N_d,2) = 946 ∧ N_d+Σγ = 134（秩虧 812）",
    s1_dim == 946 and s1_tgt == 134 and (s1_dim - s1_tgt) == 812,
    f"{s1_dim} / {s1_tgt} / {s1_dim - s1_tgt}")

# γ_n = 4 sin²(πn/88) = 2(1−cos(2πn/88))；Σ_{n=1}^{87} γ_n = 2N = 176（Σcos = 0, N=88）
# n=44 自配 ⟹ Σ_{n=1}^{44} γ_n = (176 + 4)/2 = 90
s2 = (Fraction(2 * 88) + Fraction(4)) / 2
chk("S2 Σ_{n=1}^{44} γ_n = 90（= 2(N_d+1)，由 Σcos(2πn/N)=0 精確）", s2 == 90, f"{s2}")

# κ = B^{-2} = 1/16；用 e^{-1} 之交替級數 Fraction 界證 e^{-2} > κ > e^{-3}
from math import factorial

def e_inv_partial(n):
    """Σ_{k=0}^{n} (−1)^k / k! 之 Fraction 精確值"""
    s = Fraction(0)
    for k in range(n + 1):
        term = Fraction(1, factorial(k))
        s += term if k % 2 == 0 else -term
    return s

# 交替級數：s_偶 < e^{-1} < s_奇；取 n=8（偶）與 n=9（奇）
lo_einv = e_inv_partial(8)   # < e^{-1}
hi_einv = e_inv_partial(9)   # > e^{-1}
kappa = Fraction(1, 16)
# e^{-2}: 由 hi_einv 得下界 hi^2 < ... 單調：0<x<y ⟹ x² < y²
# e^{-1} < hi ⟹ e^{-1}² < hi² ⟹ e^{-2} < hi^2（上界）；e^{-1} > lo ⟹ e^{-2} > lo²（下界）
e2_lower = lo_einv * lo_einv
e2_upper = hi_einv * hi_einv
e3_lower = lo_einv * lo_einv * lo_einv
e3_upper = hi_einv * hi_einv * hi_einv
chk("S3 κ = 1/16 夾於 e^{-2} 與 e^{-3} 之間（Fraction 級數界）",
    e2_lower > kappa and e3_upper < kappa,
    f"e^-2 > {float(e2_lower):.6f} > {float(kappa):.6f} > {float(e3_upper):.6f} > e^-3")

s4 = [Fraction(Nd * B ** l) for l in (0, 1)]
chk("S4 細化族 N_ℓ = N_d·B^ℓ：N_0 = 44, N_1 = 176（比 4；many-to-one）",
    s4[0] == 44 and s4[1] == 176 and s4[1] / s4[0] == 4,
    f"preimage count = 4^44 = {4**44}")

# ────────────────────────────── 匯總 ──────────────────────────────
npass = sum(1 for r in RES if r["pass"])
nfail = len(RES) - npass
gate_items = ["R1", "R2", "R3", "R4", "R5"]
gate_status = {}
for g in gate_items:
    rs = [r for r in RES if r["tag"].startswith(g)]
    gate_status[g] = all(r["pass"] for r in rs) if rs else None

print("\n" + "=" * 78)
print("閘項判定：")
for g in gate_items:
    print(f"  [{g}] {'PASS' if gate_status[g] else 'FAIL'}")
gate_ok = all(gate_status[g] for g in gate_items)
print(f"GATE_VERDICT = {'PASS' if gate_ok else 'FAIL（停手：前提變咗，本 M 範圍要重審）'}")
print(f"RESULT {npass}/{len(RES)} PASS, {nfail} FAIL")
print("=" * 78)

out = {
    "script": "01_reproduce_premises.py",
    "gate_items": gate_status,
    "gate_ok": gate_ok,
    "n_pass": npass,
    "n_total": len(RES),
    "checks": RES,
    "m16_scan": {
        "n_files": len(m16_files),
        "hits_keps": h_keps,
        "hits_k0": h_k0,
        "hits_chir": h_chir,
        "m16_k_is_degree": bool(m16_k_is_deg),
        "m55_retract_recorded": bool(m55_retract),
    },
}
(ROOT / "data" / "01_reproduce_premises.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("data/01_reproduce_premises.json written")
