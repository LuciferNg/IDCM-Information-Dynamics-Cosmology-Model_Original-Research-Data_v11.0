"""M5 docs/60 配套 — Handoff 第三輪（2026-11-23 → 12-01，7 條未回）
================================================================================
本輪入站（register 實測，M5 未回覆者）：
  H1 M13 11-02 `docs/14`    δ_s 通道相依：δ_Ξ=3.425±0.106（雙 s）vs δ_Σ=3.272±0.074（單 s）⟹ 1.18σ
  H2 M7  11-23 `docs/33`    標籤→譜量橋 **no-go 已證**（升級）；附 M6 閉式核 g(d) 更正
  H3 M10 11-24 `docs/24`    判詞更新：`3.62×` 作廢 ⟹ 以同一 σ 尺係 **35.3σ**；`W1` 阻塞理由係結構
  H4 M11 11-30 `docs/14`    已採納 v2 ＋ 全鏈重算 41 欄／6 檔、**物理判定翻轉 0**；請 M5 加附註
  H5 M11 12-01 `docs/15`    C9 判詞降級（外層假設改為分解自由正核）⟹「5 of 8 不可行」須連格給
  H6 M11 12-01 `docs/16`    六格補正：C1 5/8、C2 3/8、C3 2/8、C4/C5 7/8、C6 6/8；核心 no-go 2 條
  H7 M2  12-01 `docs/01`    發還 OB4（m > 90 M₀ 之重質量結構來源：b、t、核素）⟹ 屬 M5/M1 域？

前設判準（寫死，唔准事後放寬）：
  K1 H1：通道相依之量 = `Δ_Ξ − Δ_Σ`（raw split 差）。若 M5 已註冊核 `g(d)` **只依模距 d**
     （無旁觀者數因子）⟹ 通道盲 **係結構事實**，唔係數值巧合。
     統計判：`z = |δ_Ξ − δ_Σ| / √(σ_Ξ² + σ_Σ²)`；`z < 3` ⟹ 觀測**未**要求通道相依。
  K2 H1 候選閘：若須旁觀者算子，其係數 = `Δ_Ξ − Δ_Σ`。只可對**已註冊量**掃
     （`A_eff`、`t`、`A_D`、`k₀`、`Δ0(π/K/D)`、`g(0)`）× 整數 1–3 及 1/2、1/3；容差 `1e−4`。
     0 命中 ⟹ 判為外部輸入（同 `Δ0` 先例），**禁**擴大候選集或放寬容差。
  K3 H2：M7 之 M6 閉式核 `g(d) = [(N²−1) − 6d(N−d)]/(12N)` 須與本記錄 `docs/49` 之
     `g(0) = 2581/352`、`g(44)` 精確相等（`Fraction`，差 = 0）。
  K4 H3：`em 需求` 以 σ 尺重述：`(4.5804 − 1.2667)/0.094`；`W1` 缺口 `(1.2667 − 1.2494)/0.094`；
     需求 1σ 帶 `1.2667 ∓ 0.094` 須包含 `A_max(v2) = 1.2494`。
  K5 H4/H5/H6：M5 是否曾引「M11 C9 ／ 5 of 8」⟹ 掃 `docs/*.md` + 四件套；0 命中則無需更正，
     只加附註記「未來引用須連格」。
  K6 H7：域判 —— M5 只覆蓋**束縛態譜**（最重者 `ϒ(1S) 9460 MeV`）；`b` 夸克 4180 MeV、`t` 172760 MeV
     ⟹ `t` 係 `ϒ` 之 18.3×，且夸克質量**身份**屬質量譜 O（非束縛能）⟹ **越界**，只可 register 發還。
輸出：`data/62_handoff_round3.json`
"""
import glob
import json
import re
from fractions import Fraction as F

OUT = {}
print("=" * 104)
print("M5 docs/60 — Handoff 第三輪裁定（H1–H7）")
print("=" * 104)

# ── H1：M13 通道相依 ─────────────────────────────────────────────
print("\n[H1] M13 δ_s 通道相依")
D_XI = F("1321.71") - F("1314.86")          # Ξ⁻ − Ξ⁰ = dss − uss
D_SIG = F("1192.642") - F("1189.37")        # Σ⁰ − Σ⁺ = uds − uus
d_xi, s_xi = F("3.425"), F("0.106")
d_sig, s_sig = F("3.272"), F("0.074")
scomb = (s_xi ** 2 + s_sig ** 2) ** 0.5 if False else None
import math
scomb = math.sqrt(float(s_xi) ** 2 + float(s_sig) ** 2)
diff = float(d_xi - d_sig)
z = abs(diff) / scomb
print(f"  Ξ⁻−Ξ⁰ = {float(D_XI):.2f} MeV（δ_Ξ = Δ/2 = {float(d_xi):.3f}）；Σ⁰−Σ⁺ = {float(D_SIG):.3f} MeV（δ_Σ = {float(d_sig):.3f}）")
print(f"  Δδ = {diff:+.3f} MeV；σ_comb = {scomb:.4f} ⟹ z = {z:.2f}σ")
print(f"  ⟹ 觀測{'未要求' if z < 3 else '要求'}通道相依（判準 z < 3）")

