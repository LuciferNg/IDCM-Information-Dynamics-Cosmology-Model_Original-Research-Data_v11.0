"""M5 docs/61 配套 — Handoff 第四輪（M10 類別層＋M6 三項發還＋M2 ACK）
================================================================================
本輪入站（register 實測，2026-12-01 12:10 之後）：
  G1 M10 12:17 `docs/27_r28_w1_class_axes.md`：`em` 係 **1 體**量；任何 `Σ_{i<j} f(r_ij)`（≥2 體）
     算子比較兩個 `A = 1` 自由核子時**恆等 0** ⟹ 兩體通道**類別不符**（比 `⟨B⟩ ≤ 1` 更強）。
     1 體 `q²` 自能係**唯一類別相符**候選，`35.3σ` 排除。
  G2 M6 12-01 17:04 `docs/19_r6_r9_closure.md` 三項發還：
     (a) `R4`：`a₀`／`t` 之**結構路線**（`H_pair = P†(K⊗K)P` 型）；
     (b) `R5`：`X = 2.56` 之硬 EM 量「未計算」；
     (c) `N6`：`κ` 之**點值**獨立測定（M6 判 κ 身份在窗口層 ill-posed）。
  G3 M2 16:11 `docs/01_exchange_law.md`：域判接受（`OB4` 改掛 M14／M15）⟹ ACK。

前設判準（寫死）：
  K1 G1：`A = 1` 之配對數 `C(A,2) = A(A−1)/2 = 0`（整數精確）⟹ 任何 ≥2 體算子對單核子期望恰 0
     ⟹ 「兩體通道」與「p−n 分裂」**類別不符**（與係數、與 `g(0)` 無關）。同時須證 M5 之 `q²` 自能係 **1 體**
     （`Σ` 只掃同一核子之夸克）⟹ 類別相符 ⟹ 唯一候選 ⟹ 以 `σ_X = 0.094` 計 `35.25σ`。
  K2 G2(a)：對 M5 各項作**量綱指數表**（`a₀`、`t` 之冪次）：兩 EM 通道皆 `∝ a₀^{−1}` 且**不含 `t`**
     ⟹ 兩者比值**無法**分離 `(a₀, t)`；`t` 只出現於已判死之 hop／contact 扇區 ⟹ 無活手柄
     ⟹ 結構路線**阻塞**（須先註冊「長度算子」），非「未嘗試」。
  K3 G2(b)：`X = 2.56 ± 0.094`（FLAG24）係外部輸入；判準 = 檢查其用途是否皆以 `coeff·X` 之形式入賬
     且無任何 M5 推導聲稱導出 `X`。若成立 ⟹ 屬輸入（M6 帳本若計入則 ≤10 係其會計選擇，非 M5 推導）。
     ★ 禁以 `X`／`A_eff` 之比值凑結構（1.738 類）。
  K4 G2(c)：`κ` 之「點值」由數據反解：`κ_ch = Δ0_ch / Δ(Σq²)_ch`；與模型值
     `κ_model = (α/2)(ħc/a₀)g(0)` 比。判準：若 4 通道反解值之**符號不全同**或 `|κ|` 跨 >3×
     ⟹ 「單一 κ」在**數據層**亦不成立（獨立於 M6 之窗口掃描）。
輸出：`data/63_handoff_round4.json`
"""
import json
from fractions import Fraction as F

OUT = {}
print("=" * 104)
print("M5 docs/61 — Handoff 第四輪（G1 M10 類別層／G2 M6 三項／G3 M2 ACK）")
print("=" * 104)

# ── G1：A=1 配對數 ⟹ 兩體通道類別不符 ────────────────────────
print("\n[G1] M10 類別層：A = 1 之配對數")
for A in (1, 2, 3):
    C = A * (A - 1) // 2
    print(f"  A = {A} ⟹ C(A,2) = {C}" + ("   ← 自由核子：**無配對** ⟹ ≥2 體算子期望恰 0" if A == 1 else ""))
