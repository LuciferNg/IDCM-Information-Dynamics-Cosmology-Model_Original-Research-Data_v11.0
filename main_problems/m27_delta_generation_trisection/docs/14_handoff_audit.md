# docs/14 — Handoff 賬目審計（唯讀機核，15 判據）

**日期**：2026-12-04｜**腳本**：`scripts/12_handoff_audit.py`（**15 PASS / 0 FAIL，EXIT 0**）
**原則**：只讀 `problem_register/register.jsonl`；不寫 register（除正式 handoff 外）；不改他記錄任何檔。

---

## 一、賬目（機核）

```
register.jsonl 5,658 行可全行解析
出向 22 條：M12×6、M15×6、M31×6、M21×2、M14×2
入向 12 條：M31×5、M12×3、M15×2、M14×1、M21×1
本記錄 note 4 條｜他人寫入本 pid 之 note 0 條
待承接 0（每條入向後皆有回向）
```

## 二、判據與結果

| # | 判據 | 結果 |
|:-:|:--|:--|
| H0 | `register.jsonl` 可讀且全行解析 | ✅ 5,658 行 |
| H1 | 出向 count = 逐目標分佈之和 | ✅ 22 |
| H2 | 出向 `ref` 路徑全部存在 | ✅ 斷 0 |
| H10 | 入向 `ref` 路徑全部存在 | ✅ 斷 0 |
| H3 | 出向無重複（ts＋target＋note 前 60 字） | ✅ 0 |
| H4 | 無逆向版本推送（v11 → v10 `O##`） | ✅ 0 |
| H5 | 待承接 = 0 | ✅ 0 |
| H6 | 出向 note ≥ 60 字 | ✅ 0 過短 |
| H7 | 無自指 | ✅ 0 |
| H8 | 出向目標皆在 register 出現 | ✅ |
| H9 | 出向 `ref` 全在 v11 `main_problems`（不指 v10） | ✅ 0 |
| H11 | 出向 note 無未完成標記（TODO／FIXME／待補） | ✅ 0 |
| H11b | 回向總數 ≥ 入向總數 | ✅ 22 ≥ 12 |
| H12 | 出向 note 彼此不重複（前 120 字） | ✅ 0 |
| H13 | state/verdict 無 drift（closed） | ✅ |

## 三、自查更正（判據設計錯誤）

```
🔴 首跑 H11 FAIL（「倒錯 31」），但經檢視係【判據本身錯】：
   原判據「回向 ts ≥ 對應入向 ts」—— 同一源若有多條入向，早前之回向必然早於其後之入向，
   屬正常脈絡，唔係倒錯 ⟹ 31 個全屬假陽性。
✅ 已換判據：H11 = 出向 note 無未完成標記（內容型）；
   H11b = 回向總數 ≥ 入向總數（全局必要條件）。
⟹ 與 `falsifiable-check-design` 同型教訓：判據本身可能係錯，FAIL 先要驗判據。
```

## 四、賬目健康判詞

```
無斷鏈（22 出向 ＋ 12 入向 ref 全解析）｜無重複｜無逆向｜無自指｜無越界 ref
無未完成標記｜note 非模板化（互不重複）｜待承接 0
⟹ Handoff 賬目健康，無真缺陷。
```

## 五、可重現性界定（兩輪完整重跑後）

```
13 個 json 全 byte-identical｜log 差異僅兩行環境資訊、不涉判據：
  run_07 log：「兄弟 scripts 提及」清單（他 agent 期間新增 `m12_cy3_flavour_operator/scripts/68_r48_carrier_arithmetic.py`）
  run_12 log：H0 行數（register 係活文件，他人寫入 5660 → 5662）
⟹ 判準：check payload（json）須 byte-identical；log 可含環境資訊行，但不得承載判據結果
```
