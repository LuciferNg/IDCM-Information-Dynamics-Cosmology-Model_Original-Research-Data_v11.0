# docs/26 — M13 階段性 closeout（2026-12-02）

**verdict `partial`**（不宣稱閉合）。本文件只作**狀態封存與重開條件**，不新增推導、不改任何既有判詞。

---

## 一、四數（封定輪實跑）

| 層 | 值 |
|:--|:--|
| L1 | `32/32` byte-identical（`01`–`17`、`19`–`33`；`18` = 審計器兩跑 `cmp` 相同） |
| L2 | `19/19` PASS（`87` derived keys） |
| L3 | `148/148` PASS（`27/27` 份檔） |
| audit | `38/38` PASS（FAIL 0、WARN 0；含 `A11` 數字溯源） |

`AUDIT_BYTE_IDENTICAL`；canonical md5（`data/run_18_audit_verify.log`）與兩跑副本一致。

## 二、封定時之判定總表

| 項 | 判 |
|:--|:--|
| 主判 `ρ_d = 2Δ_Σ/Δ_Ξ − 1` | 測得值（零參數讀出，非擬合） |
| 迹律 `ρ_u + ρ_d = 2Δ_N/Δ_Ξ` | **恆等式**（u,d 無關、不含 Δ_Σ）＋ 結構值 `3/8`（`z = +0.224`） |
| `α ∝ (1,2,4)` | **被數據決定**（`ρ_u → 0` 精確；比值 `α_s/α_u = 4` 條件性） |
| `α` 之 4 之結構出處 | 🔴 **判結（負）**：M14 裁世代序 = gauge ⟹ `B=4`；`γ₂/γ₁` 判【誘餌】；producer 不存在 |
| v9 `(k,d)` 標籤層作 `ρ_d` 之源 | 🔴 **判死**（case A `3/4`、case B `0` 雙排除，見 `docs/24`） |
| 粲扇區迹律普適性 | 🔴 **反證**（4.55σ 排除普適外推，見 `docs/22 §四`） |
| `B=5` | 🔴 排除（跡預言 `8/25`，現數據 ~5σ） |
| `15/4` 族 | 🟡 未排除（`−1.916σ`；3σ 需 `σ(Ξ⁰) ≤ 0.1427`，現 0.20） |

## 三、重開條件（三條，皆外部）

| # | 條件 | 觸發後工作 |
|:-:|:--|:--|
| **R2** | `σ(Ξ⁰)` 直量落至 `≤ 0.1427 MeV`（3σ） | `15/4` 族可裁決性重判；跡律身份閘（有理身份需 `≲ 0.004`）重算 |
| **R3b** | M12 交 `t*` 之 `w` 來源 | 判 `t*` 是否 = 本 M 迹值之數據函數（十位相同之疑點） |
| **N2** | 任一記錄交 `α` 之**已註冊**結構 producer | 取代已判死之標籤層路線；須零新常數且預測閉合 |

非重開條件（明確排除）：更精密之 `B=5` 檢驗（已排除）、標籤層幾何重建（已判死）、迹律向粲扇區外推（已反證）。

## 四、交付台帳

入向 **81** 條（`target_pid=M13` 或 `ref` 含 `m13_`）**全部處理**；本階段出向回執含 M1（`coverage` 閘位、`S`）、M4（R4 三項）、M5（`δ` 通道）、M14（Q2／R1）、M15（`B−1`）、M20（`L5` 界面）、M12（跨記錄核）。

## 五、復現

```
cd main_problems/m13_flavour_orthogonality
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/01_*.py … 33_*.py   # 每支寫 data/run_NN_*.log
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/l2_independent_verify.py
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/l3_doc_crosscheck.py
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/18_audit_verify.py   # 跑兩次，cmp 應相同
```

`scripts/18` 之 `A4` 會逐支重跑並與 canonical log 逐 byte 比對 ⟹ 全鏈自檢不需人手排序。

## 六、封定聲明

本階段**推盡而無新結構**：內部可算之項已全數算出（含判死者），餘項之阻塞皆在**外部輸入**（量度精度、他記錄未註冊之 producer）。
依「推盡 ≠ 結論」之規矩，本 M 維持 `partial`；待上表任一條件落地再開。