# M66 docs/33 — R9 結果（2026-12-31）：counting 權重被端點＋DESI 唯一選中（4/4 PASS）

> 腳本 `scripts/13_r9_counting_selection.py`（dps=60）→ `data/13_r9_counting_selection.json`｜`logs/13_r9_counting_selection.txt`
> 判據見 `docs/32_r9_prereg.md`

## §一 結果

```text
U1 γ_n (n=1..44) Galois 軌道 = 7（sizes 20/10/5/5/2/1/1，Σ 44）
U2 counting（w=1）：b_28 = 1.241418110337 vs need 1.241429720727（rel −9.35e−6）
U3 替代權重端點偏差全部 ≥ 1e−2：
   per-orbit-equal +2.53%｜w=sec +3.89%｜w=cos −3.33%｜w=n +10.25%｜w=1/n −12.52%
U4 DESI χ²（m=6, K(z) 窗）：counting 3.6256 唯一最低；
   per-orbit-equal 28.94｜w=sec 5.955｜w=cos 6.041｜w=n 69.19｜w=1/n 108.52
   ⟹ 最小替代 Δχ² = 2.33（w=sec）
```

## §二 判

```text
①／③ 之 counting 唔係「任意公理」：在對稱不變權重族（7 個 Galois 軌道、7 參數）之內，
  端點（πR）＋DESI 已唯一選中 counting（Δχ² ≥ 2.33；其餘端點偏差 ≥ 2.5%）
剩餘（唯一未導）：為何權重 = 1（單位佔用 = T=0 佔據數）—— 語料未導，維持 🔴
⟹ ①③ 🟢(條件 counting) 加強：條件收窄為【單位佔用】，而非「任意權重選擇」
```
