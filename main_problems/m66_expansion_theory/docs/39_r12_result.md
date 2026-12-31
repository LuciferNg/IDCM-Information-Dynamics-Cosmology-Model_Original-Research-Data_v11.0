# M66 docs/39 — R12 結果（2026-12-31）：多數據集跨集一致 ＋ m 聯合輪廓 5/5 PASS

> 腳本 `scripts/16_r12_multiprobe.py` → `data/16_r12_multiprobe.json`｜`logs/16_r12_multiprobe.txt`
> 判據見 `docs/38_r12_prereg.md`

## §一 結果

```text
P1 重疊點 DESI DR2 vs eBOSS DR16：z=0.51 Δ=+0.228（pull +0.85σ）；z=0.70 Δ=−0.509（pull −1.36σ）
   ⟹ 兩集在重疊 z 一致（<2σ）——「DESI 飄」未見於 DR2 對 eBOSS 之直接比較
P2 聯合 48 點 χ²(m) 輪廓：min χ²=26.8034 於 m=6.9；Δχ²(m=5)=1.392（m∈[5,9] 內 Δχ²<2）
P3 m=6 逐點 pull：48 點 max|pull| = 1.70（eBOSS D_M z=0.70）⟹ 無 outlier
P4 各集單獨最佳 m：eBOSS 6.6｜CC 4.1｜DESI 29.9（掃描邊界）⟹ 極差 25.8 ⟹ 無一可單獨定 m
P5 聯合 χ²=27.022，dof=46，χ²/dof=0.587，p=0.988
```

## §二 判

```text
三集（DESI DR2 6 點、eBOSS DR16 10 量、CC 32 點）互相一致且模型無 tension（p≈0.99）
m 仍不可判：聯合輪廓淺（m=5..9 皆 Δχ²<2）；各集最佳 m 分散（4.1 / 6.6 / 29.9）
DESI 只作一權重；即使完全剔除 DESI，eBOSS+CC 28 點仍容 m=5,6,7（χ² 23.7/23.4/23.6）
```
