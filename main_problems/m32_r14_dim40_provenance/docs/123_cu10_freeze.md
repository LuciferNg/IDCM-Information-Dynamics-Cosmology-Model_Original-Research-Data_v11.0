# M32 docs/123 — CU10 凍結：3/8 之結構 —— reach 天花 1/2 與 rate = μ/(1+μ)

> 對象：`docs/26 §三／§六`（L28、MX11 殘留：「合併率為何集中 0.33–0.38」）
> 新工具：定理 B（`docs/122`，max(E_n) ≤ n）

## 一、推導（零自由參數）

```
定義：σ(n) = |S| − n；reach = #{n : σ(n) ≤ max(E_n)}
      rate  = reach / |S|

① 定理 B（max(E_n) ≤ n）＋ reach 之條件 σ(n) ≤ max(E_n)
   ⟹ |S| − n ≤ n ⟹ n ≥ |S|/2
   ⟹ reach ⊆ {n : n ≥ ⌈|S|/2⌉} ⟹ **rate ≤ 1/2**（天花）

② 設 max(E_n) ≈ μ·n（CU8：μ = median max(E_n)/n）
   ⟹ 邊界 |S| − n = μ n ⟹ n* = |S|/(1+μ)
   ⟹ rate ≈ 1 − 1/(1+μ) = **μ/(1+μ)**

③ μ = 2/3 ⟹ rate ≈ (2/3)/(5/3) = **2/5 = 0.400**
   而 CU8 實測 μ ∈ [0.6667, 0.680] ⟹ rate ∈ [0.400, 0.404]
   觀測（docs/26）：0.364（88）、0.450（120）、0.378（180）、0.375（240）
```

## 二、量（全部可由既有數據算出，無需重算 δ）

```
x_n = max(E_n)/n（data/88_cu8_max_mode.json，四鏈）
reach_pred(n) = 1[ |S| − n ≤ x_n · n ]
rate_obs      = #{n : reach_pred} / |S|
μ_med, μ_mean = median / mean of x_n
pred_med      = μ_med/(1+μ_med)｜pred_mean = μ_mean/(1+μ_mean)
docs/26 記錄之 merges：88→16、120→27、180→34、240→45（merge rate = merges/|S|）
```

## 三、凍結預言

```
P1 |rate_obs − pred_med| ≤ 0.05（四鏈）
P2 rate_obs ≤ 0.50（定理 B 之推論；四鏈）
P3 pred_med 對 rate 之誤差 < pred_mean 之誤差（median 較 mean 佳）—— 判別量
P4 merge rate（docs/26）落於 rate_obs ± 0.06（四鏈）
P5 μ_med ∈ [0.66, 0.69]（CU8 復現）
```

## 四、判準（機器）

```
M1 四鏈皆有 x 序列（長度 = m/2）
M2 |S| = m/2
M3 所有量以 float 計算，並列出 6 位有效數字
```

## 五、判讀（先寫死）

```
P1＋P2 中 ⟹ BC1／MX11 之「3/8」閉合為 rate = μ/(1+μ)（μ 為 argmin 最大索引比）
            3/8 只是 μ ≈ 0.6 之特例；μ 本身由 CU8 量得、非擬合
P1 否 ⟹ reach 對 x_n 之形狀敏感（非單點 μ 可代），須改以逐 n 求和式表達（記錄）
P3 否 ⟹ 用 mean 即可；不影響結構式
```