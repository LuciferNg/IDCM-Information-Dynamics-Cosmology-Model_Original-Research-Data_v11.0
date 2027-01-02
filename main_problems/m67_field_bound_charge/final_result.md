# M67 — 寄生在場：缺陷束縛費米零模／分數費米荷／高維指數（荷／味之「場束縛」來源）

## 狀態

🔴 **`verdict = negative`**（`state = closed`）｜version v11.0｜四件套同步 2027-01-02
判：荷／味**不可**由「寄生在場」三路（JR 零模／GW 分數費米荷／高維指數）導出 —— 全部需新輸入，且無結構強制之非零量子數。

## 結論（一句）

1D 晶格手徵 Dirac（C_88 ＋ 空間依賴 Yukawa mass）之 index ≡ 0、精確零模只由對稱保護（成對、chirality 對稱）；Q_GW = winding k 係自由拓撲整數；2D 無 flux index = 0、語料無 flux／instanton；⟹ 無任何可認領之 colour／charge／flavour。

## 現行結果

| 判 | 內容 |
|:--:|:--|
| 🔴 | **Q1 JR 零模**：D₊ = (S − S⁻¹) + M、D₋ = D₊†：index ≡ 0（B1 均勻／B2 kink–antikink／B3 winding1／B3b winding2；m 掃描 ⅛,¼,½,1 全 0）。精確零模一般無（尖壁 ker=(0,0)）；**對稱保護下有**（B5 m_{−j}=−m_j ⟹ R D₊ R = −D₊ ⟹ ker=(2,2)，dim even 45 vs odd 43）；平滑壁（B6）指數小近零模（min sv 3.1e−05…9.5e−05）非精確零 |
| 🔴 | **Q2 GW 荷**：Q_GW := Δθ ÷ 2π = wind：週期環 winding k（B3=1、B3b=2）整數 ✅；開放鏈單 kink ½（B4，±π 約定）✅；B2 實符號翻轉 Δθ=±π 病態（winding 未定義）⟹ 荷係【自由拓撲整數】，非結構強制 |
| 🔴 | **Q3 高維指數**：2D 晶格 Weyl 無 flux ⟹ index = 0（C1–C4，L=4、6；ℚ(i) 精確）；語料無 flux／instanton（「規範動能項」18 檔 18 處、含「無規範動能項」14 行；flux 關鍵詞只 2 檔引用 v9 式 γ^μ(∇_μ+A_μ)；instanton 6 檔全屬 't Hooft 抑制／O59 會計／立題提名）；naive 晶格 flux n=1 亦 index 0（doubling 抵消 AC index）⟹ flux = 新輸入③ |
| 🔴 | **Q4 認領判決**：winding k 與 flux n 皆自由拓撲整數（k=1、2 皆合法實現，無結構選別）⟹ 無結構強制之非零荷對上 colour(3)／charge(⅓, ⅔)／flavour ⟹ 不可認領 |
| 🟡 | **新輸入帳（Z9）**：① fermion↔凝聚相 Yukawa（空間依賴 mass）② kink／winding 背景 ③ flux —— 三項全屬新輸入，均非語料既有結構 |

## 關鍵式（只列最終式）

