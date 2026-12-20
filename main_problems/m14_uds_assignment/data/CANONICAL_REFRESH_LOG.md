
## 2026-12-10 03:2x — run_37_reverse_coverage.log 刷新（唯一一支）

```
原因：docs/49 新增 §五十三（層 C 作廢／p97C 裁定）＋ §五十四（MERA／K_tree 容量審計）
      ⟹ docs token 1246 → 1265；data 池 9020 → 9049（新增 data/mera_capacity.json）
舊 canonical：data/run_37_reverse_coverage.log.pre_refresh_20261210（1714 B）
新 canonical：1714 B（內容：未追溯 = 0）
新增落地檔：data/mera_capacity.json（4831 B；probe sha 見其 _provenance）
判定：覆蓋率變化屬【合法擴充】（新數字全部落地），非掩蓋；seal50 之 2 個 FAIL 由此而來
```

## 2026-12-20 — run_37_reverse_coverage.log 第二次刷新

```
原因：docs/49 新增 §五十五（V97_ref 更正／p79f 還原），帶入 105.7143500164998、105.8650302892153、
      2.08382342835396 等值 ⟹ 已全部落地 data/v97ref_p97c_diff.json
舊 canonical：.pre_refresh2_20261220
未追溯 = 0；其後 seal52 覆核
```