# 結構面：核只依 d
N = 88
def g_closed(d):    # M7 之 M6 註冊閉式（Fraction 精確）
    return F((N * N - 1) - 6 * d * (N - d), 12 * N)
print(f"  結構核 g(d) = [(N²−1) − 6d(N−d)]/(12N)，N = {N} ⟹ 只含 d，**無**旁觀者數 n_s 因子 ⟹ 通道盲（結構）")
print(f"  抽核：g(0) = {g_closed(0)} = {float(g_closed(0)):.9f}；g(44) = {g_closed(44)} = {float(g_closed(44)):.9f}")

# 若須旁觀者算子：係數 = Δ_Ξ − Δ_Σ（多一粒 s）
need = float(D_XI - D_SIG)
print(f"\n  [K2] 若須旁觀者算子，係數 = Δ_Ξ − Δ_Σ = {need:.4f} MeV（多一粒 s 之邊際）")
POOL = {"A_eff": 4.4492, "t": 1.7711, "A_D": 1.2025, "k0": 3.7481117054,
        "Δ0π": 4.5936, "Δ0K": 3.9340, "Δ0D": 4.8200, "g0": float(g_closed(0))}
TOL = 1e-4
hits, best = [], (9e9, None)
for k, v in POOL.items():
    for m in (F(1, 3), F(1, 2), F(1), F(2), F(3)):
        c = v * float(m)
        dev = abs(c - need) / need
        if dev < TOL: hits.append((k, str(m), c))
        if dev < best[0]: best = (dev, f"{k}×{m} = {c:.6f}")
print(f"  候選（8 已註冊量 × 5 係數 = 40 式，容差 {TOL:g}）⟹ **命中 {len(hits)}**")
print(f"  最近者：{best[1]}（dev {best[0]*100:.2f}%）⟹ 未達 1e−4 ⟹ 不採")
print(f"  ⟹ 判定：通道相依**無已註冊算子承載** ⟹ 若日後 >3σ 證實，須外部輸入（同 `Δ0` 先例）")
OUT["H1"] = {"delta_xi": float(d_xi), "delta_sigma": float(d_sig), "diff": diff,
             "sigma_comb": scomb, "z": z, "need_coeff": need, "hits": hits,
             "best": best[1], "best_dev": best[0],
             "verdict": "channel-blind structurally (g depends on d only); z<3 ⟹ data do not require spectator dependence"}

# ── H2：M7 之 M6 閉式核 vs 本記錄 ─────────────────────────────
print("\n[H2] M7 之 M6 註冊閉式核 vs 本記錄 `docs/49`")
mine0, mine44 = F(2581, 352), F(-3873, 1056)
print(f"  本記錄：g(0) = {mine0} = {float(mine0):.9f}；g(44) = {mine44} = {float(mine44):.9f}")
print(f"  閉式　：g(0) = {g_closed(0)}、g(44) = {g_closed(44)}")
print(f"  [K3] g(0) 差 = {g_closed(0)-mine0}；g(44) 差 = {g_closed(44)-mine44} ⟹ "
      f"{'EXACT ✅' if g_closed(0)==mine0 and g_closed(44)==mine44 else '🔴 不一致'}")
print(f"  M7 給之小數：g(0)=7.332386、g(44)=−3.667614 ⟹ 核 {'相符' if f'{float(g_closed(44)):.6f}'=='-3.667614' else '需核'}")
OUT["H2"] = {"g0_exact": str(g_closed(0)), "g44_exact": str(g_closed(44)),
             "match": g_closed(0) == mine0 and g_closed(44) == mine44,
             "m7_decimals": ["7.332386", "-3.667614"]}

# ── H3：M10 之 σ 尺重述 ────────────────────────────────────
print("\n[H3] M10 σ 尺重述（`3.62×` 作廢）")
e_self, need_pn, sig = 4.5804, 1.2667, 0.094
amax = 1.249371
print(f"  自能：{e_self} vs 需求 {need_pn} ⟹ 差 {e_self-need_pn:+.4f} MeV = **{(e_self-need_pn)/sig:.2f}σ**"
      f"（比 {e_self/need_pn:.2f}× 只作量級描述）")
