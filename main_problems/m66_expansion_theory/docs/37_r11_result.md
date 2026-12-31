# M66 docs/37 — R11 結果（2026-12-31）：w=1 基底無關性 ＋ 非 DESI 獨立數據 7/7 PASS

> 腳本 `scripts/15_r11_w1_and_altdata.py` → `data/15_r11_w1_and_altdata.json`｜`logs/15_r11_w1_and_altdata.txt`
> 首跑 6/7（B4 判向寫錯，留 `logs/15_r11_w1_and_altdata_firstrun.txt`）；已 append 更正 → 7/7
> 判據見 `docs/36_r11_prereg.md`

## §A w=1 之來源

```text
A1 w=1：F₁(UOU†) = Tr(O)/K（任何酉基底同值；diff 1.1e−16）
A2 非均勻 w：max|ΔF| = 5.05 ⟹ 唔基底無關
A3 不變權重空間維數 = 1（置換約束秩 K−1=5）
⟹ w=1 ⟺「延遲泛函係子空間（投影子 P_K）本身嘅函數，唔依賴模基底」
  ⟹ 唯一剩餘前提收窄為【基底無關／subspace-only】——非動力學推導（仍 🔴）
```

## §B 非 DESI 獨立數據

```text
eBOSS DR16 BAO-only（arXiv:2007.08991 表 2；5 z、10 量；dof 10）：
  m=5: χ²=8.737 ｜ m=6: 8.206 ｜ m=7: 8.177 ｜ m=30 affine: 10.138（更差）
Cosmic chronometers（Moresco+2022 表 CC1；32 點；dof 32）：
  m=5: χ²=15.003 ｜ m=6: 15.190 ｜ m=7: 15.401 ｜ m=30: 15.651（更差）
DESI DR2 BAO 6 點（對照）: 4.456 / 3.626 / 3.226（偏大 m）
聯合 48 點: 28.196 / 27.022 / 26.805 ⟹ best m=7，但 Δχ²(m=5↔7)=1.39 ⟹ 不可判
⟹ 非 DESI 數據（eBOSS、CC）全部相容，且偏好【細 m】（與 DESI 偏大 m 相反）
```

## §C 判

```text
w=1：剩餘前提 = 基底無關（subspace-only 泛函）；仍 🔴 未由動力學導出
數據：除 DESI 外有 eBOSS DR16 BAO（10 量）、CC H(z)（32 點）、Pantheon+（本 M 已存）；
     全部與模型相容；無一能單獨定 m；聯合 48 點 Δχ² ≤1.39
DESI 僅作其中一個權重（DR1/DR2 結論可相反 ⟹ 不作判官）
```
