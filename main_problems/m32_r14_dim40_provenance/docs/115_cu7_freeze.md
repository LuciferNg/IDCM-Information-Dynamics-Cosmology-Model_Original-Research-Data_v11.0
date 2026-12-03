# M32 docs/115 — CU7 凍結：L214 殘留之分解 —— 細間隙之【密度】而非單一最小值

## 一、觀察（CU6e 之後）

```
δ_min = min over n of (G_n/2)·U_n
obs/null 中位 = 20–22×（132/144/240）；但 min G(γ)/null min G 中位 = 4.3–4.7×
⟹ 殘留 4–5 倍須由【U 之有效值】解釋：
   null 之 min 可在多個小 G 之 n 中「揀」到細 U（U_eff ≈ 1/k，k = 落入小 G 尾之 n 數）
   obs 之 G 為固定，其 argmin 之 U 為單次抽樣（中位 0.5）
```

## 二、可檢驗推論

```
H1（密度）γ 不單止避開【最小】間隙，亦令【細間隙之 count】大減
  ⟹ #{n : G_γ(n) < t · median G} 遠少於隨機
H2（分解）ρ ≈ (min G 比) × (U_eff 比)，其中 U_eff = 2δ_min / min G
```

## 三、設計（零自由參數）

```
鏈：m ∈ {60, 88}（對照）、{132, 144, 240}（顯著）
逐 m、逐 n：G_γ(n)；200 個隨機目標之 G（該 n 自身值域）
量：
  med_G          = median over n of G_γ(n)（作為標度）
  cnt_obs(t)     = #{n : G_γ(n) < t·med_G}
  cnt_null(t)    = 每重抽 j 之 #{n : G_j(n) < t·med_G}（同標度）⟹ 200 個
  minG_obs/null、δ_min_obs/null
  U_eff          = 2·δ_min / minG
```

## 四、凍結預言

```
P1（密度）三顯著鏈：t = 0.10 時 cnt_obs ≤ 1 且 cnt_null 中位 ≥ 3
P2（分解）U_eff_obs / U_eff_null 中位 ∈ [3, 12]（解釋殘留 4–5 倍）
P3（對照）m=60、88：cnt_obs 落於 {cnt_null} 之 2.5–97.5 百分位內
P4（一致）ρ_obs/(minG 比) 與 (U_eff 比) 之相對差 ≤ 50%（三顯著鏈）
```

## 五、判準（機器）

```
M1 每鏈 n_max ≥ 28
M2 每 n 抽樣 200（seed 20261211）
```

## 六、判讀（先寫死）

```
P1+P2 中 ⟹ L214 分解完成：20× = 4.5×（最小間隙）× 4.5×（細間隙密度 ⇒ U_eff）
P1 否 ⟹ 密度無差異 ⟹ 殘留須另找（記錄）
```