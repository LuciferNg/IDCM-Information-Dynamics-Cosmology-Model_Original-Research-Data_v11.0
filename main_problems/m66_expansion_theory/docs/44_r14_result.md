# M66 docs/44 — R14 結果（2026-12-31）：過渡振幅張力 A 之設計矩陣歸因 6/6 PASS

> 腳本 `scripts/18_r14_design_matrix_amplitude.py` → `data/18_r14_design_matrix_amplitude.json`｜`logs/18_r14_design_matrix_amplitude.txt`
> 判據見 `docs/43_r14_prereg.md`｜設計階梯照 O169 docs/44（ONE → M0 → M2d → M2d+CAL）

## §一 結果

```text
DES-SN5YR（1820；7 巡天組：id 5/10/63/64/65/66/150 = 8/1623/16/31/22/3/117）
  ONE（單一 ΔM）：A*=0.09，χ²*=1634.7，χ²(1)=1708.0，Δχ²(A=1−A*)=73.3
  M0（+巡天零點）：A*=0.61，χ²*=1630.7，χ²(1)=1632.1，Δχ²=1.4 ⟹ 張力消失
  M0+1/z：A*=1.00，χ²(1)=1629.6，Δχ²=0.0
Union3（22 bin）
  ONE：Δχ²=33.2（A*=0） → +1/z：4.9 → +1/z+1/z²：2.1
對照 O169 docs/44 Pantheon+：ONE 179.41 → M2d+CAL 3.79（1.95σ）
```

## §二 判

```text
「過渡振幅張力 A」主要係設計矩陣缺失之產物（缺巡天零點、缺 1/z 單極），非物理張力：
  DES：73.3 →（M0）1.4 →（M0+1/z）0.0（A*=1.00 精確）
  Union3：33.2 →（1/z）4.9 →（1/z²）2.1
  Pantheon+（O169 docs/44）：179.41 → 3.79
⟹ R13 之「A=1 被 Union3 拒 p=4.48e−5」係 ONE 設計口徑產物；like-for-like 之下 A=1 相容
⟹ 過渡振幅張力 A：🟡 → 🟢(設計歸因)；T3 q_eff 之 A=1 結構值不受此挑戰
```
