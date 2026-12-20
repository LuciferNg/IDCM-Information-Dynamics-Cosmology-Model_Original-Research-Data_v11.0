#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M63 R2 — H1/H4 判：標度族之 A 能否由既有算子導出？（錨帳本 ＋ 列空間判準）

判準見 docs/00_r1_r2_prereg.md §三（A1–A4），跑前凍結。

做法：把「已閉合關係集 ℒ」寫成【對數指數空間】之線性方程組，
未知元 = 兩個有量綱錨 a ≡ log M₀、g ≡ log ω_ring，以及被定義之觀測量。
判「跨扇區比 μ = M₀/(ħω_ring) 可否被關係集決定」⟺ 泛函 v ≡ e_a − e_g 是否落在係數矩陣之列空間（ℚ 精確）。
  v ∈ rowspan(A) ⟹ μ 被決定 ⟹ H1 生
  v ∉ rowspan(A) ⟹ μ 為 modulus ⟹ H1 死 ⟹ H4 封
另設【正對照】：加一條假設性跨錨關係（m₁ = κ·ħω_ring）⟹ v 必須入 rowspace（證明判準有牙）。

執行：PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/02_r2_h1_anchor_ledger.py
輸出：data/02_r2_ledger.json ＋ 標準輸出（logs/02_r2_ledger.txt）
"""
import json
import os
import sys
from fractions import Fraction as F

import sympy as sp

CHECKS = []


def chk(tag, ok, detail=""):
    CHECKS.append({"tag": tag, "pass": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


# ================================================================ 1 變量表
# 錨（有量綱輸入）：a = log M₀（質量扇區）、g = log ω_ring（引力／真空扇區，M_Pl ≡ ω_ring 同一錨）
# 其餘皆為被關係定義之觀測量／中間量
ANCHORS = ["a", "g"]
VARS = ANCHORS + [
    "m_n", "m_2a", "m_a", "m_44a", "T_c", "Lam_IDCM", "v_SM", "kappa2", "w_scale",
    "G_N", "Lam_eff", "r_d", "T_ring",
    "N_O38", "N_IDCM", "X0", "E_k",
]

# ================================================================ 2 關係集 ℒ（跑前凍結，逐項出處）
# kind: dyn = 動力學／閉合關係（真陳述）｜def = 定義（引入新變量）
REL = [
    ("L1  m_n = M₀√γ_n/2",                 {"m_n": 1, "a": -1},                        "dyn", "M4／M19；v10 O38 旁證"),
    ("L2  m_2a = m_a·m_44−a/M₀",            {"m_2a": 1, "m_a": -1, "m_44a": -1, "a": 1}, "dyn", "O140 FSR（v10）"),
    ("L3  T_c = √(12/7)·M₀",               {"T_c": 1, "a": -1},                        "dyn", "M57"),
    ("L4  Λ_IDCM = ρ√λ_max·M₀",            {"Lam_IDCM": 1, "a": -1},                   "dyn", "O142 機制⑥（v10）"),
    ("L5  v_SM ∝ M₀（246.2196 GeV 已含標度）", {"v_SM": 1, "a": -1},                      "dyn", "O142（v10）"),
    ("L6  κ² = M₀·ω_scale（單位語句）",      {"kappa2": 1, "a": -1, "w_scale": -1},      "dyn", "O81/O86；M14 docs/50 §用語更正"),
    ("L7  G = c⁵/(ħω_ring²N²)",            {"G_N": 1, "g": 2},                         "dyn", "O212"),
    ("L8  Λ_eff = 8πM_Pl²e^{−V_Λ}（對 M₀ 盲）", {"Lam_eff": 1, "g": -2},                    "dyn", "O86；V_Λ=283.0821"),
    ("L9  r_d = πR_world/88，R_world = c/ω_ring", {"r_d": 1, "g": 1},                        "dyn", "O127／O73§10"),
    ("L10 T_ring = 2π/ω_ring",             {"T_ring": 1, "g": 1},                      "dyn", "O121"),
    ("D1  N_O38 ≡ M₀/(ħω_ring)",            {"N_O38": 1, "a": -1, "g": -1},             "def", "定義（M30 docs/00）"),
    ("D2  N_IDCM ≡ 1/(t_Pl·ω_ring)",        {"N_IDCM": 1},                              "def", "定義；t_Pl ≡ ħ/(M_Pl c²) ⟹ A6 證其錨-free"),
    ("D3  X₀ ≡ M₀/E_kchain，E_kchain ≡ √(M_Pl ħω_ring)", {"X0": 1, "E_k": -1},                       "def", "M59 R3／M8"),
    ("D4  E_kchain ≡ √(M_Pl ħω_ring)",      {"E_k": 1, "g": -1},                        "def", "定義（M_Pl ≡ ħωN ⟹ E_k ≡ ħω√N，純 g）"),
]


def vec(d, n=len(VARS)):
    v = [F(0)] * n
    for k, c in d.items():
        if k in ("a", "g") or k in VARS:
            v[VARS.index(k)] += F(c)
    return v


# ---------------------------------------------------------------- 精確列空間工具
def rank(mat):
    m = [row[:] for row in mat]
    if not m:
        return 0
    nrow, ncol = len(m), len(m[0])
    r = 0
    for c in range(ncol):
        piv = None
        for i in range(r, nrow):
            if m[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        pv = m[r][c]
        m[r] = [x / pv for x in m[r]]
        for i in range(nrow):
            if i != r and m[i][c] != 0:
                f = m[i][c]
                m[i] = [m[i][j] - f * m[r][j] for j in range(ncol)]
        r += 1
        if r == nrow:
            break
    return r


def in_rowspace(mat, v):
    """v ∈ rowspan(mat) ⟺ rank([mat; v]) == rank(mat)"""
    return rank(mat) == rank([row[:] for row in mat] + [v[:]])


A_full = [vec(d) for _, d, _, _ in REL]
A_dyn = [vec(d) for _, d, k, _ in REL if k == "dyn"]
v_mu = vec({"a": 1, "g": -1})

# ================================================================ 3 判準 A1：動態關係之錨簽名
print("== 關係集 ℒ（%d 條：dyn %d／def %d）==" % (len(REL), len(A_dyn), len(REL) - len(A_dyn)))
cross_dyn = []
for (name, d, kind, src) in REL:
    anc = [k for k in ANCHORS if d.get(k, 0) != 0]
    print("  %-46s kind=%-4s 錨=%s  [%s]" % (name, kind, "+".join(anc) if anc else "—", src))
    if kind == "dyn" and len(anc) >= 2:
        cross_dyn.append(name)
print()

chk("A1a 全部 %d 條【動力學】關係皆只含【恰一個】錨（齊次性；M6 docs/12 之機械版）" % len(A_dyn),
    all(len([k for k in ANCHORS if d.get(k, 0) != 0]) == 1 for _, d, k, _ in REL if k == "dyn"),
    "cross-anchor dyn = %d 條 %s" % (len(cross_dyn), cross_dyn if cross_dyn else ""))

chk("A1b 含兩錨者【全部】屬定義類（def）——即每條皆引入新變量 ⟹ 非約束",
    all(k == "def" for _, d, k, _ in REL if len([x for x in ANCHORS if d.get(x, 0) != 0]) >= 2),
    "含兩錨之條目 = %s" % [n for n, d, _, _ in REL if len([x for x in ANCHORS if d.get(x, 0) != 0]) >= 2])

# 每條 def 是否真的引入一個「只在該行出現」的新變量（定義性機械判準）
dyn_vars = set()
for _, d, k, _ in REL:
    if k == "dyn":
        dyn_vars |= {v for v in d if d[v] != 0}
def_ok = all(any((v not in ANCHORS) and (v not in dyn_vars) for v in d) for _, d, k, _ in REL if k == "def")
chk("A1c 每條 def 皆引入至少一個『只出現一次』之新變量 ⟹ 其 rank 貢獻為定義而非約束", def_ok,
    "def 行 = %d" % sum(1 for _, _, k, _ in REL if k == "def"))

# ================================================================ 4 判準 A2：μ 是否被決定
r_full = rank(A_full)
chk("A2a 係數矩陣秩（def 全含）rank(A)=%d / 變量 %d" % (r_full, len(VARS)), r_full == len(A_full),
    "nullity=%d" % (len(VARS) - r_full))
mu_decided_full = in_rowspace(A_full, v_mu)
chk("A2b ★ 量測：v ≡ e_a − e_g（= μ）【不】落在 rowspan(A) ⟹ μ 未被決定",
    not mu_decided_full,
    "in_rowspace=%s ⟹ %s" % (mu_decided_full, "μ 為 modulus（H1 死）" if not mu_decided_full else "μ 被決定（H1 生）"))
chk("A2c 判詞：H1 死（μ 不可由 ℒ 決定）⟹ H4 判【封】", (not mu_decided_full),
    "v ∉ rowspan(A)；以 ℚ 精確高斯消元核實")

# ================================================================ 5 正對照（判準有牙）
A_ctrl = [row[:] for row in A_full] + [vec({"m_n": 1, "g": -1})]   # 假設 m₁ = κ·ħω_ring（跨錨）
mu_ctrl = in_rowspace(A_ctrl, v_mu)
chk("A3 正對照：加入假設性跨錨關係（m_n = κ·ħω_ring）⟹ μ 變為可決定（判準非空洞）", mu_ctrl,
    "in_rowspace=%s ⟹ 判準偵測得到跨錨約束" % mu_ctrl)
A_ctrl2 = [row[:] for row in A_full] + [vec({"T_ring": 1, "m_n": 1})]   # 另一型跨錨：T_ring = κ/m_n（週期 ∝ 1/質量）
chk("A3b 第二正對照（T_ring = κ/m_n 型：時間扇區與質量扇區被同一關係綁定）同樣判 μ 可決定",
    in_rowspace(A_ctrl2, v_mu), "in_rowspace=%s" % in_rowspace(A_ctrl2, v_mu))
A_ctrl3 = [row[:] for row in A_full] + [vec({"T_c": 1, "r_d": -1})]   # 反例：只綁 a+g（乘積），不綁 a−g
chk("A3c 判準之【方向性】：T_c = κ·r_d 型只綁 a+g（乘積=標度規範），【不】判 μ 可決定 ⟹ 判準不被乘積型誤觸發",
    not in_rowspace(A_ctrl3, v_mu), "in_rowspace=%s" % in_rowspace(A_ctrl3, v_mu))

# ================================================================ 6 符號核（sympy）
# 自然單位 ħ = c = 1（指數系統與單位制無關；此處只為符號核，數值已於 R1 用 SI 核過）
M0s, ws, Ns = sp.symbols("M_0 omega N", positive=True)
Mpl_sym = ws * Ns            # O212：G = 1/(ω²N²) ⟹ M_Pl = √(1/G) = ωN（M_Pl ≡ ω_ring 同一錨）
tPl_sym = 1 / Mpl_sym        # t_Pl ≡ 1/M_Pl（ħ=c=1）
N_IDCM_sym = sp.simplify(1 / (tPl_sym * ws))
chk("A6 N_IDCM ≡ N（錨-free 純計數）：t_Pl ≡ ħ/(M_Pl c²)、M_Pl ≡ ħωN/c² ⟹ 1/(t_Plω) ≡ N",
    sp.simplify(N_IDCM_sym - Ns) == 0, "1/(t_Pl ω) = %s" % N_IDCM_sym)

m3, al, be = sp.symbols("m_3 alpha beta", positive=True)
lhs2 = (M0s * al) * (M0s * be) / M0s
chk("A7a L2 齊次性：m_a = M₀α、m_44−a = M₀β ⟹ m_a m_44−a/M₀ = M₀·αβ（degree 1）",
    sp.simplify(lhs2 - M0s * al * be) == 0, "%s" % lhs2)
Ek_sym = sp.sqrt(Mpl_sym * ws)
chk("A7b E_kchain ≡ √(M_Pl·ω) = ω√N ⟹ 純 g 之函數（不引入 a）",
    sp.simplify(Ek_sym - ws * sp.sqrt(Ns)) == 0, "E_k = %s" % Ek_sym)
chk("A7c D1 恆等：N_O38 ≡ (M₀/M_Pl)·N_IDCM（H2 之 K7b 重述，μ 為唯一跨錨內容）",
    sp.simplify(M0s / ws - (M0s / Mpl_sym) * N_IDCM_sym) == 0,
    "residual=%s" % sp.simplify(M0s / ws - (M0s / Mpl_sym) * N_IDCM_sym))

# ================================================================ 7 已死接駁族（引用，唯讀；本輪不重推）
CITE = [
    ("C1 Λ_eff ↔ M₀ 接駁", "M30 路 C：Λ_eff 之生成元 {M_Pl, V_Λ} 不含 M₀；接駁比 0/3,083",
     "IDCM-v11.0--Reality-Architecture/main_problems/m30_m0_scale_live_routes/final_result.md"),
    ("C2 N_O38 之算子身份", "M30 路 A：0/788 @5e−5（最近 7.26% = 1450×tol）；乘子延伸 0/870",
     "IDCM-v11.0--Reality-Architecture/main_problems/m30_m0_scale_live_routes/docs/02_route_A_operator_identity.md"),
    ("C3 時間扇區 τ 之身份", "M30 路 D：六個時間量 ∂ln/∂lnM₀ ≡ 0 ⟹ 對 M₀ 盲",
     "IDCM-v11.0--Reality-Architecture/main_problems/m30_m0_scale_live_routes/docs/03_route_D_time_anchor.md"),
    ("C4 μ 之族級掃描", "M14 docs/55：殘差因子於 9 族／6,440 候選 0 命中 @1e−6 ⟹ 族級判死",
     "IDCM-v11.0--Reality-Architecture/main_problems/m14_uds_assignment/docs/55_m0_scale_attack.md"),
    ("C5 離散 RG／MERA 容量", "M59：sup reach = 784.96 vs 4.3758e20（差 17.75 dex）；χ 未唯一逼出",
     "IDCM-v11.0--Reality-Architecture/main_problems/m59_discrete_rg_mera_scale_flow/README.md"),
    ("C6 IRFP／跑動", "M51：verdict = negative（IRFP 路線死）；M6 docs/11：無連續 β ⟹ 無 transmutation",
     "IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp/README.md"),
    ("C7 齊次性／dof 下界", "M6 docs/12：任何晶格泛涵 degree-1 齊次 ⟹ dof ≥ 1；docs/14 B2：錨恰一 ⟹ 可預言",
     "IDCM-v11.0--Reality-Architecture/main_problems/m6_scale_dof_theorem/README.md"),
    ("C8 M53 0-dof 入口", "M53 docs/17 §五：唯一 0-dof 入口 = 標度族（紋理須逐字給定）",
     "IDCM-v11.0--Reality-Architecture/main_problems/m53_ir_cross_scale_layer/docs/18_portable_toolkit.md"),
]
ROOT = "/home/wsl/Projects/IDCM-Original/"
missing = []
for name, verdict, path in CITE:
    if not os.path.exists(ROOT + path):
        missing.append(name)
chk("A8 已死接駁族之引用檔全部存在（%d/%d）" % (len(CITE) - len(missing), len(CITE)),
    not missing, "missing=%s" % missing if missing else "全 resolve")

# 判詞內容抽核：引用檔含關鍵字（防「引了但內容不對」）
kwargs = [
    ("C1", "m30_m0_scale_live_routes/final_result.md", "不含 M₀"),
    ("C5", "m59_discrete_rg_mera_scale_flow/README.md", "784.96"),
    ("C7", "m6_scale_dof_theorem/README.md", "齊次性"),
]
kfail = []
for tag, path, needle in kwargs:
    try:
        txt = open(ROOT + "IDCM-v11.0--Reality-Architecture/main_problems/" + path, encoding="utf-8").read()
        if needle not in txt:
            kfail.append((tag, needle))
    except Exception as e:
        kfail.append((tag, str(e)))
chk("A8b 引用內容抽核：C1／C5／C7 之關鍵字在引用檔內命中", not kfail, "fail=%s" % kfail if kfail else "3/3 命中")

# ================================================================ 8 判詞裝配
chk("A9 ★ 判詞：H1 = ✗（無算子）；H4 = 【封】；重開條件 = 新增一條同時含 a 與 g 之【真約束】"
    "（不引入新變量）＋零新常數＋樣本外預言", (not mu_decided_full) and mu_ctrl,
    "重開見 A3（正對照示範：此類關係一旦存在，判準即翻真）")
n_a = sum(1 for _, d, _, _ in REL if d.get("a", 0) != 0)
n_g = sum(1 for _, d, _, _ in REL if d.get("g", 0) != 0)
chk("A10 帳本普查：含 a 之行 = 7（L1–L6＋D1）、含 g 之行 = 6（L7–L10＋D1＋D4）——逐行計數，防行內打錯錨",
    (n_a, n_g) == (7, 6), "n_a=%d n_g=%d" % (n_a, n_g))

npass = sum(1 for c in CHECKS if c["pass"])
ntot = len(CHECKS)
print()
print("RESULT %d/%d PASS" % (npass, ntot))

out = {
    "round": "M63-R2-H1H4",
    "vars": VARS,
    "relations": [{"name": n, "coeffs": d, "kind": k, "source": s} for n, d, k, s in REL],
    "rank_full": r_full,
    "nullity": len(VARS) - r_full,
    "mu_in_rowspace": mu_decided_full,
    "mu_in_rowspace_positive_control": mu_ctrl,
    "mu_in_rowspace_positive_control_2": in_rowspace(A_ctrl2, v_mu),
    "cross_anchor_dyn_relations": cross_dyn,
    "verdict": {
        "H1": "✗（e_μ ∉ rowspan(A)：ℒ 內無跨錨真約束）",
        "H2": "標度差（見 R1）",
        "H3": "✗（A 之標度部分 ≡ μ 未決定；形狀部分已由 M52／M26／M34／M36 判死）",
        "H4": "【封】——標度族之 A 永久為外部輸入（modulus）",
        "scope": "本判詞範圍 = 已閉合關係集 ℒ（14 條，逐項引）；不覆盖未註冊之新算子類",
        "reopen": "新增一條同時含 a 與 g 且不引入新變量之關係（＋零新常數＋樣本外預言）⟹ e_μ 入 rowspace ⟹ 重開",
    },
    "citations": [{"name": n, "verdict": v, "path": p} for n, v, p in CITE],
    "n_pass": npass,
    "n_total": ntot,
    "checks": CHECKS,
}

os.makedirs("data", exist_ok=True)
with open("data/02_r2_ledger.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

sys.exit(0 if npass == ntot else 1)
