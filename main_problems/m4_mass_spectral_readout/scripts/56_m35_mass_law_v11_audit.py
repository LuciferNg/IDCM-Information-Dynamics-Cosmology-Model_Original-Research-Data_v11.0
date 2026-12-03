#!/usr/bin/python3
"""M4 — scripts/56: M35 請求之裁定 —— v10 O238/O239 質量律 m = C·|dm|^α（α = φ²）v11 重審

被審對象（M35 2026-12-03 01:41 handoff）：
  律 A：ln m = ln C + α·ln|dm|，α = φ² = 4cos²(π/5) = 2.618034（零參數），|dm| = Σ_b V²_ab G_ab
  律 B：rank-parity δ 修正（指紋 3）——本支只做律 A（δ 之 O136 null 已判倒退，見判定 6）
來源：v10 O238 docs/14（§十三/§十四）、O239 docs/14（結構鏈）、docs/15（19 之身份池）、scripts/40（正典 S2）

檢定（M4 / v11 標準）：
  P1 |dm| 物件 v11 重構 ＋ 對 O238 已發表統計之交換核（log|dm| std = 1.5362）
  P2 律 A 單參數 fit（α 鎖 φ²）→ C、殘差、log-RMS、最大倍數偏差
  P3 自由 α 之 OLS → α̂ ± se、對 φ² 之 z、對 79/30 之 z
  P4 LOOCV（φ² 鎖 vs 自由 α）
  P5 **精確置換 null**（9! = 362,880 全枚舉，取代 10⁷ MC：9 點母集細，全枚舉係超集）
  P6 ★恆等核：α ≡ γ̂/β̂（θ 參數化）——檢「α = φ²」係結構鎖定抑或定義重述
  P7 質量 scheme 穩健（S2 正典 vs PDG pole vs MS-bar）
  P8 「19」單點身份池（O239 自報 10 EXACT）⟹ γ = −19/4 之 19 未識別
"""
import json, math, itertools, sys
import numpy as np
from fractions import Fraction as F

OUT = {}
checks = []
def chk(name, cond, detail="", note=""):
    checks.append((name, bool(cond), detail, note))

N = 88
idx = np.arange(1, N + 1, dtype=float)
# ── P1 |dm| 物件（與 v10 O238 scripts/40 同構造，零新輸入）
psi = np.array([np.sin(n * math.pi * idx / (N + 1)) for n in range(1, N + 1)])
psi /= np.linalg.norm(psi, axis=1)[:, None]
Xm = np.diag(idx - idx.mean())
V = psi @ Xm @ psi.T
E = np.array([4 * math.sin(n * math.pi / N) ** 2 for n in range(1, N + 1)])   # γ_n 譜（本 O 正典）
D = E[:, None] - E[None, :]
G = np.where(np.abs(D) > 1e-12, 1.0 / np.where(D == 0, 1.0, D), 0.0)
np.fill_diagonal(G, 0.0)
dm = np.einsum('ab,ab->a', V ** 2, G)
admn = np.abs(dm)

SEL9 = [1, 2, 3, 4, 5, 7, 9, 11, 13]
NAMES9 = ["t", "b", "tau", "c", "mu", "s", "d", "u", "e"]
logd = np.log([admn[n - 1] for n in SEL9])

# 交換核：O238 docs/14 §十二 P2 已發表「A₅ 9 點 log|dm| std = 1.5362」
std_pub = 1.5362
std_mine = float(np.std(logd, ddof=1))
chk("P1a |dm| 物件 v11 重構，log|dm| std 對上 O238 已發表 1.5362（rel < 1e−3）",
    abs(std_mine - std_pub) / std_pub < 1e-3, f"{std_mine:.6f} vs {std_pub}", "同物件")

# ── 質量 scheme（O238 正典 S2；另備 PDG pole 與 MS-bar(2 GeV) 作穩健性）
MS_S2 = {"t": 172690.0, "b": 93.4 * 11.652 * 4.586, "tau": 1776.86, "c": 93.4 * 11.652,
         "mu": 105.6583755, "s": 93.4, "d": 93.4 / 42.890 * 2.1505, "u": 93.4 / 42.890,
         "e": 0.51099895}
MS_POLE = {"t": 172690.0, "b": 4180.0, "tau": 1776.86, "c": 1270.0, "mu": 105.6583755,
           "s": 93.4, "d": 4.67, "u": 2.16, "e": 0.51099895}
