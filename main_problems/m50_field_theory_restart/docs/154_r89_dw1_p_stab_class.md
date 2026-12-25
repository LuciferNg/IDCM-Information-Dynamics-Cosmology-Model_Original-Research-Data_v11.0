# M50 第九十三輪（R89）— DW1 結：p 只依 Stab 類（|H| ∈ {6,10}）；R82 之 |Stab| = 2 係 tolerance 誤判；DV1 新開（度量）

> 入向：R88（docs/153 §三）開 DW1：「特殊線 (1,1,1,1,1) |Stab| = 2 (2A) 而 p = 2；Fix(s) 一般點 p = 3
> ⟹ CK3『p 只依 Stab 類』須收窄」。本輪核 (1,1,1,1,1) 之真身份。
> 機核 `scripts/95_r89_dw1_p_stab_class.py`（7/7 PASS；ℚ(√5) 精確 ＋ X5 數值比對 data/86）。

## §一 機核（scripts/95）

```
X1 (1,1,1,1,1) 之 |Stab| = 10、orbit 6；與 fixed_space(5A) 同 orbit（D₅）✅
X2 D₃ orbit 10 ∪ D₅ orbit 6 = 16 方向、互斥；逐個 p = 2 ✅
X3 Fix(s) 一般點（|Stab| = 2）8 樣本 p = 3；Fix(s) 基線 = D₅／V₄／V₄（|H| = 10／4／4）✅
X4 V₄（|H|=4）p = 3；generic（|H|=1）p = 3 ✅
X5 data/86 row4 fmin = 0.024856163813 = f(ones/√5)（Δ 4.5e−17）≠ f(e0) = 0.621404
   ⟹ R82/86 之 minimizer 實為 D₅ 方向（|H| = 10），非 |Stab| = 2 ✅
X6 H = Σ_g R5(g)ᵀR5(g)/60 = 2I − J/3（精確；eig 1/3, 2×4）≠ I
   ⟹ Euclidean 球非 A₅-不變 ⟹ |φ|⁴ 歸一之最小問題係 metric-dependent ✅
X7 判（見 §二）
```

## §二 判

```
① (1,1,1,1,1) = D₅ 方向（|Stab| = 10），【非 2A】；R88 §三／V5 之「2A 特殊線」標籤作廢
② R82 之 |Stab| = 2 係 tolerance 誤判：minimizer 距 D₅ 線 3.8e−8；fmin 與 f(D₅) 同至 1e−17
   ⟹ 其 W1／W3／W5（|Stab|=2、真區域）撤回；ZY6 撤（復活為 ZY6-c）
③ p = 2 ⟺ |Stab| ∈ {6, 10}（D₃ 10 ∪ D₅ 6 = 16 方向，全枚舉）
   |Stab| ∈ {1, 2, 4} ⟹ p = 3（8 + 1 + 1 樣本）
   ⟹ CK3「p 只依 Stab 類」【成立】（補一列 |H| = 2 ⟹ p = 3）
④ ★ 新殘留 DV1 🟡：R5 非正交（50/60）⟹ Euclidean 球非 A₅-不變
   ⟹ R81a／R82 之「|φ|⁴ 歸一」最小問題依所選代表（e0 與 ones/√5 同方向但值差 25 倍）
   ⟹ 真空分類（generic 11/12 等）須以不變 H-球重算（H = 2I − J/3）
   例：λ4 在 H-球之最小 = 0.11402（方向 [1, 0, e^{−iπ/3}, 1, e^{−iπ/3}]），H-值 D₅ = 0.2237、D₃ = 0.1610
        ⟹ 與 Euclidean 球之 argmin（D₅，0.024856）不同
```

## §三 CK3 表（修訂）

```
|H|        1        2        4        6        10
p          3        3        3        2        2
關係 9−p   6        6        6        7        7
（|H|=2 一列為本輪所補；|H| ∈ {6,10} 兩類各為 D₃／D₅ 單一 orbit）
```

## §四 殘留

```
DW1 ✅ 結（修訂：無反例）
ZY6 撤（原「|Stab|=2 真區域」為 tolerance 誤判；minimizer = D₅）
DV1 🟡 新開（度量：Euclidean 球非 A₅-不變；H = 2I − J/3；R81a／R82 須以 H-球重算）
ZK2 🟡（M64）｜BK2 半｜EK5 🔴 永久
```

## §五 邊界

```
X1–X4、X6 為 ℚ(√5) 精確；X5 為數值比對（data/86 之 fmin 與 f(ones/√5) 差 4.5e−17）
DV1 之「λ4 H-球最小 0.11402」係探針數值（1500 起點 + BFGS），未入本輪 gates ⟹ 只作提示
未改他 O；未改 m50lib；舊判詞未刪（append-only 附註）
```

## §附註（2026-12-25／R90，見 docs/155）

```
原文保留。DV1 結：H-球重算 ⟹ 12 λ = generic 10 + D₃ 2（rows 6,7；fmin = f_H(D₃)，Hessian PSD）；
Euclid 基準實為 generic 9 + D₅ 3（rows 4,7,10）；4/12 類型翻轉；30 組新 λ = 24 generic + 6 D₃。
⟹ 「複數真空 = generic」只係多數、非必然；D₃ 最小時 p = 2（7 條關係）。
```
