# M67 R2 預註冊（跑前凍結）— Q3（2D index／flux）＋ Q4（認領判決）

> 凍結時間：2027-01-02 HKT｜撰寫時**未跑** scripts/04–06
> 前提：R1 已判（docs/02_r01_result.md）—— 1D index ≡ 0；Q_GW = wind = k

## §0 範圍

```text
Q3  高維指數：2D（K_chain ⊗ K_tree）Dirac ＋ flux：
    (a) 無 flux ⟹ index 0？（晶格精確核）
    (b) IDCM 語料有無 flux / instanton / 規範動能項？（全樹掃描）
Q4  若 Q1–Q3 任一非零：其量子數可否對上 colour(3) ／ charge(⅓, ⅔) ／ flavour？
    判準 P5（docs/01）：需【結構強制】，非自由拓撲整數、非手選
```

## §1 設定（零新常數）

```text
2D 晶格：Lx × Ly 環面（主：Lx = Ly = 4 ⟹ N = 16；副：Lx = Ly = 6 ⟹ N = 36）
2D Weyl 算子（單分量場 ψ(x,y)）：
  (D₊ψ)(x,y) = [Uₓ(x,y)ψ(x+1,y) − Uₓ*(x−1,y)ψ(x−1,y)]
              + i[U_y(x,y)ψ(x,y+1) − U_y*(x,y−1)ψ(x,y−1)] + m(x,y)·ψ(x,y)
  D₋ := D₊† ；index := dim ker D₊ − dim ker D₋（ℚ(i) 精確 rank）
flux：Uₓ(L−1, y) = e^{2πi n y / Ly}（seam gauge；Ly = 4 ⟹ e^{iπ/2} = i ∈ ℚ(i)）
      n = 0 ⟹ 無 flux；n = 1 ⟹ 總 flux = −2π（一格 flux 量子）

無 flux 背景（C1–C4，Lx=Ly=4）：
  C1 均勻 m = ½ ｜ C2 階梯：m = ½（x < 2）／−½（x ≥ 2）
  C3 相位 winding：m = ½·i^{x} ｜ C4 m = 0（自由）
新輸入申報（Z9）：③ flux（僅 P4b 之測試用；語料無此項）
```

## §2 盲預言（跑前凍結）

```text
P4   2D Dirac 無 flux ⟹ index = 0（C1–C4 全；與 docs/01 P4 同）
P4b  naive 最近鄰晶格之 flux n=1 構型 ⟹ index = 0（fermion doubling：
     2D naive 有 4 doubler（手徵 +,−,−,+），其 AC index 貢獻 n−n−n+n = 0）
P6   語料掃描：v11 main_problems 內「規範動能項＝無」「無 flux 場」「無 instanton 構型」
     ⟹ flux 屬【新輸入③】，非語料結構
P7   Q4 認領判決：winding k（R1）與 flux n（Q3）皆【自由拓撲整數】⟹
     無任何結構強制之非零荷對上 colour(3)／charge(⅓, ⅔)／flavour ⟹ 判 negative
```

## §3 判死線

```text
D1  若無 flux 之 2D index ≠ 0 ⟹ 推翻 P4（原樣保留）
D2  若 flux n=1 之 naive 晶格 index ≠ 0 ⟹ P4b MISS（doubling 論證要改）
D3  若語料掃到 flux／instanton 結構 ⟹ P6 MISS（並改判 Q3 之地位）
```

## §4 禁區

```text
承 Z1–Z9 ＋ Z10–Z11（docs/01 §五）
Z12 禁以「flux 存在時 index = n」認領 colour 3（n 係自由整數 ⟹ 非結構強制）
```
