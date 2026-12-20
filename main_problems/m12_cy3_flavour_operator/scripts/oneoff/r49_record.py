#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""R48 記錄化：docs/61 append、N_d 更正 append、01/final_result 加列、四件套升 R1–R48。"""
from __future__ import annotations
import pathlib as _pl

ROOT = _pl.Path(__file__).resolve().parents[2]
assert ROOT.name == "m12_cy3_flavour_operator", ROOT

# ── docs/61 append ───────────────────────────────────────────────────────
p = ROOT / "docs" / "61_r44_inbound_processing.md"
s = p.read_text(encoding="utf-8").rstrip("\n")
if "## 載體算術判準（append，2026-12-04 R48" not in s:
    p.write_text(s + """

---

## 載體算術判準（append，2026-12-04 R48；原文不動）

M27 `docs/12`（T-A11）與 `docs/13`（T-A12）之獨立重算：`scripts/68_r48_carrier_arithmetic.py`（P1–P7 全 PASS）。

### 一 T-A11：`3 ∣ |G| ⟺ G 有 3 階元素`（Cauchy）

| 類 | 載體 | `|G|` | `3 ∣ |G|` | 3 階元素 |
|:--|:--|:-:|:-:|:--|
| 環 | `ℤ₄₄`／`ℤ₈₈`／`D₄₄`／`D₈₈`／`Aut(ℤ/44)`／`Aut(ℤ/88)` | 44／88／88／176／20／40 | **皆 ∤** | **無（算術禁止）** |
| 非環 | `ℤ₉₀` | 90 | ✓ | `{30, 60}` |
| 非環 | `Aut(ℤ/90) = (ℤ/90)^×` | 24 | ✓ | `{31, 61}`（階恰 3） |
| 非環 | `A₅` | 60 | ✓ | 20 個（Sylow-3 = 10，直接窮舉） |

**★商障礙（機核互證）**：`|A₅| = 60`、對合 15、加單位元 16 ⟹ `60 − 16 = 44`；
且 `Σ_irrep d(d−1) = 0+6+6+12+20 = 44` ⟹ **兩式一致**（`N_d = 44`）。
⟹ `3 ∤ 44` ⟹ 44-環係 `A₅`（含 3）之**有損商像**，「44-環無 3」係**結構必然**，非未找到。

### 二 T-A12：分級係 torsor

`(ℤ/3)^1335` 自由且傳遞 ⟹ 分級集係 torsor；`3^1335 ≈ 10^636.957`（位數 **637**，與 M27 一致）。
`A₅` 之 Sylow-3 = 10、共軛傳遞 ⟹ 亦無典範生成子。
⟹ **「分級（世代）」不可能由載體對稱「自動」選出**，與 T-A10（`1335` 軌）互補：兩者皆指向「存在 ≠ 唯一」。

### 三 判詞（範圍嚴守）

- `3` 階元素 **≠** 三代扇區；T-A11／T-A12 **不構成任何 `N_gen` 指派**
- 本記錄之 `3` 來源仍為 `B − 1 = N_c`（外部計數身份），**不觸及** T-A12
- 若日後要由對稱自動得三代，已證不可能 ⟹ 必須明示「選擇機制屬外部輸入」或「指標定理」
- 登錄為 `OP9` **設計約束**：①任何三階構造先用 `3 ∣ |G|` 篩載體 ②若用 `A₅` 須顯式證明不經 `Σd(d−1)` 商化 ③`90`-鏈 `ℤ₃` 與等分皆備但缺選出機制

### 四 `N_d` 誤寫之更正（M31 S15 指出，本 M 接受）

本記錄三處寫 `N_d = 88` 屬**誤寫**；正典為 **`N_d = 44`、`N = 88 = 2N_d`**。機核三路自洽：

| 檢 | 值 |
|:--|:--|
| `Σ_{1..44} 4sin²(πn/88)` | `90.0`（偏差 `1.47e−39`，dps 40） |
| `B(N_d+1)/2 = 4·45/2` | `90` |
| `C(N_d,2) = C(44,2)` | `946` |

三處誤寫位置：`01_problem_statement.md` L38／L46、`01_problem_record.md` L14 —— 已於各檔 append 更正（**原文不動**）。
""", encoding="utf-8")
    print("docs/61 +R48")

# ── N_d 更正 append ──────────────────────────────────────────────────────
NOD = """

---

## `N_d` 標記更正（append，2026-12-04 R48；上列原文不動）

上列第 %s 行所述 `N_d = 88` 屬**誤寫**。正典：**`N_d = 44`**、**`N = 88 = 2N_d`**。

三路機核自洽（`scripts/68_r48_carrier_arithmetic.py` P6）：

- `Σ_{n=1..44} 4sin²(πn/88) = 90.0`（偏差 `1.47e−39`，dps 40）⟹ 環鏈長度 `N = 88`、站數 `N_d = 44`
- `B(N_d+1)/2 = 4·45/2 = 90` ⟹ 與 `Σγ = 90` 一致
- `C(N_d,2) = C(44,2) = 946`（T-A10／T-A12 之價對數）

來源：M31 `docs/17`（S15 配對表鏡像）指出；本 M 已獨立重算確認。閱讀上列時，凡 `N_d = 88` 一律讀作 `N = 88`。
"""