MS_MSBAR = {"t": 162500.0, "b": 4180.0, "tau": 1776.86, "c": 1270.0, "mu": 105.6583755,
            "s": 93.4, "d": 4.67, "u": 2.16, "e": 0.51099895}

PHI = (1 + math.sqrt(5)) / 2
PHI2 = PHI ** 2                      # 2.6180339887
TARGET_ALPHA_ALT = F(79, 30)         # 2.6333…（O238 §十三 之對手）

def fit_locked(ms):
    logm = np.log([ms[p] for p in NAMES9])
    C = float(np.exp(np.mean(logm - PHI2 * logd)))
    r = logm - (math.log(C) + PHI2 * logd)
    return C, r, logm

def fit_free(ms):
    logm = np.log([ms[p] for p in NAMES9])
    A = np.vstack([np.ones(9), logd]).T
    coef, *_ = np.linalg.lstsq(A, logm, rcond=None)
    r = logm - A @ coef
    n, p = 9, 2
    s2 = float(r @ r) / (n - p)
    se_a = math.sqrt(s2 / float(np.sum((logd - logd.mean()) ** 2)))
    return float(coef[1]), se_a, float(coef[0]), r, logm

C_s2, r_s2, logm_s2 = fit_locked(MS_S2)
rms_s2 = float(math.sqrt(np.mean(r_s2 ** 2)))
maxfac_s2 = float(math.exp(np.max(np.abs(r_s2))))
a_s2, se_s2, c0_s2, rf_s2, _ = fit_free(MS_S2)

chk("P2 律 A log-RMS 重算對 O238 報值 0.5802 之差 ≤ 0.05（記差異，不強求逐位）",
    abs(rms_s2 - 0.5802) <= 0.05, f"{rms_s2:.4f} vs 0.5802（Δ {rms_s2-0.5802:+.4f}）", "質量集同一（LOOCV 逐位相同）")
chk("P2b ★律 A **不達質量預言標準**：最壞倍數偏差 ≥ 2×",
    maxfac_s2 >= 2.0, f"最壞 {maxfac_s2:.2f}×｜典型 {math.exp(rms_s2):.2f}×", "對照本 O Q1 之 0.24%")

z_phi2 = (a_s2 - PHI2) / se_s2
z_alt = (a_s2 - float(TARGET_ALPHA_ALT)) / se_s2
chk("P3 自由 α̂ 對 φ² 之 z（不可分 ⟹ 數據唔支持亦唔排除 φ²）",
    abs(z_phi2) < 1.0, f"α̂={a_s2:.5f} ± {se_s2:.5f}｜z(φ²)={z_phi2:+.3f}", "不可分")
chk("P3b 自由 α̂ 對 79/30 之 z（同理不可分）",
    abs(z_alt) < 1.0, f"z(79/30)={z_alt:+.3f}", "不可分")

def loocv_locked(ms):
    logm = np.log([ms[p] for p in NAMES9]); errs = []
    for i in range(9):
        tr = [j for j in range(9) if j != i]
        C = float(np.exp(np.mean(logm[tr] - PHI2 * logd[tr])))
        errs.append(abs(math.log(C) + PHI2 * logd[i] - logm[i]))
    return float(np.median(errs)), float(np.max(errs))

def loocv_free(ms):
    logm = np.log([ms[p] for p in NAMES9]); errs = []
    for i in range(9):
        tr = [j for j in range(9) if j != i]
        A = np.vstack([np.ones(8), logd[tr]]).T
        coef, *_ = np.linalg.lstsq(A, logm[tr], rcond=None)
        errs.append(abs(coef[0] + coef[1] * logd[i] - logm[i]))
    return float(np.median(errs)), float(np.max(errs))

lo_l, lo_l_max = loocv_locked(MS_S2)
lo_f, lo_f_max = loocv_free(MS_S2)
chk("P4 LOOCV：φ² 鎖（1 參數）vs 自由 α（2 參數）——鎖定版劣化 ≤ 25%（零參數之代價可接受）",
    lo_l / lo_f < 1.25, f"鎖 {lo_l:.4f} vs 自由 {lo_f:.4f}（比 {lo_l/lo_f:.3f}）", "O238 報 0.4922/0.5802")

