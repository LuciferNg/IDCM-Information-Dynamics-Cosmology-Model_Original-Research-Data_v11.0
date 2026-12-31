# M66 docs/42 — R13 結果（2026-12-31）：DES-SN5YR ＋ Union3 兩獨立 SN 編譯 6/6 PASS

> 腳本 `scripts/17_r13_sn_probes.py` → `data/17_r13_sn_probes.json`｜`logs/17_r13_sn_probes.txt`
> 判據見 `docs/41_r13_prereg.md`（含後驗標記）｜數據於 `data/external/des_sn5yr/`、`data/external/union3/`

## §一 結果（A=1，結構振幅）

```text
DES-SN5YR（1820 SNe；full STAT+SYS 反協方差；dof 1818）：
  χ² = 1703.65 / 1708.04 / 1710.02（m=5/6/7）⟹ χ²/dof = 0.937 ⟹ 絕對可接受
Union3（22 bin；dof 21）：
  χ² = 55.75 / 56.35 / 56.04（m=5/6/7）⟹ p(m=6) = 4.48e−5 ⟹ **單獨已拒**
```

## §二 振幅掃（m=6）

```text
A      DES χ²    U3 χ²
0.0    1635.5    23.1
0.2    1635.9    26.1
0.4    1643.9    31.0
0.6    1658.8    37.8
0.8    1680.3    46.3
1.0    1708.0    56.4
⟹ 單調升；Δχ²(A=1−A=0)：DES 72.6，U3 33.2 ⟹ SN 偏好 A→0
ΛCDM 診斷（只參照）：DES 1633.7（Om=0.35）；U3 24.0（Om=0.35）
```

## §三 判

```text
① 兩個新獨立 SN 編譯（唔依賴 Pantheon+／O76，唔依賴 BAO）確認【過渡段振幅】張力：
   A=1 ⇒ Union3 p=4.5e−5（拒）；A=0 則 SN 佳（1635／23.1）但 BAO 壞（O169：χ²_DESI 283 vs 3.6）
② m 仍不可判：DES Δχ²(5↔7)=−6.4；U3 −0.3
③ 「對 ΛCDM 差 Δχ² 70／32」只作診斷（非 kill criterion）；正式判詞用模型自身 χ²  goodness-of-fit
⟹ 結論：新探針唔幫 m；反而把「SNe 過渡段張力」以兩獨立集確認（與 O169 ⑦ 一致）
```
