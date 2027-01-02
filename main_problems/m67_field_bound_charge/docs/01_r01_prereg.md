# M67 R1 預註冊（跑前凍結）— 場束縛三路：Jackiw–Rebbi 零模 ／ Goldstone–Wilczek 荷 ／ 高維指數

> 凍結時間：2027-01-02 HKT｜撰寫時**未跑**任何腳本
> 接手 session：thread 164822（row id 20270102_092034_f6308a6e）
> 依據：`SESSION_START.md` §0｜`01_problem_record.md` §三 K1–K10、§四 Q1–Q4、§五 P1–P4／D1–D2、§六 Z1–Z9

## §0 本輪範圍（Q1–Q4 之操作定義）

```text
Q1  88-site 環 C_88 ＋ 新輸入①（fermion↔凝聚相 Yukawa：空間依賴複 mass M = diag(m_j)）：
    手徵 Dirac 之零模（Jackiw–Rebbi）存在否？零模數、chirality 分佈、與 kink／antikink 之關係
Q2  Goldstone–Wilczek 分數費米荷 Q = Δθ ÷ 2π：
    (a) 週期環 winding k（Δθ = 2πk）⟹ Q = k（整數）
    (b) 開放鏈單 kink（Δθ = π）⟹ Q = ½（對照，非 IDCM 週期環）
Q3  2D（K_chain ⊗ K_tree）Dirac ＋ flux：無 flux ⟹ index 0？IDCM 語料有無 flux／instanton 結構？
    （flux = 新輸入③；2D 矩陣於 R2 預註冊 docs/03 凍結；本輪只凍結其判準 P4）
Q4  若 Q1–Q3 任一非零：其量子數可否對上 colour(3) ／ charge(⅓, ⅔) ／ flavour？
    （判準：結構強制＋對上已有數字；禁事後凑 —— 見 §三 P5）
```

## §一 設定（零新常數；新輸入逐項申報 Z9）

```text
C_88：站 j = 0..87 mod 88；S = 循環移位（(Sψ)_j = ψ_{j+1}）
     （同 M57 R29 docs/53 之 S[j, j+1 mod 88] = 1）
新輸入①（申報）：Yukawa 型空間依賴複 mass  M = diag(m_j)，m_j ∈ ℂ
新輸入②（申報）：空間依賴背景 —— kink／antikink／winding 相 θ_j（m_j = |m|·e^{iθ_j}）
新輸入③（申報）：flux（Q3 專用；若語料無 flux／規範動能項則不引入 ⟹ P4 之「無 flux」為前提）

★★ 手徵 Dirac（兩分量，Weyl 形）：
    D₊ := (S − I) + M           （88×88）
    D₋ := D₊† = (S⁻¹ − I) + M†
    D  := [[0, D₊], [D₋, 0]]    （176×176，手徵分級 diag(+I, −I)）
    index := dim ker D₊ − dim ker D₋

註 A（與 R29 之關係）：R29 用之 D = S − S⁻¹ 係【單分量＋bipartite 分級 Γ = diag((−1)^j)】；
   本輪係【兩分量手徵 Dirac ＋ mass 項】；二者皆為 C_88 上之合法晶格 Dirac 算子。
   本輪不改 R29 判詞，只在加 mass（新輸入①）之後重問同一問題。
註 B（離散化）：只用最近鄰前向差分（無 Wilson 項）；m = 0 時 D₊ = S − I 之自由色散
   為 λ(p) = e^{ip} − 1（p = 2πn ÷ 88）。
註 C（精確算術）：全部 rank／nullity 以 ℚ(i)（或 ℤ[i] 縮放後 Fraction）精確計，
   禁浮點判零；浮點只允許作譜之獨立覆核。
註 D（晶格 winding 定義）：wind := (1 ÷ 2π) Σ_j Δθ_j，Δθ_j = arg(m_{j+1} ÷ m_j) ∈ (−π, π)，
   m_88 ≡ m_0（週期）；開放鏈：wind := (θ_end − θ_start) ÷ 2π。
```

## §二 四個背景（B1–B4）與盲預言

```text
B1 均勻 mass：m_j = m（m ∈ ℚ，m ≠ 0）                        ⟹ P1a index = 0（無 winding）
B2 kink–antikink 對（週期環）：m_j = +m（j < 44）、−m（j ≥ 44）⟹ P1 index = 0；
   且零模成對：dim ker D₊ = dim ker D₋ = 1（一 chirality＋ 一 chirality−）
B3 winding k（週期環）：θ_j 總繞數 = k（四板構造：+m, +im, −m, −im 各 22 站 = k＝1；
   八板 = k＝2）⟹ P2 index = k（整數，k ≥ 1）
B4 開放鏈單 kink：m_j = +m（j < 44）、−m（j ≥ 44）[free BC] ⟹ P3 index = +1，
   Goldstone–Wilczek Q = Δθ ÷ 2π = ½（只作對照 —— IDCM 係週期環）
```