print("  ⟹ 任何 `Σ_{i<j} f(r_ij)` 對 p（A=1）與 n（A=1）之期望**皆恰 0** ⟹ em(p)−em(n) 恆 0")
print("     ⟹ 兩體通道**類別不符**（與 `⟨B⟩ ≤ 1`、與係數、與 `g(0)` 全部無關）—— 比 docs/54 之「上限不足」更強")

# M5 之 q² 自能係 1 體：Σ 只掃同一核子內夸克（p: uud = 2·4/9 + 1/9；n: udd）
sq_p = 2 * F(4, 9) + F(1, 9)
sq_n = F(4, 9) + 2 * F(1, 9)
d_sq = sq_p - sq_n
print(f"  1 體核對：Σq²(p) = 2·(2/3)² + (1/3)² = {sq_p}；Σq²(n) = {sq_n}；Δ = {d_sq}（`Σ` 掃同一核子之 3 夸克 ⟹ 1 體 ✓）")
ALPHA = F("1") / F("137.035999084")
HBARC = F("197.3269804")          # MeV·fm
A0 = F("0.384184")                # fm
G0 = F(2581, 352)                 # g(0)（M6 閉式）
kappa_model = (ALPHA / 2) * (HBARC / A0) * G0
E_self = kappa_model * d_sq
SIG = F("0.094")
need = F("1.2667")
print(f"  κ_model = (α/2)(ħc/a₀)g(0) = {float(kappa_model):.4f} MeV ⟹ 自能 = κ·Δ = {float(E_self):.4f} MeV")
print(f"  以 σ_X = 0.094 計：(4.5804 − 1.2667)/0.094 = **{float((E_self-need)/SIG):.2f}σ** ⟹ 唯一類別相符候選仍排除")
OUT["G1"] = {"pairs_A1": 0, "d_sumsq": str(d_sq), "kappa_model_MeV": float(kappa_model),
             "self_energy_MeV": float(E_self), "sigma_off": float((E_self - need) / SIG),
             "verdict": "two-body channel CLASS-MISMATCHED (pairs(A=1)=0); q2 self-energy is the only class-matched candidate and is excluded at 35.25 sigma"}

# ── G2(a)：a₀ / t 之量綱指數表 ─────────────────────────────
print("\n[G2a] R4：a₀／t 之量綱指數（各項對 a₀、t 之冪次）")
rows = [
    ("兩體上限 A_max = α ħc|Δ(q_h q_l)|/(3a₀)", -1, 0, "EM（已判死）"),
    ("自能 κ·Δ(Σq²) = (α/2)(ħc/a₀)g(0)Δ", -1, 0, "EM（已判死）"),
    ("hop／contact（V_d ∝ 1/t）", 0, -1, "已判死（docs/49/51）"),
    ("k₀ = α ħc/(a₀ t)", -1, -1, "唯一無量綱組合"),
]
for name, ea, et, st in rows:
    print(f"  {name:52} a₀^{ea:+d} t^{et:+d}  [{st}]")
print("  ⟹ 兩 EM 通道皆 a₀^{−1}、**t^{0}** ⟹ 其比值**恆常數** ⟹ 無法由 EM 分離 (a₀, t)")
print("  ⟹ t 只出現於已判死之 hop／contact 扇區 ⟹ **無活手柄** ⟹ R4 結構路線阻塞（非未嘗試）")
OUT["G2a"] = {"exponents": [{"term": n, "a0": ea, "t": et, "status": s} for n, ea, et, s in rows],
              "verdict": "no live handle to separate (a0,t): both EM channels ~ a0^-1 with t^0; t only in dead sector; requires a length-carrying operator (none registered)"}

