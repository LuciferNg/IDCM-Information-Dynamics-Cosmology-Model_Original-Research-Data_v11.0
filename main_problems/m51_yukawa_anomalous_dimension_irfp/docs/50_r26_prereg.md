# M51 R26 判據（Z1–Z4）—— master 封閉式之獨立數值驗證（★後驗補寫）

## §一 問題

```text
R24 之封閉式 I(ν₁,ν₂,ν₃) = (4π)^{−D}(p²)^{D−Σν}ΠΓ(D/2−ν_i)Γ(Σν−D)/[ΠΓ(ν_i)Γ(3D/2−Σν)]
當時數值核失敗（差 4–7 個量級），標為「推導級，未獨立核」。本輪追查該失敗。
```

## §二 判據

```text
Z1 指數簿記（符號）：w = s·base；z·x·y = (1−s)s²τ；合併後 s 之指數 ≡ D/2−2
Z2 MC 求值（固定種子、分塊、4 個 D）：ratio = DI(MC)/DI(exact) 在 1 ± 0.02 內
Z3 第二路 Gauss–Legendre ＋ sigmoid 正則化（獨立方法）
Z4 判詞
```

## §三 產物

```text
logs/24_r26_master_numeric.txt ＝ 7/7 PASS
data/24_r26_master_numeric.json（MC 表 ＋ GL 核）
```
