# M66 docs/19 — R6 結果（2026-12-31）：③ 均分 → counting measure 化歸｜5/5 PASS

> 腳本 `scripts/08_r6_counting.py` → `data/08_r6_counting.json`｜`logs/08_r6_counting.txt`
> 判據見 `docs/18_r6_prereg.md`（跑前凍結）

## §一 結果

```text
C1  z = 4^ℓ − 1 = N − 1（N = 4^ℓ 層節點數）：N=1..18 全對（max dev ≤1e−40）
C2  N_eff(z) = N_gen + (N−1)/(L₆−1) = 3 + z/17：端點 3 / 4
C3  K(z) = 21 + floor(7z/17 + 1/2) ≡ round(L₄·N_eff(z))：z=k/14 全 239 點精確（Fraction）
C4  ℓ-線性替代階梯 vs z-線性：7/7 差 >0.05（j=1: z'=0.229 vs 1.214；j=7: 13.642 vs 15.786）
    ⟹ 兩者分屬不同律；ℓ-線性已被 DESI 排除（O169 第 9 輪 Δχ² 12.5）——引用，不重算
C5  計數詞：每節點 ΔN_eff = Δz/17 = 1/17；每階 ΔK=1 ⟺ ΔN_eff = 1/L₄ = 1/7（精確）
DESI tracers N_eff：BGS 3.0174｜LRG1 3.0300｜LRG2 3.0415｜LRG3 3.0547｜ELG2 3.0775｜QSO 3.0877｜Lyα 3.1371
```

## §二 判

```text
③ 🟢 **條件性閉合（counting measure 化歸）**
   核心：「N_eff 線性於 z」之所以顯得係 z-特殊，係因為 z = N − 1 = 4^ℓ − 1（節點計數）
        ⟹ 線性於 z ⟺ 線性於節點數 N（同一件事，坐標換而已）
        ⟹ 均分 = 節點計數均分（每節點 1/17 世代）＝ 與 ① 等權同一 counting 公理
   條件（同 ①）：counting measure（每模/每節點佔用 = 1）—— 唔再另立公設
   剩：counting 公理本身未由更深層導出（與 ① 同一殘項，非新項）
```

## §三 M66 殘留表（R6 後）

```text
T1 🟢｜T2 🟢｜T3 🟡（閉式已得；卡 ⑥）｜T4 🔴（熱歷史 no-go；新浴成本 5 項、10^41）
O169 四殘：①🟢(條件 counting)｜②🟢(幾何 πR)｜③🟢(條件 counting)｜⑥🟡 數據門檻（σ_E 0.33%）
本 M 可推 = 0；唯一未判 = ⑥（等 Roman/Euclid/CMB-S4）
殘項家族收縮：①③ 同歸一條 ——「counting measure（單位佔用 = 1）」為唯一未導公理
```