for name, ln in (("docs/01_problem_statement.md", "38／46"), ("01_problem_record.md", "14")):
    p = ROOT / name
    s = p.read_text(encoding="utf-8").rstrip("\n")
    if "`N_d` 標記更正（append，2026-12-04 R48" in s:
        print("skip", name)
        continue
    p.write_text(s + (NOD % ln), encoding="utf-8")
    print("%s +N_d 更正" % name)

# ── 01 加列 ──────────────────────────────────────────────────────────────
p = ROOT / "01_problem_record.md"
t = p.read_text(encoding="utf-8")
if "| R48 |" not in t:
    r47 = [l for l in t.splitlines() if l.startswith("| R47 |")][0]
    r48 = ("| R48 | `docs/61` §載體／`scripts/68_r48_carrier_arithmetic` | M27 T-A11＋T-A12 獨立核：環類 6 項 `3∤ord(G)`（算術禁止）、"
           "`Aut(ℤ/90)` 3 階 `{31,61}`、`A₅` 3 階 20／Sylow-3 10；★商障礙 `Σd(d−1) = 60−16 = 44`；"
           "T-A12 分級 torsor（`3^1335`，位數 637）；M31 S15 → `N_d = 44`、`N = 88 = 2N_d`（三處誤寫已 append 更正） |")
    assert r48.count("|") == 4
    t = t.replace(r47, r47 + "\n" + r48, 1)
t = t.replace("partial — R1–R47 完成", "partial — R1–R48 完成", 1)
p.write_text(t, encoding="utf-8")
print("01 +R48")

# ── final_result ─────────────────────────────────────────────────────────
p = ROOT / "final_result.md"
t = p.read_text(encoding="utf-8")
if "## R48 —" not in t:
    a = "## 驗證｜水位"
    sec = """## R48 — M27 T-A11／T-A12 與 `N_d` 更正（2026-12-04）

`scripts/68_r48_carrier_arithmetic.py`（P1–P7 全 PASS；P2／P5 之判準書寫錯誤已明文記錄、另立 P2b／P5b）。

| 判 | 內容 |
|:-:|:--|
| **P1** | Cauchy：環類 6 載體（44／88／88／176／20／40）`3 ∤ |G|` ⟹ **算術禁止**；非環（90／24／60）皆 `3 ∣` |
| **P2b** | `Aut(ℤ/90) = (ℤ/90)^×`：`φ(90) = 24`，階恰 3 者 `{31, 61}` |
| **P3** | `A₅`：3 階 20、對合 15、Sylow-3 = 10（直接窮舉） |
| **P4** | ★商障礙：`Σ_irrep d(d−1) = 44` 且 `60 − (15+1) = 44` ⟹ 「44-環無 3」係**結構必然** |
| **P5b** | T-A12：`3^1335` 位數 **637**；分級集係 torsor ⟹ **無典範元** |
| **P6** | `Σ_{1..44} 4sin²(πn/88) = 90`（偏 `1.47e−39`）⟹ **`N_d = 44`**、`N = 88 = 2N_d` |

**`N_d` 更正**：`01_problem_statement` L38／L46 與 `01_problem_record` L14 之 `N_d = 88` 屬誤寫，已 append 更正（原文不動）。

"""
    assert t.count(a) == 1
    t = t.replace(a, sec + a, 1)
t = t.replace("R1–R47 完成", "R1–R48 完成")
p.write_text(t, encoding="utf-8")
print("final_result +R48")

for name in ("README.md", "SESSION_START.md"):
    p = ROOT / name
    s = p.read_text(encoding="utf-8").replace("R1–R47 完成", "R1–R48 完成")
    p.write_text(s, encoding="utf-8")
    print("%s -> R1–R48" % name)

p = ROOT / "SESSION_START.md"
s = p.read_text(encoding="utf-8").rstrip("\n")
if "## R48 追加" not in s:
    p.write_text(s + """

---

## R48 追加（2026-12-04）：M27 T-A11／T-A12 ＋ `N_d` 更正
- **T-A11**：`3 ∣ |G| ⟺ 3 階元素存在`；環類 6 載體全 `3∤` ⟹ **算術禁止**；★商障礙 `Σd(d−1) = 60−16 = 44` ⟹「44-環無 3」係結構必然
- **T-A12**：分級集係 torsor（`3^1335`，位數 637）⟹ 分級不可由載體對稱自動選出
- 兩者僅作 `OP9` 設計約束，**不構成 `N_gen` 指派**（`3` 來源仍為 `B−1 = N_c`）
- **`N_d` 更正**（M31 S15）：正典 `N_d = 44`、`N = 88 = 2N_d`；三處誤寫已 append 更正，原文不動
""", encoding="utf-8")
    print("SESSION_START +R48")