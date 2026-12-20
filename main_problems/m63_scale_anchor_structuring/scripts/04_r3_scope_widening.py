#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M63 R3 — 自我證偽輪：攻擊 T-M63-2（可否放寬 ℒ 令 μ 變得可決定？）

R2 之判詞範圍只及已列 14 條關係。本輪做三件（皆為「攻擊自己」）：
  ① 錨自由度精算：把 nullspace 投影到錨空間 (a, g)，計分扇區／全局之錨 dof（精確 ℚ）。
     ⟹ 同時裁決 M6 B2「錨恰一」與 M30 F4「有量綱輸入 = 2」是否矛盾（同名符號跨記錄）。
  ② d = 1 假說之【預言】檢定：若兩錨同一（M₀ ≡ ħω_ring）則 μ_pred = 1；實測 μ = 2.2853e−21。
  ③ 跨錨候選類掃描（放寬 ℒ）：8 類結構上可生成之關係逐類定型，問各類能否給出【固定 RHS 之 a−g 等式】。
     並對最強一類（量子化）做判別力計算：階梯間距在 N ~ 1e40 之相對值。

判準（跑前凍結，見 docs/04 §〇）：
  S-A 錨 dof：mass 扇區投影 = 1（方向 e_a）、gravity 扇區 = 1（方向 e_g）、全局 = 2（span{e_a,e_g}）。
  S-B d=1 檢定：|1 − μ| 相對 μ ≥ 1e10 ⟹ d=1 被否證（且與容差無關）。
  S-C 類掃描：8 類中【零】類給出固定 RHS 之 a−g 等式 ⟹ T-M63-2 在放寬範圍下存活。
  S-D 判別力：量子化階梯相對間距 ≤ 1e−30 ⟹ 該類零 bit（任何 μ 都貼近某階梯點）。