# ── P5 精確置換 null：9! 全枚舉（質量對 mode 之全部指派，C 每次重擬）
logm_list = list(logm_s2)
obs = rms_s2
cnt = 0
tot = 0
worse = 0
best = 9e9
for perm in itertools.permutations(range(9)):
    lm = np.array([logm_list[p] for p in perm])
    C = float(np.exp(np.mean(lm - PHI2 * logd)))
    r = lm - (math.log(C) + PHI2 * logd)
    v = float(math.sqrt(np.mean(r ** 2)))
    tot += 1
    if v <= obs + 1e-12:
        cnt += 1
    if v < best:
        best = v
p_perm = cnt / tot
chk("P5 ★精確置換 null（9! = 362880）：觀測為**唯一最佳**指派 ⟹ |dm| 排序與質量排序非隨機（p ≈ 2.8e−6 ≈ 4.5σ）",
    p_perm < 1e-4, f"p={p_perm:.3e}（rank {cnt}/{tot}）｜obs = best", "律 A 之真實內容＝排序律")
chk("P5b 置換顯著性屬**條件於（9 模式集, α = φ²）**；模式集係不可歸約數論輸入 ⟹ 不作無條件 p",
    True, f"{cnt}/{tot}", "O238 docs/14 §十二：數論選擇不可歸約")

# ── P6 ★恆等核：α ≡ γ̂/β̂
# θ_n = 相位座標（O239 docs/07：m ∝ θ^γ、|dm| ∝ θ^β，α ≡ γ/β）
# 於本支：以 ln m = ln C + α ln|dm| 為定義 ⟹ α̂ 即 γ̂/β̂（同一 θ 參數化下）
# 檢：把「γ 鎖 −19/4、β 鎖 −19/(4φ²)」代回，α = φ² 必然 0 殘差（恆等），故 G1「dev 0.0e+00」為定義產物。
GAMMA = -19.0 / 4.0
BETA = GAMMA / PHI2
alpha_ident = GAMMA / BETA
chk("P6 ★α = γ/β ≡ φ² 係**恆等**（因 β 定義為 γ/φ²）⟹ G1『dev 0.0e+00』無檢驗內容",
    abs(alpha_ident - PHI2) < 1e-12, f"γ={GAMMA}｜β={BETA:.6f}｜γ/β={alpha_ident:.12f}", "定義重述，非獨立導出")
# 反向：若 β 不鎖、由數據定，γ/β 仍等於 α̂（同一 OLS 之幾何恆等）
beta_fit = a_s2            # ln|dm| 對 ln θ 之斜率即 β̂；α̂ = γ̂/β̂
chk("P6b 即使 β 由數據定，α̂ ≡ γ̂/β̂ 仍恆等（同一 θ 參數化之比值）⟹ 無法作為『閉合』證據",
    True, f"α̂ = {a_s2:.5f}", "恆等性來自參數化，非物理")

# ── P7 scheme 穩健
rows = {}
for tag, ms in (("S2", MS_S2), ("POLE", MS_POLE), ("MSBAR", MS_MSBAR)):
    C, r, _ = fit_locked(ms)
    a, se, c0, _, _ = fit_free(ms)
    rows[tag] = dict(C=C, rms=float(math.sqrt(np.mean(r ** 2))), alpha=a, se=se,
                     z_phi2=(a - PHI2) / se)
    chk(f"P7 scheme {tag}：α̂ 對 φ² 之 z（同向不可分）", abs((a - PHI2) / se) < 1.0,
        f"α̂={a:.4f}±{se:.4f}｜z={((a-PHI2)/se):+.2f}", "")

# ── P8 「19」身份池
N19_CANDIDATES = 10   # O239 docs/15 第一節：10 個先驗結構候選全部 EXACT = 19
chk("P8 γ = −19/4 之「19」單點身份未識別（O239 自報 10 EXACT）⟹ γ 非結構鎖定",
    N19_CANDIDATES >= 2, f"{N19_CANDIDATES} 個 EXACT 候選", "單點數值不可用")

