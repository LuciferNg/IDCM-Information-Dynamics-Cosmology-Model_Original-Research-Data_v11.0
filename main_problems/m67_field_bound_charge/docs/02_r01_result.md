# M67 R1 結果 — 場束縛三路（第一輪）：晶格手徵 Dirac ＋ 空間依賴 Yukawa mass

> 機核：`scripts/01_r01_fermion_zero_modes.py`（5/5 PASS；PRED 8 HIT / 2 MISS）
>       `scripts/02_r01_branch_ledger.py`（6/6 PASS）
>       `scripts/03_r01_audit_independent.py`（5/5 PASS；不 import 前兩支）
> 預註冊：`docs/01_r01_prereg.md`（含 §七 勘誤 前置 E1–E4，寫於任何腳本執行之前）
> 數據：`data/01_r01_fermion_zero_modes.json`、`data/02_r01_branch_ledger.json`、`data/03_r01_audit_independent.json`
> 日誌：`logs/01_*.txt`、`logs/02_*.txt`、`logs/03_*.txt`
> 合計：機核 16/16 PASS｜預測 8 HIT / 2 MISS

## §0 先報 MISS（2 條；原文措辭唔改）

```text
MISS-1  P1-零模句（docs/01 §三 P1 後句／§七 E4）：
        「B2 kink–antikink（週期環，+m 44 站 → −m 44 站）⟹ ker D₊ = ker D₋ = 1（一對相反 chirality）」
        實測：ker D₊ = ker D₋ = 0（index = 0，兩者相等）。
MISS-2  P3b（docs/01 §七 E3 更正後）：
        「B4 開放鏈單 kink ⟹ index = −1」
        實測：index = 0（ker D₊ = ker D₋ = 0）。
```

機制（同一因）：**naive 最近鄰晶格（中心差分、無 Wilson 項）之連續 Jackiw–Rebbi 零模唔係精確零**。
- 尖壁（一格跳變）下，D₊ = (S − S⁻¹) + M 之零模條件 = 遞推 (ψ_{j+1} − ψ_{j−1}) + m_j ψ_j = 0，
  壁兩側衰減根之匹配條件只對 m = 0 成立 ⟹ 精確無零模（rank = 88 精確）。
- 平滑壁（B6，`m_j = ½ tanh((j−22)/w)`，w = 1..6）出現**指數小近零模**：
  min sv = 3.085e−05（w=1）→ 9.487e−05（w=6）；**非精確零**（> 0）。
- **精確零模只在對稱保護時出現**（B5）：`m_{−j} = −m_j`（反射反對稱）⟹ `R D₊ R = −D₊`（R：j ↦ −j）；
  dim(even) = 45、dim(odd) = 43 ⟹ ker D₊ ≥ 2；精確 rank = 86 ⟹ **ker D₊ = ker D₋ = 2**
  （m_k = ½；數值 min sv = 5.892e−17 一致）。

## §1 HIT（8 條）

```text
P1a   B1 均勻 mass（週期）index = 0          ✅（ker (0,0)）
P1a′  B1 無零模（ker D₊ = ker D₋ = 0）        ✅
P1    B2 kink–antikink（週期）net index = 0   ✅
P2a   B3 winding 1：wind = 1                  ✅
P2b   B3 winding 1：index = 0（S1）           ✅
P2a′  B3b winding 2：wind = 2                 ✅
P2b′  B3b winding 2：index = 0                ✅
P3a   B4 開放鏈單 kink：Q_GW = wind = ½       ✅（±π 約定；見 §三）
```

## §2 判詞（R1）

```text
Q1【Jackiw–Rebbi 零模】C_88、兩分量手徵 Dirac D₊ = (S − S⁻¹) + M、D₋ = D₊†：
  (a) index := dim ker D₊ − dim ker D₋ ≡ 0（B1/B2/B3/B3b 全 0；m 掃描 ⅛,¼,½,1 全 0）
  (b) 精確零模：一般無（尖壁 ker = 0）；對稱保護下有（B5：ker = (2,2)，對稱強制）
  (c) chirality 分佈：恒對稱（dim ker D₊ = dim ker D₋，五背景全成立）
  (d) 平滑壁：指數小近零模（B6 min sv 3.1e−05…9.5e−05），非精確零
  ⟹ 零模存在與否由【壁之對稱性】定，唔係由 winding 定；index 無荷可讀
Q2【Goldstone–Wilczek 荷】Q_GW := Δθ ÷ 2π：
  (a) 週期環 winding k：Q_GW = wind = k（整數；B3 = 1、B3b = 2）✅
  (b) 開放鏈單 kink：Q_GW = ½（B4）✅（符號由複路徑決定：±π 病態）
  (c) 實符號翻轉（B2：+m → −m）之 Δθ = ±π 係【病態】：winding 未定義（約定 +π ⟹ 1）
  ⟹ Q_GW 係背景之拓撲量；k 係自由整數（新輸入），非結構強制
Q3  2D index：本輪未做（R2，docs/03 預註冊）
Q4  認領判準 P5：winding k 係自由整數 ⟹ 唔算結構強制；待 Q3 完成一併落判
```

## §3 精確數值表（主判據 m = ½）

```text
背景                 rank D₊  rank D₋  ker(D₊,D₋)  index  wind
B1_uniform            88       88       (0,0)       0      0
B2_kink_antikink      88       88       (0,0)       0      1（±π 病態）
B3_winding1           88       88       (0,0)       0      1
B3b_winding2          88       88       (0,0)       0      2
B4_open_kink          88       88       (0,0)       0      ½（±π 病態）
B5_reflect_odd        86       86       (2,2)       0      n/a（實 mass，零點）
```

- 精確算術：ℚ(i)（Fraction 對）；獨立審計用模 p = 1000003（≡ 3 mod 4）域重算，六背景全一致。
- m 掃描（⅛, ¼, ½, 1）：B1/B2/B3/B4 之 index 全 0（穩定）。
- 審計換算法：模 p 秩、逐元素 R D₊ R = −D₊ 恆等、atan2 獨立 wind、log 重數（16/16 PASS）。

## §4 邊界

```text
B1  只用最近鄰中心差分（無 Wilson 項）；Wilson 項會改零模結構（未測）
B2  B3/B3b 之 winding 用四板／八板（ℚ(i) 精確）；未測非均勻相位分佈
B3  B2／B4 之 winding 係 ±π 病態（實符號翻轉）；符號約定寫明 +π
B4  全部係有限矩陣；無觀測量、無動力學（時間依賴 spectral flow 屬 sphaleron，
    已由 M10 docs/08 判 gap-driven）
B5  B5 之精確零模係對稱強制（非拓撲）；不得當「荷」用
```

## §5 下一步（R2）

```text
docs/03_r02_prereg.md：Q3（2D K_chain ⊗ K_tree Dirac；無 flux ⟹ index 0；詞料 flux 審計）
                        ＋ Q4（winding k 之自由整數 vs 結構強制之判定）
```
