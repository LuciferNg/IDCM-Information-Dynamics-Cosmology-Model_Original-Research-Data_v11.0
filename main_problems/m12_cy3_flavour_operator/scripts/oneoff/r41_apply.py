#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""一次性套用（R41）：docs/01／02 三類 M7 措辭更正 ＋ 四件套升 R1–R41。"""
from __future__ import annotations
import pathlib as _pl
import re

ROOT = _pl.Path(__file__).resolve().parents[2]
assert ROOT.name == "m12_cy3_flavour_operator", ROOT

N01 = """

---

## 十一 M7 範圍更新（append，2026-12-01 R41；原文不動）

- `docs/01` L31 之「缺『標籤層 → 譜量』之橋」⟹ M7 已由「缺」升為 **no-go 已證**（其 `docs/33`）：
  (a) 味→模指派需 `log₂6 = 2.5849625` bit 外部信息；(b) 新係數需 `1` 個新有量綱常數 ⟹ **兩途皆封**。
- 對本記錄之意涵：造橋之工作**必要性更硬**（非可選）；本 M 之 `T-R1-1`（`F̂` 必為標籤⊗度規混合算子）之否定側**加強**。
"""

N02 = """

---

## 十一 M7 三處範圍更新（append，2026-12-01 R41；§一–§十 原文不動）

| `#` | 原引 | M7 更新 | 本節更正後讀法 |
|:-:|:--|:--|:--|
| ① | §3.4／`G` 列引 M7 `docs/15 §十一`：M2「無束縛能槽位」由**定理級**降為**定義級** | **部分回正**：M2（2026-11-22）裁「依據 = M2 交換律（**結構級**）」，M7 記於其 `docs/15 §十二` | 「**交換律結構級**（前提：M2 採字面讀法）」；本 §3.4 之判詞**不變**（加性前提仍屬 M2） |
| ② | L7／L92／L113／L268 引 M7 `docs/27 §2.4`：**缺**「標籤層 → 譜量」橋 | 升為 **no-go 已證**（M7 `docs/33`）：(a) 味→模指派 `S₃` 軌道 `6`、穩定子平凡 ⟹ 需 `log₂6 = 2.5849625` bit 外部信息；(b) 新係數需 `1` 個新有量綱常數 ⟹ 兩途皆封 | 「**橋缺失已證 no-go（兩途皆封）**」⟹ `T-R1-1` 否定側**加強** |
| ③ | L164 引 M7 `docs/15 §九.2`：FH 導數**唔係** IDCM 內在量（譜離散） | 已補**顯式證明**（M7 `docs/35`）：質量式不含 `m_q` ⟹ `∂M/∂m_q ≡ 0`；態空間 `2^44 = 1.7592e13` 有限 ⟹ 無連續參數 | 「**已證**：`∂M/∂m_q ≡ 0` 且態空間有限」⟹ 與本 §3.1 之定義層處理**同向** |

★ 本檔一切數值與判詞**不變**；三項皆屬引述層之強度升級（①為回正，②③為加強）。
"""

for name, note in (("01_problem_statement.md", N01), ("02_r1_domain_additivity.md", N02)):
    p = ROOT / "docs" / name
    s = p.read_text(encoding="utf-8").rstrip("\n")
    if "M7 範圍更新（append，2026-12-01 R41" in s or "M7 三處範圍更新（append，2026-12-01 R41" in s:
        print("skip", name)
        continue
    p.write_text(s + note + "\n", encoding="utf-8")
    print("docs/%s +M7 更正" % name)

# README
p = ROOT / "README.md"
t = p.read_text(encoding="utf-8")
t = t.replace("**R1–R40 完成**", "**R1–R41 完成**", 1)
anchor = [l for l in t.splitlines() if l.startswith("| `docs/56_")][0]
row = ("| `docs/57_r41_umax_and_m7.md` | **R41 M11 硬界 ≡ 本 M 箱端點；M7 三處範圍更新**（`scripts/63` P1–P6＋P3b，HARD FAIL 0）："
       "①★**跨記錄識別**：M11 `U_max`（`10/9`、`11/9`、`10/9`）**逐位等於**本 M R39 箱 `hi` 端點 ⟹ 可達上界即箱正端點"
       "②Σ 三通道 `t` = `0.599502`／`0.189962`／`0.789464`，`t/U_max` = `0.5396`／`0.1554`／`0.7105` ⟹ 皆 `t < U_max`「**無條件**未被排除」"
       "③硬 no-go 僅 `K`（`1.649631×k₀`）與 `Ξ`（`1.03011871×k₀`，`t/U_max−1 = 3.011871%` 精確）"
       "④跨格 `3.3` 倍 = `10/3` 精確⑤**層級分離**：硬界（無條件）vs 格內（`C2` 之 `Σ⁻−Σ⁺`）不得互證⑥M7：`§十一`回正為「交換律結構級」、`§2.4` 升「no-go 已證（兩途皆封）」、`§九.2` 補顯式證明⟹`T-R1-1` 否定側**加強**⑦數值零改動 | ✅ |")