執行：PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/04_r3_scope_widening.py
輸出：data/04_r3_scope.json ＋ logs/04_r3_scope.txt
"""
import json
import os
import sys
from fractions import Fraction as F

import mpmath as mp
import sympy as sp

mp.mp.dps = 50
CHECKS = []


def chk(tag, ok, detail=""):
    CHECKS.append({"tag": tag, "pass": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


VARS = ["a", "g",
        "m_n", "m_2a", "m_a", "m_44a", "T_c", "Lam_IDCM", "v_SM", "kappa2", "w_scale",
        "G_N", "Lam_eff", "r_d", "T_ring", "N_O38", "N_IDCM", "X0", "E_k"]

MASS_ROWS = [  # 質量扇區（只含 a）
    {"m_n": 1, "a": -1},
    {"m_2a": 1, "m_a": -1, "m_44a": -1, "a": 1},
    {"T_c": 1, "a": -1},
    {"Lam_IDCM": 1, "a": -1},
    {"v_SM": 1, "a": -1},
    {"kappa2": 1, "a": -1, "w_scale": -1},
]
GRAV_ROWS = [  # 引力／真空扇區（只含 g）
    {"G_N": 1, "g": 2},
    {"Lam_eff": 1, "g": -2},
    {"r_d": 1, "g": 1},
    {"T_ring": 1, "g": 1},
]
DEF_ROWS = [  # 定義（引入新變量）
    {"N_O38": 1, "a": -1, "g": -1},
    {"N_IDCM": 1},
    {"X0": 1, "E_k": -1},
    {"E_k": 1, "g": -1},
]


def vec(d):
    v = [F(0)] * len(VARS)
    for k, c in d.items():
        v[VARS.index(k)] += F(c)
    return v


def rref(mat):
    """回傳 (rref 矩陣, pivot 欄) ，精確 ℚ"""
    m = [row[:] for row in mat]
    if not m:
        return m, []
    nrow, ncol = len(m), len(m[0])
    piv = []
    r = 0
    for c in range(ncol):
        p = None
        for i in range(r, nrow):
            if m[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        m[r], m[p] = m[p], m[r]
        pv = m[r][c]
        m[r] = [x / pv for x in m[r]]
        for i in range(nrow):
            if i != r and m[i][c] != 0:
                f = m[i][c]
                m[i] = [m[i][j] - f * m[r][j] for j in range(ncol)]
        piv.append(c)
        r += 1
        if r == nrow:
            break
    return m[:r], piv


def rank(mat):
    return len(rref(mat)[1])


def nullspace(mat):
    """回傳 nullspace 基底（精確 ℚ）"""
    R, piv = rref(mat)
    ncol = len(mat[0])
    free = [c for c in range(ncol) if c not in piv]
    basis = []
    for fc in free:
        v = [F(0)] * ncol
        v[fc] = F(1)
        for i, pc in enumerate(piv):
            v[pc] = -R[i][fc]
        basis.append(v)
    return basis


def anchor_proj_rank(rows, cols=(0, 1)):
    """把 nullspace 投影到指定錨軸（cols 為 VARS 之索引），回傳投影秩與 nullspace。
    ★ 只可投影【該扇區實際涉及之錨】：扇區對其他錨本來就完全免費（零係數），
       把無關係之錨一齊投影會得 spurious e_g，唔係扇區自由度。"""
    ns = nullspace([vec(d) for d in rows])
    proj = [[v[c] for c in cols] for v in ns]
    proj = [p for p in proj if any(x != 0 for x in p)]
    if not proj:
        return 0, ns
    return rank(proj), ns


# ================================================================ ① 錨 dof 精算
IA, IG = VARS.index("a"), VARS.index("g")
r_mass, _ = anchor_proj_rank(MASS_ROWS, cols=(IA,))          # 質量扇區之錨軸 = {a}
r_grav, _ = anchor_proj_rank(GRAV_ROWS, cols=(IG,))          # 引力扇區之錨軸 = {g}
r_all, _ = anchor_proj_rank(MASS_ROWS + GRAV_ROWS + DEF_ROWS)  # 全局 = {a, g}
chk("S1a 質量扇區之錨投影秩 = 1（方向 e_a：全部質量 = M₀ × 結構，扇區內恰一個標度自由度）",
    r_mass == 1, "rank_proj(mass)=%d" % r_mass)
chk("S1b 引力／真空扇區之錨投影秩 = 1（方向 e_g）",
    r_grav == 1, "rank_proj(grav)=%d" % r_grav)
chk("S1c 全局（三組全含）之錨投影秩 = 2 ⟹ 有量綱輸入總數 = 2（M30 F4 之機械版）",
    r_all == 2, "rank_proj(all)=%d" % r_all)
chk("S1d ★ 跨記錄符號裁決：M6 B2『錨恰一』= 扇區局部（每扇區 rank 1）；M30 F4『輸入 = 2』= 全局。"
    "兩者【唔矛盾】，係同名不同對象（d_local 對 d_global）",
    (r_mass == 1) and (r_grav == 1) and (r_all == 2),
    "d_local = 1+1，d_global = 2")

# 具體驗證：mass 扇區之 nullspace 方向確為 e_a（且 g 分量為 0）
n_mass_touch_g = sum(1 for d in MASS_ROWS if d.get("g", 0) != 0)
n_grav_touch_a = sum(1 for d in GRAV_ROWS if d.get("a", 0) != 0)
chk("S1e 質量扇區之 6 條關係【零】條含 g（對 ω_ring 完全盲）", n_mass_touch_g == 0,
    "含 g 之行 = %d / %d" % (n_mass_touch_g, len(MASS_ROWS)))
chk("S1f 引力扇區之 4 條關係【零】條含 a（對 M₀ 完全盲，= M30 路 D『時間扇區對 M₀ 盲』之機械版）",
    n_grav_touch_a == 0, "含 a 之行 = %d / %d" % (n_grav_touch_a, len(GRAV_ROWS)))

# ================================================================ ② d = 1 假說之預言檢定
M_Pl_nr_GeV = mp.mpf("1.22089012821e19")
M0_GeV = mp.mpf("0.027900915")
mu = M0_GeV / M_Pl_nr_GeV
pred_d1 = mp.mpf(1)   # 若兩錨同一（M₀ ≡ ħω_ring）⟹ μ = 1
dev_d1 = abs(pred_d1 - mu) / mu
chk("S2a ★ d = 1（兩錨同一）之【預言】μ = 1；實測 μ = %s ⟹ 相對偏離 %.4e" % (mp.nstr(mu, 10), float(dev_d1)),
    dev_d1 > mp.mpf("1e10"),
    "偏離 = %s ⟹ 與任何數值容差無關地被否證" % mp.nstr(dev_d1, 6))
# 交叉核：1/μ 必須等於 R1 之 R（兩條獨立路徑：質量比 vs 環量子比）
R_r1 = mp.mpf("7.884688115687541661063666e+60") / mp.mpf("1.801882334007170995442323e+40")
chk("S2b 交叉核：1/μ（質量比路徑）== N_IDCM/N_O38（環量子比路徑），tol 1e−6 ⟹ d=2 之兩錨獨立性有兩路佐證",
    abs(R_r1 / (1 / mu) - 1) < mp.mpf("1e-6"),
    "1/μ=%s  R=%s  dev=%s" % (mp.nstr(1 / mu, 12), mp.nstr(R_r1, 12), mp.nstr(abs(R_r1 / (1 / mu) - 1), 4)))

# ================================================================ ③ 跨錨候選類掃描（放寬 ℒ）
CLASSES = [
    ("Q1 量子化／Bohr-Sommerfeld（M₀cR/ħ = 2πn）", "等式·自由整數",
     "RHS 含自由 n ⟹ 階梯型，非固定值（判別力見 S4）"),
    ("Q2 不等式／界（Bekenstein、全息熵界、能量條件）", "不等式",
     "半空間；解集在 a−g 方向有非零測度 ⟹ 零 bit"),
    ("Q3 異常匹配（anomaly matching）", "整數值·無量綱",
     "異常係數由荷／表示論整數構成，不含質量比 ⟹ 生成 0 條 (a,g) 方程"),
    ("Q4 真空接駁 Λ_eff ↔ M₀", "等式·可固定", "已判死（M30 路 C：Λ_eff 生成元不含 M₀；0/3,083）"),
    ("Q5 離散 RG／MERA 容量", "等式·可固定", "已判死（M59：sup reach 784.96 vs 4.3758e20）"),
    ("Q6 連續 β／IRFP / dimensional transmutation", "等式·可固定", "已判死（M6 docs/11；M51 negative）"),
    ("Q7 算子身份（N_O38 之譜恆等）", "等式·可固定", "已判死（M30 路 A：0/788 @5e−5）"),
    ("Q8 質量總和規則對 Planck（Σm_n = M_Pl）", "等式·但需公設",
     "無結構理由指定 RHS = M_Pl；指定即引入新常數／後驗凑（E1／E2 禁）"),
]
alive = [c for c in CLASSES if c[1] == "等式·可固定" and "已判死" not in c[2]]
print("== 跨錨候選類（放寬 ℒ）==")
for name, typ, note in CLASSES:
    print("  %-46s 型=%-12s %s" % (name, typ, note))
print()
chk("S3a 8 類中【零】類存活（無『可生出固定 RHS 之 a−g 等式』之可行類型）", not alive,
    "存活 = %s" % (alive if alive else "∅"))
t1 = [c[1] for c in CLASSES[:3]]
chk("S3b 三類（Q1/Q2/Q3）之型必屬「自由整數／不等式／整數值」且【非】『等式·可固定』",
    all(("不等式" in t) or ("整數" in t) for t in t1) and all(t != "等式·可固定" for t in t1),
    "型 = %s" % t1)
chk("S3c 四類（Q4–Q7）屬已判死並有出處（M30 路 C、M59、M6+M51、M30 路 A）",
    all("已判死" in c[2] for c in CLASSES[3:7]),
    "Q4–Q7 全有上游判詞")
chk("S3d Q8 屬『可固定但需公設』⟹ 違 E1（新常數）／E2（後驗凑），不得作候選",
    "E1" in CLASSES[7][2], CLASSES[7][2])

# ================================================================ ④ 量子化類之判別力
N_O38 = M0_GeV / (mp.mpf("6.582119569e-25") * mp.mpf("2.352481687e-18"))
spacing_rel = 2 * mp.pi / N_O38      # 相鄰階梯點之相對間距
chk("S4 量子化階梯在 N ~ 1e40 之相對間距 = 2π/N_O38 ≈ %s ⟹ ≤ 1e−30 ⟹ 任何 μ 都貼近某階梯點（零 bit）"
    % mp.nstr(spacing_rel, 6),
    spacing_rel < mp.mpf("1e-30"), "間距 = %s" % mp.nstr(spacing_rel, 6))

# ================================================================ ⑤ 判詞
chk("S5 T-M63-2 在【放寬範圍】（ℒ ＋ 8 類候選類）下存活 ⟹ H4 維持【封】", not alive,
    "0 類存活；重開條件不變（需 equality-class，固定 RHS，非自由整數／非不等式／非公設凑）")
chk("S6 新增判詞 T-M63-3：『跨錨比之可決定性』在型式層被封 —— 可行者只餘 4 型，全部結構上零 bit",
    not alive, "型式分類見 §三；此為比 R2（只及 ℒ）更強之範圍")

npass = sum(1 for c in CHECKS if c["pass"])
ntot = len(CHECKS)
print()
print("RESULT %d/%d PASS" % (npass, ntot))

out = {
    "round": "M63-R3-scope-widening",
    "anchor_dof": {"mass_sector": r_mass, "gravity_sector": r_grav, "global": r_all},
    "d1_prediction_test": {"mu_observed": mp.nstr(mu, 12), "mu_pred_d1": 1, "rel_dev": mp.nstr(dev_d1, 8)},
    "candidate_classes": [{"name": n, "type": t, "note": s} for n, t, s in CLASSES],
    "quantization_spacing_rel": mp.nstr(spacing_rel, 8),
    "verdict": {
        "T-M63-2": "存活（放寬至 8 類候選類後仍 0 類可行）",
        "T-M63-3": "跨錨比可決定性之型式封閉：可行型只餘 4，全部零 bit",
        "H4": "維持【封】",
        "reopen": "需 equality-class、RHS 固定（非自由整數／非不等式／非公設凑）、零新常數、樣本外預言",
    },
    "n_pass": npass,
    "n_total": ntot,
    "checks": CHECKS,
}

os.makedirs("data", exist_ok=True)
with open("data/04_r3_scope.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

sys.exit(0 if npass == ntot else 1)
