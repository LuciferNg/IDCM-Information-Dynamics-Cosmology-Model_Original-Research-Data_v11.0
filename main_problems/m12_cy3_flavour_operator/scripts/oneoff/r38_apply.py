#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""一次性套用（R38）：docs/02／05／10 append 更正 ＋ 四件套升 R1–R38。"""
from __future__ import annotations
import pathlib as _pl
import re

ROOT = _pl.Path(__file__).resolve().parents[2]
assert ROOT.name == "m12_cy3_flavour_operator", ROOT

NOTE = """

---

## `C9` 重判更正（append，2026-12-01 R38；原文不動）

M11 `docs/15`（2026-12-01 01:02）更新 C9 判準：**嚴格 no-go 由 `5 of 8` 降為 `2 of 8`**；
`3` 條降級（`π±π⁰`、`Σ⁰−Σ⁺`、`Σ⁻−Σ⁺`）；符號封鎖 `0` 條。定量：`K` 通道需 `k ≥ 1.6496 × k₀`（仍嚴格）；
`Ξ` 通道 `1.0301 × k₀`（僅差 `3.0119%`，近開）。

| 本節原文之說法 | 更正後 |
|:--|:--|
| 「`8` 條中 `5` 條不可行」 | **`2 of 8`**（嚴格）；`3` 條降級 |
| 「`K⁺−K⁰`／`Σ⁰−Σ⁺` 屬符號類 ⟹ `em` 不能吸收」 | **收窄**：`Σ⁰−Σ⁺` 已降級 ⟹ `em` 不可吸收只餘 `K` 通道（嚴格）與 `Ξ` 通道（`3.01%` 之差） |

★ 判詞**不翻轉**（本檔主證據非 C9，見 `docs/54 §四`）；數值**零改動**。
★ 新立 `OP12`：`Σ` 通道 `em` 吸收可行性（須 M11 之箱容忍度）。
"""

for name in ("02_r1_domain_additivity.md", "05_r2b_resolution_density.md", "10_r3p2_frustration_gauge.md"):
    p = ROOT / "docs" / name
    s = p.read_text(encoding="utf-8").rstrip("\n")
    if "C9 重判更正（append，2026-12-01 R38" in s:
        print("skip", name)
        continue
    p.write_text(s + NOTE + "\n", encoding="utf-8")
    print("docs/%s +C9 更正" % name)

# ── README ───────────────────────────────────────────────────────────────
p = ROOT / "README.md"
t = p.read_text(encoding="utf-8")
t = t.replace("**R1–R37 完成**", "**R1–R38 完成**", 1)
anchor = [l for l in t.splitlines() if l.startswith("| `docs/53_")][0]
row = ("| `docs/54_r38_c9_rescope.md` | **R38 `C9` 重判受影響面 ＋ M1 `ε` 答覆**（`scripts/60` P1–P6／P2b，HARD FAIL 0）："
       "①`C9` 引用 `7` 處逐條定位（`docs/29` 之 C9 屬 O210 charter，無關）②`M11` 新版：嚴格 no-go **`2 of 8`**、`3` 條降級（含 `Σ⁰−Σ⁺`）、符號封鎖 `0`"
       "③本 M 立論**收窄**：`em` 不可吸收只餘 `K`（`1.6496×k₀`）與 `Ξ`（差 `3.0119%`，近開）；`Σ` 通道開放 ⟹ 新 `OP12`"
       "④數值零改動、判詞零翻轉⑤★M1 `ε` 三欄 → **N/A**（本 M 無 mode-set 身份宣稱，`docs/28 §101`「見證不作預言」）⑥P2 為**誠實 negative**（判準容差誤設，不改不放寬）| ✅ |")
assert row.count("|") == 4
t = t.replace(anchor, anchor + "\n" + row, 1)
p.write_text(t, encoding="utf-8")
print("README ok")

# ── final_result ─────────────────────────────────────────────────────────
p = ROOT / "final_result.md"
t = p.read_text(encoding="utf-8")
t = t.replace("**R1–R37 完成**", "**R1–R38 完成**", 1)
a = "## 驗證｜水位"
sec = """## R38 — `C9` 重判受影響面（2026-12-01）

`docs/54`／`scripts/60`（P1–P6 ＋ P2b；HARD FAIL 0，P2 誠實 negative）。

| 判 | 內容 | 結果 |
|:-:|:--|:--|
| **P1** | `C9` 引用掃描 | `7` 處定位；`docs/29` 之 C9 屬 O210 charter（無關） |
| **P2/P2b** | 比值算術核 | `(1.0301−1) = 3.0100%` vs 其報 `3.0119%` ⟹ **P2 FAIL（誠實 negative：容差誤設）**；P2b 證 `1.030119 → 1.0301` 純捨入 |
| **P3** | 重判範圍 | 嚴格 no-go **`2 of 8`**；`Σ⁰−Σ⁺` 降級 ⟹ `em` 不可吸收**只餘 `K`／`Ξ`**；`Σ` 通道開放 |
| **P4** | 下游 | 數值零改動、判詞零翻轉；新立 **`OP12`** |
| **P5** | M1 `ε` 欄 | 本 M **無** mode-set 身份宣稱 ⟹ `(k, 測度, ε)` 三欄 **N/A**（附出處） |

"""
assert t.count(a) == 1
t = t.replace(a, sec + a, 1)
t = re.sub(r"`docs/01–\d+`；`scripts/01–\d+`", "`docs/01–54`；`scripts/01–60`", t, count=1)
p.write_text(t, encoding="utf-8")
print("final_result ok")

# ── 01_problem_record ────────────────────────────────────────────────────
p = ROOT / "01_problem_record.md"
t = p.read_text(encoding="utf-8")
r37 = [l for l in t.splitlines() if l.startswith("| R37 |")][0]
r38 = ("| R38 | `docs/54` | `C9` 重判：嚴格 no-go `2 of 8`（`Σ⁰−Σ⁺` 降級）⟹ `em` 不可吸收只餘 `K`／`Ξ`；"
       "`Σ` 通道開放 → `OP12`；M1 `ε` 三欄 N/A（無 mode-set 宣稱）；數值零改動 |")
assert r38.count("|") == 4
t = t.replace(r37, r37 + "\n" + r38, 1)
t = t.replace("partial — R1–R37 完成", "partial — R1–R38 完成", 1)
p.write_text(t, encoding="utf-8")
print("01 ok")

# ── SESSION_START ────────────────────────────────────────────────────────
p = ROOT / "SESSION_START.md"
s = p.read_text(encoding="utf-8")
s = s.replace("## 狀態行（2026-11-30 晚）：**R1–R37 完成**",
              "## 狀態行（2026-12-01）：**R1–R38 完成**", 1)
s = s.rstrip("\n") + """

---

## R38 追加（2026-12-01）：`C9` 重判受影響面
- M11 新版：嚴格 no-go **`2 of 8`**、`3` 條降級（含 `Σ⁰−Σ⁺`）、符號封鎖 `0`
- 本 M 立論**收窄**：`em` 不可吸收只餘 `K`（需 `1.6496×k₀`）與 `Ξ`（差 `3.0119%`，近開）；**`Σ` 通道開放** → 新 `OP12`
- 數值零改動、判詞零翻轉；`docs/02`／`05`／`10` append 更正
- M1 之 `(k, 測度, ε)`：本 M **N/A**（無 mode-set 身份宣稱，`docs/28 §101`「見證不作預言」）
- P2 為**誠實 negative**（判準容差誤設），不改判準、不放寬
"""
p.write_text(s, encoding="utf-8")
print("SESSION_START ok")