```text
1D 手徵 Dirac   D₊ = (S − S⁻¹) + M，D₋ = D₊† = (S⁻¹ − S) + M†；index := dim ker D₊ − dim ker D₋
  B1 均勻 m=½：rank 88/88 ⟹ ker (0,0)，index 0
  B2 kink–antikink（+m 44 站 → −m 44 站）：ker (0,0)，index 0
  B3 winding 1（四板 m·i^{j÷22}）：wind 1、index 0
  B3b winding 2（八板 m·i^{j÷11}）：wind 2、index 0
  B4 開放鏈單 kink：wind ½、index 0
  B5 對稱保護 m_{−j} = −m_j：R D₊ R = −D₊ ⟹ ker = (2,2)（精確，rank 86/86）
  B6 平滑壁 m_j = ½tanh((j−22)/w)：min sv 3.085e−05（w=1）→ 9.487e−05（w=6），非零
Q_GW            := Δθ ÷ 2π = wind（週期環整數 k；開放鏈 ½）
2D Weyl 算子    (D₊ψ)(x,y) = [Uₓ(x,y)ψ(x+1,y) − Uₓ*(x−1,y)ψ(x−1,y)]
                            + i[U_y(x,y)ψ(x,y+1) − U_y*(x,y−1)ψ(x,y−1)] + m ψ
  無 flux（C1–C4，L=4）：index 0（C4 m=0：ker=(4,4) doublers）
  無 flux（L=6）：index 0；flux n=1（seam Uₓ(3,y)=i^y，總 flux −1）：index 0（doubling）
認領判準 P5     需結構強制（非自由拓撲整數、非手選 k）⟹ 不成立
```

## 依賴

`M57`（R29 docs/53、54：C_88 自由手徵 Dirac index ≡ 0；docs/56：立題＋語料 handoff）｜`M65` R1／R17／R22（Schur ℤ₂ 荷 = 永久輸入）｜`M10` docs/04 §二 H1／§四（譜函數 no-go；無規範動能項）｜`M58` final_result（疇壁 43.4×；π₁=0）｜`M35` docs/21（三層歸屬）｜`M14` docs/19（單標籤定理）｜`v10` O265（kink 純 scalar）。全部唯讀引用。

## 審計

```text
R1  機核 16/16（scripts 01 = 5、02 = 6、03 = 5 獨立審計）；預測 8 HIT / 2 MISS
R2  機核 12/12（scripts 04 = 3、05 = 5、06 = 4 獨立審計）；預測 2 HIT / 0 MISS
合計 機核 28/28 PASS｜預測 10 HIT / 2 MISS（MISS = P1-零模句、P3b；機制 = naive 晶格無精確 JR 零模）
獨立審計換算法：ℚ(i) Fraction ↔ 模 p = 1000003 域（≡ 3 mod 4）、atan2 獨立 wind、log 重數 ← data 對賬
```

## 保留開放（雙字母碼）

| 碼 | 內容 | 級 | 承接 |
|:-:|:--|:--:|:--|
| `FB1` | naive 最近鄰晶格之精確 JR 零模需對稱保護（B5）；overlap／Ginsparg–Wilson 離散化未試（唔影響判詞：index 恒 0） | 🟡 | 未定 |
| `FB2` | flux 之 AC index 在 naive 晶格被 4 doubler 抵消（實測 index 0）；正確離散化下 index = n 之驗證未做（語料無 flux ⟹ 唔影響判詞） | 🟡 | 未定 |
| `FB3` | M57 → M65／M52／M58 三條語料 handoff 未回（非本 M 域；本 M 已自行掃語料） | 🟡 | 上游 |
| `FB4` | Q4 之「味（flavour）」細分未做（味 = 階 2 有向價對，非荷；Q4 判準已判無場束縛荷可認領） | 🟡 | — |

## 禁區（本 M 已判死，禁重推）

1. 以 winding k 或 flux n 認領 colour(3)／charge(⅓, ⅔)（自由拓撲整數，非結構強制）
2. 以 B5 之對稱保護零模當「荷」（成對、chirality 對稱、index 0）
3. 把新輸入 ①Yukawa ②kink／winding 背景 ③flux 當已導出
4. 以 flux／instanton 作語料既有結構（語料無規範動能項、無 flux 構型）
5. 以 naive 晶格之尖壁零模數（0）覆蓋連續 JR 定理（近零模係離散化效應）

## 邊界

- 本判只否證「寄生在場」三路作為荷／味之來源；**唔否證 IDCM**，亦不改 M57 R29 之 no-go。
- 1D 用 ℚ(i) 精確；2D 用小晶格（4×4、6×6）精確；B6 平滑壁族用浮點（標明 INFO）。
- 對上游（M57／M65／M52／M58）零寫入；所有回執經 `problem_register`。
