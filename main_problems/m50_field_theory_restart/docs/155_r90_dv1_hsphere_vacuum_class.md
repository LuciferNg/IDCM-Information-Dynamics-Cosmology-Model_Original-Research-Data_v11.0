# M50 第九十四輪（R90）— DV1 結：以不變 Hermitian H-球重算複數真空分類 ⟹ 分類隨 metric 翻轉

> 入向：R89（docs/154 §二④）開 DV1：R5 非正交（50/60）⟹ Euclidean 球非 A₅-不變
> ⟹ R81a／R82 之「|φ|⁴ 歸一」最小化係 metric-dependent。
> 機核 `scripts/96_r90_dv1_hsphere_vacuum_class.py`（7/7 PASS；數值 1500 起點 + BFGS）。

## §一 機核（scripts/96）

```
Z1 H = (1/60)Σ_g R5(g)ᵀR5(g) = 2I − J/3 精確；正定 eig = 1/3, 2×4
Z2 f_H(u) := V(u)/(u†Hu)² 係 projective（c u、i u）＋ A₅-不變（g·u）至 1e−12
Z3 Euclid 基準（data/86 之 fmin）：12 λ ⟹ generic 9、D₅ 3（rows 4、7、10）
   ⚠ data/86 自報 stab 僅 row4 = 2、rows 7,10 = 1（tolerance）⟹ R81a Q3 之「generic 11/12」係誤記
Z4 H-球 12 λ：generic 10、D₃ 2（λ6、λ7）；fmin = f_H(D₃) 至 1e−9；
   D₃ 處 Hessian 最小特徵值 1.79e−5／1.62e−5（> 0 ⟹ 局部最小）
Z5 類型翻轉 4/12：row4 D₅→generic｜row6 generic→D₃｜row7 D₅→D₃｜row10 D₅→generic
Z6 H-球 30 組新 λ（seed 20261226）：generic 24｜D₃ 6｜D₅ 0｜V₄ 0
Z7 判（§二）
```

## §二 判

```
① R5 非正交 ⟹ Euclidean「|φ|⁴ 歸一」唔係 A₅-不變 ⟹ 分類隨 metric 翻轉
   Euclid：generic 9 + D₅ 3（rows 4、7、10）｜H-球：generic 10 + D₃ 2（rows 6、7）
② R81a Q5「特殊 orbit 不可為全域最小」【不成立】
   H-球下 D₃ 可為全域最小（2/12，Hessian PSD）；30 組新 λ 亦 6/30（20%）
③ 「複數真空 = generic ⟹ p = 3」只係多數（10/12、24/30），非必然
   D₃ 最小時 p = 2（7 條關係）⟹ 參數帳 12（p=2）抑或 15（p=3）取決於 λ 落邊
④ 0/42 之 λ 以 D₅／V₄ 為最小（H-球）
⑤ R81a Q3（generic 11/12 + |Stab|=2 1/12）與 Q5 以本輪取代；R82（ZY6）已於 R89 撤
```

## §三 殘留

```
DV1 ✅ 結
ZK2 🟡（M64）｜BK2 半｜EK5 🔴 永久
```

## §四 邊界

```
Z1、Z2 為精確／數值不變性檢；Z3–Z6 為數值最小化（1500／800 起點 + BFGS；型別按 f 值對特殊方向）
「D₃ 最小」之判別：fmin 與 f_H(D₃) 差 < 1e−9（另 Hessian 最小特徵值 > 0）
未改他 O；未改 m50lib；舊判詞未刪（append-only 附註）
```
