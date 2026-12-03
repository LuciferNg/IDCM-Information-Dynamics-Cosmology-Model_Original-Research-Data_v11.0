# M32 docs/113 — CU6e 凍結：G 之【下尾】而非中位（機制定位）

## 一、三個探針之結果（皆已跑）

```
CU6 （逐 n，scripts/81）：r_n = δ_γ/median δ_rand ≈ 1.05；frac(δ_γ>q95) = 0.000
CU6b（範圍修正 null，scripts/82）：obs 百分位仍 1.000（132/144/240）⟹ 超額非範圍 artifact
CU6c（聯合迴避，scripts/83）：M_obs 0.005–0.185 ＜ null 中位之 0.3–8.2 倍 ⟹ 無聯合迴避
CU6d（scripts/84）：obs δ_min 與 bracket 重算逐位一致（比 1.000000，五鏈）⟹ obs 無誤
```

## 二、推論：效應在 G 之【下尾】

```
δ_min = min over n of (G_n/2)·U_n
隨機抽樣可在【任一 n】落入極小間隙（G 之下尾），γ 則否 ⟹ δ_min 之差由 G 之下尾主宰
CU5 只比 G 之中位數（無差異）；CU6 只比逐 n 中位（無差異）⟹ 兩者都測唔到下尾
```

## 三、設計（零自由參數）

```
鏈：m ∈ {60, 88}（對照）、{132, 144, 240}（顯著）
逐 m、逐 n：γ 之 G_γ(n)；200 個隨機目標之 G（同 n 自身值域）
  minG_γ    = min over n 之 G_γ(n)
  minG_rand = 每次重抽 j 之 min over n 之 G_j(n) ⟹ {minG_rand^(j)}（200 個）
  比較 minG_γ 與 {minG_rand} 之 2.5／50／97.5 百分位
```

## 四、凍結預言

```
P1（下尾）minG_γ ＞ {minG_rand} 之 97.5 百分位（三顯著鏈）
P2（對照）m=60、88 之 minG_γ 落於 {minG_rand} 之 95% 帶內
P3（定量）log(minG_γ / median minG_rand) 與 log(obs/null 中位) 之 Spearman ≥ 0.80（5 鏈）
```

## 五、判準（機器）

```
M1 每鏈 n_max ≥ 28
M2 每 n 抽樣 200（seed 20261210）
```

## 六、判讀（先寫死）

```
P1+P3 中 ⟹ 20× 超額之機制 = 【γ 避開最小間隙】（G 之下尾），而中位相同
        ⟹ L57 之正確形式：非中位稀疏，而係下尾保護（min-statistic protection）
P1 否 ⟹ 下尾亦無差異 ⟹ 須查 U 與 G 之聯合（例如 γ 之 U 分佈與隨機不同）
```