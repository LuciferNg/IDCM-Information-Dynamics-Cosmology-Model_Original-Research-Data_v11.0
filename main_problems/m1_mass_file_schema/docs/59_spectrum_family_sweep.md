# 59 — γ 族全掃：M1 全部 51 個 γ 式，**零偏離**（半角錯無第二例）

**日期**：2026-12-22
**生產支**：`scripts/oneoff/spectrum_family_sweep.py`（兩跑 byte-identical）
**數據**：`data/67_spectrum_family_sweep.json`
**觸發**：`docs/58` 揪出 `scripts/00` 之 `spectrum(N)` 半角錯 ⟹ 掃全部同類寫法

---

## 一、方法（數值判類，非文字形狀）

```
掃 scripts/ 與 scripts/oneoff/ 全部 .py（66 檔）之 γ 式：
  ① 抽出 cos／sin 含 π 除式之表達式（含 **2 尾巴）
  ② 以 canon 參數（N=88、NN=88、ND=44、B=Bc=4）評估 n = 1,7,22,44 與 Σ_{1..44}
  ③ 判類**以數值**：
       dev < 1e−30           ⟹ 正典（再按形狀分 OK-DOUBLE／OK-SIN／OK-SIN-GEN）
       0.4 < dev < 1.6       ⟹ HALF-ANGLE（半角錯：值恰為 canon 之「半角版」）
       式內無 n              ⟹ CONST-GATE（常數閘，如 γ₁ 檢查）
       其餘                  ⟹ OTHER-DEV
```

**為何唔用文字形狀判**：第一版見 `2 − 2cos(πn/44)` 就判 BAD，實測 dev = `2.296e−41` ⟹ 係**正確**（`πn/44 = 2πn/88`）。文字形狀會誤判，數值唔會。

## 二、結果：51 個 γ 式，偏離 **0**

| 類 | 數 | 說明 |
|:--|--:|:--|
| `OK-DOUBLE`（`2 − 2cos(πn/44)` 或 `2 − 2cos(2πn/N)`）| **14** | dev = `2.296e−41`，Σγ = **90** |
| `OK-SIN`（`4sin²(πn/88)`）| **29** | dev = `0.0`，Σγ = **90** |
| `OK-SIN-GEN`（`B·sin²(πn/(2·ND))`，B=4、ND=44）| **4** | dev = `0.0`，Σγ = **90** |
| `CONST-GATE`（無 `n` 之常數閘，如 `γ₁` 檢查）| **3** | 非族生成器，免判 |
| `OTHER-DEV` | **1** | `scripts/oneoff/multiplicity_audit.py:324` 之 `_wrong_sum` —— **故意**記錄舊錯譜簽名（Σγ = `32.98341`），已標 `intentional_wrong_signature` |

```
⟹ **半角錯只有 scripts/00 一例（已於 docs/58 修正）**，全庫無第二例
⟹ 所有族生成器在 canon 參數下與 γ_n = 4sin²(nπ/88) 一致至 1e−41（40 dps）
```

## 三、13 個「參數化族但無正典點回歸閘」之腳本（資訊項）

```
scripts/04、11、12、13、14、15、audit_chain、l1_reproducibility、l2_independent_verify
scripts/oneoff/m0_sensitivity、nq_window、nq_window_r7d、realize_mass
```

- 其中 `nq_window`／`nq_window_r7d`／`m0_sensitivity`／`realize_mass` 用 `4sin²(πn/N)` 之**一般式**（N 作參數）⟹ 結構上正確，本掃描以 N = 88 驗證亦 dev = 0
- `Bc·sin²(πn/(2·ND))` 一族之參數係 `2·ND = 88`（唔係 N）⟹ **不受 N 改動影響**，故無需閘
- 建議（非必須）：日後凡以 N 作自由參數者，加一行 `assert spectrum(88) == canon`（`scripts/00` 已有兩閘 `spectrum88_equals_canon`／`spectrum88_sum90`）

## 四、驗證

```
scripts/oneoff/spectrum_family_sweep.py → 偏離 0｜無閘 13（兩跑 byte-identical）
可重跑；data/67 記錄全部 51 條之檔案、行號、類、dev、Σγ
```

## 五、殘留

| 碼 | 內容 | 判定 |
|:--|:--|:--|
| R1-b | `spectrum(N)` 半角錯（`scripts/00`）| ✅ 閉（`docs/58` 修正）|
| **R1-d** | 半角／錯因子之**全庫**同類掃描 | ✅ **閉**（51 個 γ 式，零偏離）|
| R1-e | 13 個族腳本缺正典點回歸閘 | 🟡 資訊項（建議性，非缺陷）|
