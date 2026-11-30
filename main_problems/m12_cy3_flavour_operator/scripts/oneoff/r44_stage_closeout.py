#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""一次性套用：階段性 closeout（R1–R43）四件套同步 ＋ README docs/60 列。"""
from __future__ import annotations
import pathlib as _pl
import re

ROOT = _pl.Path(__file__).resolve().parents[2]
assert ROOT.name == "m12_cy3_flavour_operator", ROOT

# ── README ───────────────────────────────────────────────────────────────
p = ROOT / "README.md"
t = p.read_text(encoding="utf-8")
if "docs/60_stage_closeout" not in t:
    anchor = [l for l in t.splitlines() if l.startswith("| `docs/59_")][0]
    row = ("| `docs/60_stage_closeout.md` | **階段性 closeout（`partial`）**：四數（`15` FAIL 0／301 行／A3 64×2；`28` C1–C5=0；"
           "`55` A1–A7 PASS＋真孤兒 0；`47` FAIL 0；`48` 55/55；`L3` 未溯源 0；`L2` 14/14）；"
           "凍結結論 9 項（含 `ρ_d ≡ 2Σ/Ξ − 1`、σ 地板 `0.010990675`、`OP10` closed-dead、`OP12` scoped no-go）；"
           "重啟觸發器 5 條；邊界 4 條 | ✅ |")
    assert row.count("|") == 4
    t = t.replace(anchor, anchor + "\n" + row, 1)
t = t.replace("## 狀態: 🟡 partial — **R1–R43 完成**",
              "## 狀態: 🟡 partial — **R1–R43 完成 ＋ 階段性 closeout（2026-12-01）**", 1)
p.write_text(t, encoding="utf-8")
print("README ok")

# ── final_result ─────────────────────────────────────────────────────────
p = ROOT / "final_result.md"
t = p.read_text(encoding="utf-8")
if "## 階段性 Closeout（2026-12-01）" not in t:
    a = "## 驗證｜水位"
    sec = """## 階段性 Closeout（2026-12-01）

**判**：`partial`（不 close、不裁決）；依據 = 四數全綠（`docs/60 §一`）。

| 凍結結論 | 值 |
|:--|:--|
| `ρ_d` 定義 | `ρ_d ≡ 2Σ/Ξ − 1`（兩質量差） |
| σ 地板 | `σ_ρd ≥ 0.010990675` ⟹ 最大可達格點比 `4.0748`；close 觸發器 `0.005` **結構不可達** |
| `OP1` 精度需求 | `σ_Ξ ≤ 0.025792`（`8.216×`；原 `3.6724×` 低估 `1.324×`） |
| 整數縮放律 | `ρ_d(k) = k(1+ρ_d) − 1` ⟹ 只容 `k = 1`；`85/41` 需 `k = 2.189642 ∉ ℤ` |
| `12` 之身份 | `φ(90)/2 = 12`（`rank_ℚ = 12` 精確） |
| `OP10` | **closed-dead** |
| `OP12` | **`Σ` 存貨內 scoped no-go（聯合）**；四層判詞 |
| 跨記錄識別 | M11 `U_max` ≡ 本 M 箱 `hi`（`10/9`、`11/9`、`10/9`） |

**重啟觸發器**：① 新算子／新載體落地 ② `σ_Ξ ≤ 0.025792` 且 `σ_Σ` 不惡化 ③ 味→幾何指派或非單調核入 corpus ④ M4 `Q5-c` 裁定 ⑤ close 觸發器 ② 重訂（須調律者裁定）。

"""
    assert t.count(a) == 1
    t = t.replace(a, sec + a, 1)
p.write_text(t, encoding="utf-8")
print("final_result ok")

# ── 01_problem_record ────────────────────────────────────────────────────
p = ROOT / "01_problem_record.md"
t = p.read_text(encoding="utf-8")
if "## 九 階段性 closeout" not in t:
    t = t.rstrip("\n") + """

---

## 九 階段性 closeout（append，2026-12-01；上列原文不動）

- **判**：`partial`（不 close、不裁決）；四數全綠（`docs/60 §一`）
- **凍結**：`ρ_d ≡ 2Σ/Ξ − 1`｜σ 地板 `0.010990675`（觸發器 `0.005` 不可達）｜`OP1` 需 `σ_Ξ ≤ 0.025792`｜
  整數縮放律只容 `k=1`｜`12 = φ(90)/2`｜`OP10` closed-dead｜`OP12` Σ 存貨內 scoped no-go｜`U_max ≡` 箱 `hi`
- **重啟觸發器**：新載體落地／`σ_Ξ ≤ 0.025792`／味→幾何指派或非單調核／M4 `Q5-c` 裁定／觸發器 ② 重訂
- **邊界**：未造新載體；未改他 M 檔；未依賴 `k₀`／`a₀` 數值；未執行 git
"""
p.write_text(t + "\n", encoding="utf-8")
print("01 ok")

# ── SESSION_START ────────────────────────────────────────────────────────
p = ROOT / "SESSION_START.md"
s = p.read_text(encoding="utf-8")
if "階段性 closeout" not in s.split("## 狀態行")[-1][:400]:
    s = s.replace("## 狀態行（2026-12-01）：**R1–R43 完成**",
                  "## 狀態行（2026-12-01）：**R1–R43 完成 ＋ 階段性 closeout（`partial`）**", 1)
    s = s.rstrip("\n") + """

---

## 階段性 closeout（2026-12-01）

判 `partial`（不 close、不裁決）。四數：`15` FAIL 0／301 行／A3 64×2｜`28` C1–C5 = 0｜`55` A1–A7 PASS＋真孤兒 0｜
`47` FAIL 0｜`48` 55/55｜`L3` 未溯源 0｜`L2` 14/14。

凍結 9 項、重啟觸發器 5 條、邊界 4 條 —— 詳 `docs/60_stage_closeout.md`。
**日後有新結構（新算子／新載體／味→幾何指派／非單調核）才續推。**
"""
p.write_text(s + "\n", encoding="utf-8")
print("SESSION_START ok")