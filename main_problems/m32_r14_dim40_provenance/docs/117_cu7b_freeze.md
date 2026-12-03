# M32 docs/117 — CU7b 凍結：殘留分解（**同一 null 集合**為基準；CU7 之基準錯配自捉）

## 一、CU7 之結果與自捉

```
P1（t=0.10：cnt_obs ≤1 且 null 中位 ≥3）：132/144 中（0 vs 4.0／0 vs 6.0）；m=240 為 4 vs 13.0 ⟹ 否
P2（殘留 ρ/ratio_G ∈ [3,12]）：18.16／52.29／142.33 ⟹ 全部否
P4（殘留 / U_eff 比 ∈ [0.5,1.5]）：3.71／8.62／27.20 ⟹ 否
自捉：ρ_obs 取自 data/40（【單次抽樣 null】），而 minG 比取自【200 次重抽 null 中位】
      ⟹ 兩者基準不同，殘留量無意義（正是 CU5b 已判定單次 null 不可用之同一錯）
```

## 二、設計（同一 null 集合，零自由參數）

```
鏈：m ∈ {60, 88}（對照）、{132, 144, 240}（顯著）
逐 m、逐 n：G_γ(n)、δ_γ(n)；200 個隨機目標 ⟹ G^(n,j)、δ^(n,j)
  δ_min_obs  = min over n δ_γ(n)
  G_min_obs  = min over n G_γ(n)
  第 j 個 null 重抽：δ_min^(j) = min over n δ^(n,j)；G_min^(j) = min over n G^(n,j)
  ρ_eff      = δ_min_obs / median_j δ_min^(j)
  ratio_G    = G_min_obs / median_j G_min^(j)
  residual   = ρ_eff / ratio_G
  U_eff_obs  = 2 δ_min_obs / G_min_obs
  U_eff_null = 2 median_j δ_min^(j) / median_j G_min^(j)
  cnt 比（t=0.10）：cnt_obs / median_j cnt^(j)
```

## 三、凍結預言

```
P1（ρ_eff 復現）ρ_eff ∈ [15, 30]（三顯著鏈）——與 CU6b 之 20–22 一致
P2（分解）residual ∈ [3.0, 12.0]（三顯著鏈）
P3（U 一致）residual / (U_eff_obs / U_eff_null) ∈ [0.5, 1.5]（三顯著鏈）
P4（密度）cnt 比 ≥ 2.5×（三顯著鏈，t=0.10）
P5（對照）m=60、88 之 ρ_eff ∈ [0.3, 5]
```

## 四、判準（機器）

```
M1 每鏈 n_max ≥ 28
M2 每 n 抽樣 200（seed 20261212）
M3 一致性哨兵：ρ_eff 與 CU6b 之 obs/中位（20.3/22.3/22.2）相對差 ≤ 30%
```

## 五、判讀（先寫死）

```
P1 中 ⟹ 本輪統計量與 CU6b 一致（哨兵成立）
P2＋P3 中 ⟹ L214 分解完成：ρ_eff ≈ ratio_G × U_eff 比
P4 中 ⟹ 「細間隙密度」確為 U_eff 之來源
P2 否 ⟹ 分解仍不閉，須再細分（記錄）
```