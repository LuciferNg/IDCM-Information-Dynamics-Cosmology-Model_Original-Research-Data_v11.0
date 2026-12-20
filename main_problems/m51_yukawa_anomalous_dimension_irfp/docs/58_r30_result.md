# M51 R30 結果 — 更正傳播審計：11 檔含舊主張，全部已覆蓋（0 未標殘留）

> 執行：`scripts/27_r30_correction_audit.py`（**4/4 PASS、EXIT=0**）
> 判據 `docs/57_r30_prereg.md`｜數據 `data/27_r30_correction_audit.json`
> run1–run3（分類器錯）全部凍結

---

## §一 判詞

```text
R28 之更正（b: 2/3→2；c: −1→0；R19 撤回）已在全記錄完成傳播：
   11 個檔仍含舊主張（append-only ⟹ 原文不動），【全部】有後置之更正段；
   索引檔 README 以行內標註承擔。
   未覆蓋檔 = 0。
```

## §二 機核表（4/4）

```text
Z1 掃描 60 檔（docs 56 ＋ 四件套 4），嚴格化 pattern（排除 hypercharge 2/3）  PASS
Z2 覆蓋完整性：targets = 60 = 56 + 4                                          PASS
Z3 ★ 未覆蓋檔 = 0                                                            PASS
Z4 判詞                                                                     PASS
```

## §三 覆蓋明細

| 檔 | 舊主張行數 | 最後位置 | 覆蓋方式 |
|:--|--:|--:|:--|
| docs/07_synthesis_ledger.md | 7 | L444 | §二十九 R28（後置） |
| docs/16_r8_ward_result.md | 1 | L51 | §更正（本輪補） |
| docs/24_residual_open_problems.md | 6 | L268 | §二十 R28（後置） |
| docs/35_r18_prereg.md | 2 | L21 | 同輪 result（docs/36 §更正） |
| docs/36_r18_result.md | 5 | L71 | §更正（R28） |
| docs/37_r19_prereg.md | 1 | L3 | 同輪 result（docs/38 §更正） |
| docs/38_r19_result.md | 4 | L56 | §更正（R28） |
| final_result.md | 4 | L361 | 補記二十一（後置） |
| README.md | 2 | L85 | 行內標註 ＋ 更正一覽 banner |
| SESSION_START.md | 3 | L371 | §三十二 R28（後置） |
| 01_problem_record.md | 2 | L423 | §三十三（後置） |

## §四 本輪新增之兩處實質修補

```text
① docs/16（R8）之 R9 工作單②「驗 π = −2/3」—— 加 §更正（指回 R18 之 +2/3 與 R28 之 c = 0）
② README 索引三行（docs/30／38／40 之描述）＋ 頂部「更正一覽」banner
```

## §五 一句

```text
原文唔改，但每一個舊數字背後都要有一條指向新數字的線。
11 個檔、11 條線，0 個孤兒。
```