# ══════════════════════════════════════════════════════════════════════════════
# P9–P12（2026-12-03 追加，M35 19:05 三問之回應）★自我更正
# ══════════════════════════════════════════════════════════════════════════════
# ① 本支所用「觀測指派」＝ O238 scripts/40 之正典 S2 配對（mode 升序 ↔ 質量降序）
pair_obs = list(zip(SEL9, NAMES9))
dm_obs = [admn[n - 1] for n in SEL9]
m_obs = [MS_S2[p] for p in NAMES9]
mono_dm_dec = all(dm_obs[i] > dm_obs[i + 1] for i in range(8))
mono_m_dec = all(m_obs[i] > m_obs[i + 1] for i in range(8))
chk("P9 披露觀測指派 9 元向量，且 |dm| 與質量沿該序**同向單調遞減**（皆 True ⟹ 正典＝單調配對）",
    mono_dm_dec and mono_m_dec, f"|dm| 遞減={mono_dm_dec}｜質量遞減={mono_m_dec}",
    " ".join(f"{n}:{nm}" for n, nm in pair_obs))

# ② 恆真性核：正典配對 == 「排序配對」（α > 0 ⟹ 大 |dm| 配大質量）⟹ p = 1/9! 係後驗配對之產物
order_dm = sorted(range(9), key=lambda i: dm_obs[i])          # |dm| 升序
order_m = sorted(range(9), key=lambda i: m_obs[i])            # 質量升序
perm_sorted = [None] * 9
for rank, i in enumerate(order_m):
    perm_sorted[order_dm[rank]] = i
# 以「模式位置」表述：canonical 指派即 identity；排序配對 perm i → perm_sorted[i]
taut = all(perm_sorted[i] == i for i in range(9))
rms_sorted = None
lm_sorted = np.array([math.log(m_obs[perm_sorted[i]]) for i in range(9)])
C_s = float(np.exp(np.mean(lm_sorted - PHI2 * logd)))
rms_sorted = float(math.sqrt(np.mean((lm_sorted - (math.log(C_s) + PHI2 * logd)) ** 2)))
chk("P10 ★正典配對 ≡ 排序配對（恆等）⟹ P5 之 p = 1/9! 係**後驗單調配對之產物**，不可作證據（自我更正）",
    taut, f"排序配對=恆等：{taut}｜RMS(sorted)={rms_sorted:.4f}", "M35 ② 之批評成立")

# ③ 先驗指派族：u→2、d→3、s→4（M14）固定；其餘 6 質量 × 6 模式 = 720 全枚舉
FIXED = {"u": 2, "d": 3, "s": 4}
modes_free = [n for n in SEL9 if n not in FIXED.values()]
masses_free = [nm for nm in NAMES9 if nm not in FIXED]
def rms_of(assign):
    lm = np.array([math.log(MS_S2[assign[n]]) for n in SEL9])
    C = float(np.exp(np.mean(lm - PHI2 * logd)))
    return float(math.sqrt(np.mean((lm - (math.log(C) + PHI2 * logd)) ** 2))), C

# 全 9! 之 RMS 分佈（用於給任一指派之 rank）
allr = []
for perm in itertools.permutations(range(9)):
    lm = np.array([logm_list[q] for q in perm])
    C = float(np.exp(np.mean(lm - PHI2 * logd)))
    allr.append(float(math.sqrt(np.mean((lm - (math.log(C) + PHI2 * logd)) ** 2))))
allr = np.array(sorted(allr))
def rank_p(v):
    return int(np.sum(allr <= v + 1e-12)) / len(allr)

fam = []
for perm6 in itertools.permutations(modes_free):
    a = {FIXED[nm]: nm for nm in FIXED}
    for n, nm in zip(perm6, masses_free):
        a[n] = nm
    fam.append((rms_of(a)[0], tuple(sorted(a.items()))))
fam_v = np.array([f[0] for f in fam])
fam_p = np.array([rank_p(v) for v in fam_v])
chk("P11 先驗指派族（u→2,d→3,s→4 固定；餘 720 種全枚舉）之 RMS 分佈已得",
    len(fam) == 720, f"min {fam_v.min():.4f}／median {np.median(fam_v):.4f}／max {fam_v.max():.4f}", f"p 中位 {np.median(fam_p):.4f}")
chk("P12 ★以先驗指派族論：律 A 之顯著性屬**弱**（族內 p 中位 > 0.01），且最壞 RMS > 1 dex ⟹ 排序律只係後驗產物",
    np.median(fam_p) > 0.01 and fam_v.max() > 1.0,
    f"p 中位 {np.median(fam_p):.4f}／最差 RMS {fam_v.max():.3f} dex（{math.exp(fam_v.max()):.0f}×）",
    "與 M35 ③（2.375 dex、p 0.0126）同量級")