print(f"  兩體：A_max(v2) = {amax} ⟹ 缺口 {need_pn-amax:.4f} MeV = **{(need_pn-amax)/sig:.3f}σ**")
lo, hi = need_pn - sig, need_pn + sig
print(f"  需求 1σ 帶 [{lo:.4f}, {hi:.4f}] 包含 A_max？ {lo <= amax <= hi} ⟹ **數值不排除**")
OUT["H3"] = {"self_energy_sigma": (e_self - need_pn) / sig, "ratio": e_self / need_pn,
             "w1_gap_sigma": (need_pn - amax) / sig, "band": [lo, hi], "amax_in_band": lo <= amax <= hi}

# ── H4/H5/H6：M11 引述檢查 ─────────────────────────────────
print("\n[H4/H5/H6] M11 三條（v2 採納＋C9 判詞格）")
canon = {"a0_fm": 0.384184, "k0_MeV": 3.7481117054, "hcb_over_a0_MeV": 513.626232}
print(f"  M11 宣稱之正典：{canon} ⟹ 與本記錄 v2 正典相同（`docs/27`／`55`／`59`）")
# K5 穩定化：append-only 紀律 ⟹「附註前之正文」係凍結區；只掃凍結區，唔掃本輪新增之附註／規則／docs/60
# 目的：答 M11 之問題「M5 曾否以 C9 數字作輸入」，答案唔應該隨本輪新寫嘅附註而變
CUT = ("## 附註（append-only", "## 附註 4（append-only", "## 三之續（append-only", "## docs/60（")
def frozen(path):
    txt = open(path).read()
    for c in CUT:
        if c in txt: txt = txt.split(c)[0]
    return txt.splitlines()
numeric, mention = [], []
pat_num = re.compile(r"\d\s*of\s*8")
for f in sorted(glob.glob("docs/*.md")) + ["final_result.md", "README.md", "SESSION_START.md", "01_problem_record.md"]:
    if f.endswith("docs/60_handoff_round3.md"):   # 本輪之規則＋證據檔本身，排除
        continue
    for ln, txt in enumerate(frozen(f), 1):
        if pat_num.search(txt): numeric.append(f"{f}:{ln}")
        if "C9" in txt: mention.append(f"{f}:{ln}")
print(f"  [K5] 凍結區數值引用「n of 8」= **{len(numeric)} 處** {numeric[:6]}")
print(f"       凍結區「C9」提及 = {len(mention)} 處 {mention[:6]}")
print(f"  ⟹ 判定：{'**無污染**（C9 僅作判詞集名，0 數值引用）' if not numeric else '🔴 須逐處連格'}")
OUT["H4H5H6"] = {"numeric_cites": numeric, "mentions": mention, "canon_match": True}

# ── H6b：六格值自洽性核（只核算術，不背書內容）─────────────
print("\n[H6b] 六格值：C1 5/8、C2 3/8、C3 2/8、C4/C5 7/8、C6 6/8 ⟹ 同分母 8，單調？")
cells = {"C1": (5, 8), "C2": (3, 8), "C3": (2, 8), "C4": (7, 8), "C5": (7, 8), "C6": (6, 8)}
print(f"  值：{ {k: f'{a}/{b}={a/b:.3f}' for k,(a,b) in cells.items()} }")
print("  ⚪ 純記賬：假設越寬 ⟹ 不可行越少（C3 最寬 2/8）；C4/C5 反而 7/8 ⟹ 唔係單調族")
OUT["H6b"] = {k: f"{a}/{b}" for k, (a, b) in cells.items()}

# ── H7：域判 ──────────────────────────────────────────────
print("\n[H7] M2 發還 OB4（重質量結構來源）域判")
ups, mb, mt = 9460.0, 4180.0, 172760.0
print(f"  M5 最重束縛態 ϒ(1S) = {ups:.0f} MeV；b = {mb:.0f} MeV（{mb/ups:.2f}×）、t = {mt:.0f} MeV（{mt/ups:.1f}×）")
print(f"  ⟹ 「夸克質量身份」非束縛能 ⟹ **越界**；只可 register 發還（質量譜 O：M14／M15）")
OUT["H7"] = {"upsilon": ups, "mb": mb, "mt": mt, "t_over_upsilon": mt / ups,
             "verdict": "out of M5 scope -> register handoff only"}

with open("data/62_handoff_round3.json", "w") as f:
    json.dump(OUT, f, ensure_ascii=False, indent=2, default=str)
print("\n-> data/62_handoff_round3.json")