assert row.count("|") == 4
t = t.replace(anchor, anchor + "\n" + row, 1)
p.write_text(t, encoding="utf-8")
print("README ok")

# final_result
p = ROOT / "final_result.md"
t = p.read_text(encoding="utf-8")
t = t.replace("**R1–R40 完成**", "**R1–R41 完成**", 1)
a = "## 驗證｜水位"
sec = """## R41 — M11 硬界 ≡ 箱端點；M7 三處更新（2026-12-01）

`docs/57`／`scripts/63`（HARD FAIL 0；P3 誠實 negative）。

| 判 | 內容 | 結果 |
|:-:|:--|:--|
| **P1** | 跨記錄識別 | M11 `U_max`（`10/9`、`11/9`、`10/9`）**逐位等於**本 M 箱 `hi` ⟹ 可達上界 = 箱正端點 |
| **P2** | `Σ` 三通道 | `t` = `0.599502`／`0.189962`／`0.789464`；`t/U_max` = `0.5396`／`0.1554`／`0.7105` ⟹ 皆 `t < U_max`「無條件未被排除」 |
| **P3/P3b** | 硬 no-go | 僅 `K`（`1.649631×k₀`）、`Ξ`（`1.03011871×k₀`；`t/U_max−1 = 3.011871%`）；P3 容差誤設 ⟹ 誠實 negative，P3b 以精確 `k` 反核一致 |
| **P4** | 跨格 `3.3` | `U(C3)/U(C5) = 10/3 = 3.333333` 精確 |
| **P5** | 層級分離 | 硬界（無條件）與格內（`C2` `Σ⁻−Σ⁺`）不得互相否證；`OP12` 分兩層書寫 |
| **P6** | M7 三處 | `§十一` → 「交換律結構級（前提：M2 採字面讀法）」；`§2.4` → 「no-go 已證（`log₂6` bit／1 新常數，兩途皆封）」；`§九.2` → 已補顯式證明 ⟹ `T-R1-1` 否定側**加強** |
| **P7** | 數值 | 零改動 |

"""
assert t.count(a) == 1
t = t.replace(a, sec + a, 1)
t = re.sub(r"`docs/01–\d+`；`scripts/01–\d+`", "`docs/01–57`；`scripts/01–63`", t, count=1)
p.write_text(t, encoding="utf-8")
print("final_result ok")

# 01_problem_record
p = ROOT / "01_problem_record.md"
t = p.read_text(encoding="utf-8")
r40 = [l for l in t.splitlines() if l.startswith("| R40 |")][0]
r41 = ("| R41 | `docs/57` | M11 `U_max` ≡ 本 M 箱 `hi`（跨記錄逐位吻合）；Σ 三通道 `t/U_max` = `0.5396`／`0.1554`／`0.7105` ⟹ 無條件未被排除；"
       "硬 no-go 僅 `K`／`Ξ`；跨格 `3.3` = `10/3`；層級分離（硬界 vs 格內）；M7 三處更正（`T-R1-1` 否定側加強）；數值零改動 |")
assert r41.count("|") == 4
t = t.replace(r40, r40 + "\n" + r41, 1)
t = t.replace("partial — R1–R40 完成", "partial — R1–R41 完成", 1)
p.write_text(t, encoding="utf-8")
print("01 ok")

# SESSION_START
p = ROOT / "SESSION_START.md"
s = p.read_text(encoding="utf-8")
s = s.replace("## 狀態行（2026-12-01）：**R1–R40 完成**",
              "## 狀態行（2026-12-01）：**R1–R41 完成**", 1)
s = s.rstrip("\n") + """

---

## R41 追加（2026-12-01）：M11 硬界 ≡ 箱端點；M7 三處更新
- **跨記錄識別**：M11 `U_max`（`10/9`、`11/9`、`10/9`）**逐位等於**本 M R39 箱 `hi` ⟹ 可達上界即箱正端點
- Σ 三通道 `t` = `0.599502`／`0.189962`／`0.789464`，`t/U_max` = `0.5396`／`0.1554`／`0.7105` ⟹ **無條件未被排除**
- 硬 no-go 僅 `K`（`1.649631×k₀`）與 `Ξ`（`1.03011871×k₀`，`3.011871%` 精確）；跨格 `3.3` 倍 = `10/3`
- **層級分離**：硬界（無條件）vs 格內（`C2` `Σ⁻−Σ⁺`）不得互證；`OP12` 分兩層
- M7：`§十一` 回正「交換律結構級」、`§2.4` 升「no-go 已證」、`§九.2` 補顯式證明 ⟹ `T-R1-1` 否定側**加強**
"""
p.write_text(s, encoding="utf-8")
print("SESSION_START ok")