# M21 docs/26 — 第十五輪：假閘審計（恆真 ck → [LOG]）＋ 五檔補齊

**動機**: 新 skill `idcm-gate-blindspots` §1b／§7 之同族盲點 —— 已用 D0 修「裸數字 needle」，
但仍有另一類：**`ck(tag, True, detail)`**，即條件恆真之「閘」。此類行印 `[PASS]` 但**結構上不可能 FAIL**
⟹ 虛增水位。本輪清點並改正。
**產物**: `scripts/00–22` 之 12 支修改（新增 `lg()` 敘述行）＋ `problem_start.md`（新，五檔補齊）

---

## §1 清點結果（掃描法：括號配對抓 `ck(` 之第二參數是否字面 `True`）

| 腳本 | 恆真 ck 站點 | 列印行數 |
|:--|--:|--:|
| `03_two_factor_audit` | 1 | 1 |
| `04_derivation_graph` | 1 | 1 |
| `08_br1_mechanism_verdict` | 3 | 3 |
| `09_full_audit` | 1 | 1 |
| `10_da1_22_identity` | 1 | 1 |
| `12_da3_coarse_label` | 2 | 2 |
| `13_m24_receipt_verify` | 2 | 2 |
| `14_sector_and_df4` | 3 | 3 |
| `15_br3_carrier_audit` | 4 | 4 |
| `16_df5_selector` | 1 | 1 |
| `18_ab3_ab4_n4` | 3 | 3 |
| `21_ab3_refutation` | 1 | 1 |
| **合計** | **23 站點** | **26 行**（`08` 之 C6 位於 5 次循環內） |

## §2 改正

```
新增 lg(tag, detail)：印 [LOG]，append 到 LOGS（不入 CHECKS）⟹ 不計入 PASS/FAIL
23 個站點由 ck(tag, True, d) → lg(tag, d)；語意（敘述結論）完全不變，只取消其「閘」身份
恆等式校驗：水位 245 → **219**，差 = **26** = [LOG] 列印行數 ✓（一一對應，無其他變動）
```

**為何不直接刪**：該 23 行載有本 O 之判詞敘述（如「DF5-a 無單一選別機制 ⟹ 36 永久 M 型」），刪則失記錄；改 `[LOG]` 則保留文字而消除假閘。

## §3 ★ 過程事故與修復（誠實披露）

```
第一次機械改寫（以索引切片 call[3:] 配合 m2.start()）偏移 3 字 ⟹ 破壞 7 支腳本：
  03／04（殘 ", T,"）、08（字串被截成 ",₅ simple non-abelian…" 與 ",引用，不重做"）、
  10（截成 ",_site/4 = 22…"）、12（殘 ", T," ×2）、14（殘 ", T,"）、15（殘 ", T,"）
根因：判準用「多行呼叫之第二參數」但改寫用單行索引，兩者偏移不一致
修復：逐站點人手重建（以原 [PASS] 日誌之 tag／detail 文字為據），再逐支跑通
事故性質：**違反「改檔前先備份」紀律**（本輪機械改寫未先備份）
補救：①已重建並全部跑通（每支 rc 與結果行皆核）②本檔保留事故全文 ③日後機械改寫一律先 `cp` 備份
```

## §4 五檔補齊（skill §2）

```
新增 problem_start.md（開題卡：陳述／邊界／入口／判詞快照／水位快照）
09 加 F0 檢查：F0 五檔齊備（problem_start／01_problem_record／SESSION_START／README／final_result）
先前「四件套」之口頭同步自此有機械閘
```

## §5 對舊水位之影響（不可直接比較）

```
舊水位 217／236／243／245 皆**含**此 26 條恆真行（分佈不均）⟹ 與新水位 219 不可直接相減比較
自第十五輪起：水位只計實質閘；[LOG] 行另計（可 grep 數）
本輪實測：219 PASS / 7 FAIL（7 FAIL 全屬預先寫死而被機核否證之假設）
```

## §6 遺留（已登記，不改行為）

```
scripts/10_da1_22_identity.py:141  upgrade = (not ident) and False and (...)   ← 明示死碼（永不升級之標記）
scripts/22_ab2_single_functor_nogo.py:93  both = [...] and False               ← 首版殘留（E13.2 已由 pairs 邏輯取代）
★ 另記：scripts/22 之 E13.2「n_both = 0」在單列 (op,W) 結構下屬**恆真**（一列一 dim，不可能同時為兩值）；
  真正承載者係 E13.3「S₃₆ ∩ S₉₈ = ∅」。E13.2 保留作流程敘述，判詞效力以 E13.3 為準（本檔登記，不刪）
```

## §7 水位

```
scripts 23 支｜docs 27 份（含 docs/26）＋ problem_start.md｜鏈 **219 PASS / 7 FAIL**
06 43/43（TOT 期望已改 219/7）｜09 全鏈（含新增 F0）
```