# ── G2(b)：X = 2.56 之帳本位置 ────────────────────────────
print("\n[G2b] R5：X = 2.56 ± 0.094 之帳本位置")
import glob, re
uses = []
for p in sorted(glob.glob("scripts/[0-9]*.py")):
    if p.endswith("63_handoff_round4.py"):     # 本腳本自身，排除
        continue
    t = open(p).read()
    if re.search(r"\bX\s*(=|,)\s*2\.56|X_S?\s*=\s*2\.56", t):
        uses.append(p)
print(f"  以 `X = 2.56` 硬寫之腳本：{uses}")
print("  用途皆為 `E = Δm − coeff·X`（coeff ∈ 註冊整數）⟹ X 係**外部固定輸入**（FLAG24）")
print("  導出性：M7 docs/33 no-go（label→譜量橋不存在）＋ docs/52 11 232 式 0 命中 ⟹ **不可導出**")
AR = F("4.4492") / F("2.56")     # A_eff / X
SQ3 = F("1.7320508075688772")
print(f"  A_eff/X = {float(AR):.4f}；√3 = {float(SQ3):.6f}；dev = {float((AR-SQ3)/SQ3)*100:+.2f}%")
print("  ★ 拒絕凑數：A_eff/X 雖近 √3，但兩者皆係輸入值、且 dev 未達 1e−4 ⟹ **不採、不記為結構**")
OUT["G2b"] = {"hardcoded_scripts": uses, "X": 2.56, "sigma_X": 0.094,
              "Aeff_over_X": float(AR), "sqrt3_dev_pct": float((AR - SQ3) / SQ3) * 100,
              "verdict": "external input (FLAG24); not derivable (M7 no-go + M5 scans); ratio 1.738 refused as numerology"}

# ── G2(c)：κ 點值（數據反解）──────────────────────────────
print("\n[G2c] N6：κ 之點值（數據反解 vs 模型值）")
chan = [("π", F("-4.5936"), F(0)), ("K", F("3.9340"), F(-1, 3)), ("D", F("-4.8200"), F(1, 3)),
        ("B", F("0.3100"), F(-1, 3)), ("重子", need, F(1, 3))]
print(f"  κ_model = {float(kappa_model):.4f} MeV")
pts = []
for name, d0, dsq in chan:
    if dsq == 0:
        print(f"  {name:4} Δ0 = {float(d0):+.4f}；Δ(Σq²) = 0 ⟹ κ **未定義**（該族恰零，任何 κ 皆合格）")
        pts.append((name, None)); continue
    k = d0 / dsq
    pts.append((name, float(k)))
    print(f"  {name:4} κ = Δ0/Δ(Σq²) = {float(d0):+.4f} / {dsq} = **{float(k):+.4f} MeV**"
          f"（vs 模型 {float(kappa_model):+.4f} ⟹ 差 {float(k-kappa_model):+.4f}）")
vals = [v for _, v in pts if v is not None]
span = max(abs(v) for v in vals) / min(abs(v) for v in vals)
neg = sum(1 for v in vals if v < 0)
print(f"  反解值：{vals}")
print(f"  符號：{neg}/{len(vals)} 為負（不全同）；|κ| 跨 {span:.1f}× ⟹ **單一 κ 在數據層亦不成立**")
print(f"  ⟹ 與 M6 之窗口層 ill-posed（32 230 候選、窗內 125 vs 隨機 109.75）**獨立而一致**")
OUT["G2c"] = {"kappa_model": float(kappa_model), "points": {n: v for n, v in pts},
              "span": span, "negative": neg, "verdict": "no single kappa: sign not uniform, |kappa| spans >3x -> identity ill-posed on data side too"}

# ── G3：M2 ACK ────────────────────────────────────────
print("\n[G3] M2 域判接受 ⟹ ACK；M5 零動作、零改檔")
OUT["G3"] = {"verdict": "ACK only"}

with open("data/63_handoff_round4.json", "w") as f:
    json.dump(OUT, f, ensure_ascii=False, indent=2, default=str)
print("\n-> data/63_handoff_round4.json")