## §三 判準（P1–P4；跑前凍結）

```text
P1  週期環＋實 kink–antikink 對（B2）⟹ net index = 0；零模 = 一對相反 chirality
P2  週期環＋winding k（B3）⟹ Q = k = index（整數；Goldstone–Wilczek）
P3  開放鏈單 kink（B4）⟹ index = +1、Q = ½（對照）
P4  2D Dirac 無 flux ⟹ index = 0（Q3；矩陣於 R2 預註冊凍結）
P5  Q4 認領判準：任何對上 colour(3)／charge(⅓, ⅔) 之量必須【結構強制】——
    即其值由 IDCM 已有結構唯一決定（非自由拓撲整數、非手選 k）⟹ 否則只可判「需新輸入」
```

## §四 判死線

```text
D1  若 P2 得 Q = ½（分數）⟹ 需解釋與週期性之衝突（記 FAIL，原樣保留）
D2  任何 gate FAIL ⟹ 原樣保留，不得修改判準
D3  若 index ≠ wind（晶格偽零模／doubler）⟹ 報 FAIL 並記錄 m 敏感度；
    m 掃描（|m| = ⅛, ¼, ½, 1）作為穩定性控制，非調參
K1  若 B1 出現非平凡零模 ⟹ D₊ 之零模唔係拓撲（lattice artifact）⟹ 收窄 |m| 範圍重報
K2  若 B3 之 index ≠ k ⟹ 「index = winding」之晶格實現 FAIL（原樣保留）
K3  若 B2 之零模數 ≠ 2 ⟹ Jackiw–Rebbi 之晶格實現 FAIL
```

## §五 禁區（承 01_problem_record §六 Z1–Z9）

```text
Z1–Z9 全部承繼；本輪補：
Z10 禁手選 k 令 index = 3（Q4 認領禁事後凑）
Z11 禁把新輸入①／②／③ 當已導出（申報＝承認係輸入）
```

## §六 交付（本輪）

```text
scripts/01_r01_fermion_zero_modes.py    主判據（B1–B4 精確 rank／nullity；PASS/FAIL 打印）
scripts/02_r01_branch_ledger.py         賬／分支分類（零模 chirality、wind、m 掃描）
scripts/03_r01_audit_independent.py     獨立審計（不 import 主脚本；換算法重算）
data/01_*, logs/01_*, docs/02_r01_result.md
```

## §七 勘誤（前置；寫於任何腳本執行之前）

```text
E1 算子離散化
  原（§一）：D₊ = (S − I) + M（單邊前向差分）
  診斷（跑前邏輯檢查）：單邊差分在開放鏈上係上三角矩陣 ⟹ det = ∏(m_j − 1) ≠ 0 ⟹ 恆無零模
        （與 P3 不相容）；亦唔係 R29 用嘅對稱差分族（R29：D = S − S⁻¹）
  更正：D₊ = (S − S⁻¹) + M（中心差分）；D₋ = D₊† = (S⁻¹ − S) + M†
  方向：範疇／定義層更正（原定義令 P1 零模句與 P3 均不可滿足）

E2 P2 之量混淆（Q_GW 與 index）
  原 P2：Q = k = index
  診斷：Goldstone–Wilczek 荷 Q_GW := Δθ ÷ 2π 係背景之拓撲量；Dirac index := dim ker D₊ − dim ker D₋
        係算子量。二者不同。週期環上 index 為 homotopy 不變量（m_j 全部非零時連通至常 mass ⟹ 0）
  更正：P2a  Q_GW := Δθ ÷ 2π = wind = k（整數；判準＝算得 wind = k）
        P2b  index（週期環）= 0【結構預言 S1；前提「沿 homotopy 路徑 det D₊ ≠ 0」以腳本核】
  方向：分離兩個量；原句若照跑必 FAIL

E3 P3 符號（kink 方向）
  原 P3：B4 index = +1
  診斷：B4 係 +m（j<44）→ −m（j≥44）＝下降 kink；以 D₊ = ∂ + m 之約定，
        下降 kink 之零模落喺 D₋（ker D₋ = 1、ker D₊ = 0）⟹ index = −1（上升 kink 才 +1）
  更正：P3：index = −1（上升 kink = +1）；Q_GW = ½ 不變
  方向：符號更正（|index| = 1 之判準不變）

E4 註
  P1 之「零模 = 一對相反 chirality」維持；若尖壁晶格得 0 而唔係 1 對，
  記 FAIL ＋ 診斷「連續 JR 零模在 naive 最近鄰晶格非精確（指數小近零模）」
```
