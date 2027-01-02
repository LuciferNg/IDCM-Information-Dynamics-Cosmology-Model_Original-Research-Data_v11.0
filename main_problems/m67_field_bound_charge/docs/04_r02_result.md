# M67 R2 結果 — Q3（2D index／flux）× Q4（認領判決）

> 機核：`scripts/04_r02_2d_index.py`（3/3 PASS；PRED 2 HIT / 0 MISS）
>       `scripts/05_r02_corpus_flux_audit.py`（5/5 PASS）
>       `scripts/06_r02_audit_independent.py`（4/4 PASS；不 import 前兩支）
> 預註冊：`docs/03_r02_prereg.md`
> 數據：`data/04_r02_2d_index.json`、`data/05_r02_corpus_flux_audit.json`、`data/06_r02_audit_independent.json`
> 合計：機核 12/12 PASS｜預測 2 HIT / 0 MISS

## §一 判詞

```text
Q3a  2D 晶格 Weyl 算子（Lx=Ly=4／6；D₊ = [Uₓψ₊ − Uₓ*ψ₋] + i[U_yψ₊ − U_y*ψ₋] + mψ）：
     無 flux ⟹ index = 0（C1 均勻／C2 階梯／C3 相位 winding／C4 m=0，全 0）✅（P4 HIT）
     · C4 m=0：ker D₊ = ker D₋ = 4（L=4 自由 2D 之 4 doublers）—— index 仍 0
Q3b  語料審計（v11 main_problems，排除 m67，*.md／*.py）：
     · 「規範動能項」18 檔 18 處；「無規範動能項」字樣 14 行 ⟹ 語料明載【無規範動能項】
     · flux 規範關鍵詞（磁通／gauge flux／A_μ）只 2 檔（m5 docs/09＋scripts/09，引用 v9
       Dirac 式 γ^μ(∇_μ+A_μ) 之字樣），無任何 flux 構型主張
     · instanton／瞬子 6 檔：m10（'t Hooft 抑制估算）／m56（O59 會計）／m57（立題提名）
       —— 無可構造 instanton 場構型
     ⟹ flux 屬【新輸入③】（Z9 申報）；語料無 flux／instanton 結構 ✅（P6 HIT）
Q3c  naive 晶格 flux n=1（seam Uₓ(3,y)=i^y；總 flux = −1）：index = 0
     ⟹ doubling 抵消 AC index（4 doubler 手徵 +,−,−,+ ⟹ n−n−n+n = 0）✅（P4b HIT）
Q4   認領判準 P5：winding k（R1）與 flux n（Q3）皆【自由拓撲整數】；k=1 與 k=2
     皆合法實現（無結構選別）⟹ 無任何結構強制之非零荷對上 colour(3)／charge(⅓, ⅔)／flavour
     ⟹ 判【否定：不可認領】✅（P7 HIT）
```

## §二 數值表（2D，ℚ(i) 精確）

```text
背景                  Lx×Ly   rank D₊  rank D₋  ker(D₊,D₋)  index
C1_uniform (m=½)      4×4     16       16       (0,0)       0
C2_step               4×4     16       16       (0,0)       0
C3_phase_winding      4×4     16       16       (0,0)       0
C4_massless           4×4     12       12       (4,4)       0
C1_uniform            6×6     36       36       (0,0)       0
C4_massless           6×6     32       32       (4,4)       0
F_flux1 (n=1, m=½)    4×4     16       16       (0,0)       0
F_flux1 (n=1, m=0)    4×4     16       16       (0,0)       0
```

- 獨立審計：模 p = 1000003（≡ 3 mod 4）重算全部 rank 一致；seam gate 總 flux = −1.000；
  log 重數 04 = 3/0/2/0、05 = 5/0/0/0；data 自報 = log 重數（4/4 PASS）。

## §三 語料證據（摘要）

```text
M10 docs/04 T2c   「已註冊結構無規範動能項」（O85 勢能 no-go ⟹ Φ ∝ f(L_ring)）⟹ 無動力學 YM
M54 docs/04       「已註冊結構無規範動能項」⋯⋯ 無動力學 YM
M57 docs/53、54   R29 逃生（spectral flow）需規範動能項 —— 本 O 語料無 ⟹ 不成立
m5 docs/09        D = γ^μ(∇_μ + A_μ) + m + ½Δ_chain（引 v9 fermion/11 §3.1/§7.1）—— 只係式樣引用
m10 docs/08       't Hooft instanton 抑制（質子衰變裕度）—— 非構型
```

## §四 邊界

```text
B1  2D 晶格用 naive 最近鄰差分（有 doubler）；flux 之 AC index 在此離散化下被 doubler 抵消
    （未用 overlap／Ginsparg–Wilson 離散化重驗；唔影響判詞 —— 語料本來無 flux）
B2  「無 flux ⟹ index 0」之一般性理由：無 flux 時 D₊ 為可分離之自由算子（homotopy 至常 mass）
B3  flux 屬新輸入③；即使有 flux，index = n 亦係自由整數（同 Z12）
```

## §五 下一步

```text
本 M 四問（Q1–Q4）已判 ⟹ 收口（final_result.md；register close verdict=negative）
```