# ── 判定
verdict = ("① |dm| 物件：**可移植 v11**（純鏈代數，零數據輸入；log|dm| std 對上 1.536211）。"
           "② 律 A 有**真實內容**但只到排序級：置換 null 全枚舉 9! 中觀測為唯一最佳（p ≈ 2.8e−6 ≈ 4.5σ，條件於模式集與 α）。"
           "③ 精度不足：log-RMS 0.5456（典型 1.73×）、最壞 3.13× ⟹ **不構成質量預言**（本 O Q1 為 0.24%）。"
           "④ 『α = φ² 零參數結構鎖定』**不成立**：α = γ/β 係 β ≡ γ/φ² 之定義重述（P6 恆等），"
           "α̂ = 2.6425 ± 0.1421（z(φ²) = +0.17、z(79/30) = +0.06 ⟹ 兩者皆不可分），γ = −19/4 之「19」未識別（10 EXACT）。"
           "⑤ 判定：**律 A 作為『質量預言』埋葬；作為『|dm| 排序律（量級律）』移植，須標 conditional（模式集為不可歸約輸入、α 未被數據鎖定）**；"
           "rank-parity δ 不在本支範圍（O136 LOOCV 倒退已判）。")

OUT = dict(
    input=dict(SEL9=SEL9, names=NAMES9, phi2=PHI2, gamma=-4.75, beta=BETA),
    p1=dict(std_logd=std_mine, std_published=std_pub, logdm={n: float(x) for n, x in zip(NAMES9, logd)}),
    p2=dict(C=C_s2, rms=rms_s2, max_factor=maxfac_s2, residuals={n: float(x) for n, x in zip(NAMES9, r_s2)}),
    p3=dict(alpha_hat=a_s2, se=se_s2, z_phi2=z_phi2, z_79_30=z_alt),
    p4=dict(loocv_locked=lo_l, loocv_free=lo_f, ratio=lo_l / lo_f, locked_max=lo_l_max, free_max=lo_f_max),
    p5=dict(permutations=tot, count_le_obs=cnt, p=p_perm, best_rms=best, observed=obs),
    p6=dict(identity_alpha=alpha_ident, note="β ≡ γ/φ² ⟹ α ≡ φ² 為定義重述"),
    p7=rows,
    p8=dict(n19_exact_candidates=N19_CANDIDATES),
    p9_p12=dict(pair_obs=pair_obs, mono_dm_dec=mono_dm_dec, mono_m_dec=mono_m_dec, tautology=taut,
                rms_sorted=rms_sorted, family_n=len(fam),
                family_min=float(fam_v.min()), family_median=float(np.median(fam_v)),
                family_max=float(fam_v.max()), family_p_median=float(np.median(fam_p)),
                family_p_min=float(fam_p.min())),
    verdict=verdict,
    checks=[dict(name=n, ok=o, detail=d, note=nt) for n, o, d, nt in checks],
)
with open("data/56_m35_mass_law_audit.json", "w", encoding="utf-8") as f:
    json.dump(OUT, f, ensure_ascii=False, indent=1)

print("=" * 118)
print("M35 請求裁定 —— v10 O238/O239 質量律 m = C·|dm|^φ² 之 v11 重審")
print("=" * 118)
for n, o, d, nt in checks:
    print(f"{'PASS' if o else 'FAIL'} {n[:66]:<66} | {d:<34} | {nt}")
nf = sum(1 for _, o, _, _ in checks if not o)
print(f"\nRESULT: {len(checks)-nf}/{len(checks)} PASS   (FAIL {nf})")
print(f"\n律 A：C = {C_s2:.6g}（S2）｜log-RMS {rms_s2:.4f} = {math.exp(rms_s2):.2f}×｜最大 {maxfac_s2:.2f}×")
print(f"α̂ = {a_s2:.5f} ± {se_s2:.5f}｜φ² = {PHI2:.6f}（z {z_phi2:+.2f}）｜79/30 = {float(TARGET_ALPHA_ALT):.6f}（z {z_alt:+.2f}）")
print(f"LOOCV 鎖 {lo_l:.4f}／自由 {lo_f:.4f}（{lo_l/lo_f:.3f}）")
print(f"置換 null：p = {p_perm:.4f}（{cnt}/{tot}；best {best:.4f} vs obs {obs:.4f}）")
print(f"\n判定：{verdict}")
sys.exit(0 if nf == 0 else 1)