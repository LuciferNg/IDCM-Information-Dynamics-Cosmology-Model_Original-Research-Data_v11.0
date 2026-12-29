# M66 R2 — T2 結果：D_A 慣例裁決（D_A = comoving D_M）⟹ 「Etherington 失效」係口徑 artifact

> 跑：`scripts/02_r2_convention.py`｜**RESULT 4/4 PASS**（首跑 3/4，見 §四）｜data `data/02_r2_convention.json`
> 預註冊：`docs/03_r2_prereg.md`｜日期：2026-12-29｜首跑 log：`logs/02_r2_convention_firstrun.txt`

## 一、判詞（T2）

```text
🟡 裁決：v10 O76 之 D_A(ℓ) = comoving 橫向距離 D_M（＝DESI 報告之 D_M），唔係角直徑距離 d_A。
   後果一：同一慣例下 O76 之 D_L = (1+z)·D_A 與 ΛCDM 之 D_L = (1+z)·D_M 【逐字同式】
   後果二：把 d_A ≡ D_M/(1+z) 代回，D_L/d_A = (1+z)² 精確成立（Etherington 成立）
   ⟹ O76「Etherington (1+z)² 失效」及「可證偽預言 D_L/D_A=(1+z)^1 ≠ (1+z)²」
      【撤回作物理預言】，保留作口徑註記（O76 之 D_A 命名）
   ⟹ IDCM vs ΛCDM 之真判別 = D_M(z) 形狀（即 z–ℓ 映射），唔係距離對偶
```

## 二、逐條結果

| 閘 | 內容 | 結果 |
|:--|:--|:--|
| G1 | 6 DESI tracer：pred = (88/π)(421/420)(1−4^{−ℓ})(ℓ+b)，b = 22/Σcos(πn/88) | PASS（χ² = 2.45283；O76 註冊 2.4528） |
| G2 | H2 讀法（D_A = d_A）⟹ pred 乘 (1+z) | PASS（χ² = 70086.7 ≫ 100 ⟹ 排除） |
| G3 | D_L=(1+z)D_M、d_A=D_M/(1+z) ⟹ D_L/d_A=(1+z)² | PASS（Fraction 精確） |
| G4 | O76 D_L=(1+z)D_A 與 ΛCDM D_L=(1+z)D_M 同式 | PASS |

```text
tracer    z      obs D_M/r_d   pred      pull       H2 pred    H2 pull
LRG1      0.510     13.588     13.43    −0.934σ     20.282     40.09σ
LRG2      0.706     17.351     17.48    +0.733σ     29.822     70.46σ
LRG3+ELG  0.934     21.576     21.63    +0.334σ     41.826    133.22σ
ELG2      1.321     27.601     27.59    −0.034σ     64.037    114.58σ
QSO       1.484     30.512     29.78    −0.960σ     73.979     57.19σ
Lya       2.330     38.988     39.03    +0.087σ    129.980    171.37σ
```

## 三、判讀

```text
① 兩因子（能量紅移 × 光子率，R1 T1 之同一 (1+z)）⟹ D_L = (1+z) D_M。此式與 ΛCDM 完全相同
   ⟹ 「D_L/D_A = (1+z)^1」唔係 IDCM 預言，只係因為 O76 把 D_M 叫 D_A。
② 反證 H2：若 O76 之 D_A 真係角直徑 d_A（無膨脹下 = 靜態距離），則 DESI 之 D_M 要係 (1+z)D_A
   ⟹ 6 tracer χ² = 70086.7（> 200σ 級）⟹ DESI 已排除該讀法。
③ 與 R1 相容：R1 G6 之「自洽」實為「與標準同」；R1 判詞「b=1 導出」不受影響。
④ 對 T3 之約束：加速只能由 D_M(z) 形狀（z–ℓ 映射）判，不能由距離對偶判。
```

## 四、首跑 FAIL 歸型（門檻未動）

```text
首跑 3/4：G1 FAIL（χ² = 2.68939 ≠ 2.4528）
歸型：(c) 腳本／常數錯（非結果）—— 我漏咗 v10 O171 之 r_d = πR_world×420/(88×421)
      （R/r_d = (88/π)(421/420)），且 b 用捨入值 1.11911398 而 O76 script 29 用
      b = 22/Σcos(πn/88) 精確式。修 2 處 → 重跑 4/4。
首跑 log 保留：logs/02_r2_convention_firstrun.txt。門檻（±0.05）一字未改。
```

## 五、殘留

```text
AA1  已收（T2 判）：D_A = D_M；口徑 artifact 已立
AA5  O76 之 α = +0.0390 ± 0.0140（2.80σ）在 D_A = D_M 讀法下如何重述 —— 屬 O76 未閉合殘留，
     本 M 只記，不重推（Z1）
AA6  Pantheon+ 之 D_L 用單一 M 擬合（O76 scripts/03:9）；本 M 未重跑（Z1），只引用其 χ² 與 O91 限定
AA2  加速之翻譯層（T3）未判
AA3  大爆炸／ℓ 上界（T4）未判
AA4  v11 自立性（ℓ 流在 v11 無記錄）未判
```
