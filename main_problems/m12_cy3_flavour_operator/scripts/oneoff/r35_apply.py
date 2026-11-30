#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""一次性套用（R35）：本記錄內 append 更正 ＋ 四件套同步。

用途：把 R35 之更正寫入 docs/47（R31）、docs/50（§九 措辭）及四件套。
安全性：一律「先讀入變數、後開寫」，避免 open("w") 截檔；只改本記錄目錄內檔案。
"""
from __future__ import annotations
import pathlib as _pl
import re
import sys

ROOT = _pl.Path(__file__).resolve().parents[2]
assert ROOT.name == "m12_cy3_flavour_operator", ROOT


def append(p: _pl.Path, block: str):
    s = p.read_text(encoding="utf-8").rstrip("\n")
    p.write_text(s + "\n" + block, encoding="utf-8")
    print("appended:", p.name, "→", len(p.read_text(encoding='utf-8').splitlines()), "行")


# ── 1) docs/47（R31 append 更正）────────────────────────────────────────────
append(ROOT / "docs" / "47_r31_m14_reply.md", """
---

## 十 R35 更正（append，2026-11-30；上列原文不動）

M14（11-27）交付定理級答案，本 M 已獨立核實（`scripts/57` P1／P2，`FAIL = 0`）：

| 項 | 本檔原判（R31） | R35 更正 |
|:--|:--|:--|
| **12 之出處** | `12 = |C1(A₅)| = V(Ico) = F₅(RH)` | **原生身份**：`12 = φ(90)/2 = dim_ℚ(ℚ(ζ₉₀)⁺)`＝**譜場次數**。核實：`φ(90) = 24`；`deg minpoly(2cos 4°) = 12`；`rank_ℚ{1, γ_1..γ_44} = 12`（`45×12` 矩陣，Chebyshev ＋ 模 minpoly 約化）。群幾何三計數降為**旁證** |
| **`3 = h11/12`** | 判死（理由 b／c／d） | **判死不變**；但**理由 (d) 撤回** —— 「36 之 9 因數中取 12 無選擇原理」不再成立（`12` 由譜場選出）。剩餘殺因 = **(b)** `h^{1,1}` 與場次數之間無連結算子；**(c)** `N_gen = B − 1 = 3` 已唯一 ⟹ 冗餘 |

★ 判詞淨效果：`3 = h11/12` 仍**不可註冊**，惟「12 無出處」之表述**永久作廢**。
★ 自查：本輪判準曾兩次修（域內餘式判定；`γ_44 ≡ 2 + c₁` 而非 `= 4` —— 88 站空間 與 90 站空間 慣例陷阱），原文留痕於 `scripts/57`。
""")

# ── 2) docs/50（§九 措辭更正）──────────────────────────────────────────────
append(ROOT / "docs" / "50_r34_handoff_processing.md", """
---

## 十 §九 措辭更正（append，2026-11-30；上列原文不動）

M23（11-30 12:24）指出：根 README **已列 M23**（行 261）。本輪唯讀實查確認該行存在
（`| M23 | 讀數來源結構 | （由 M20 docs/02 §十 發還；只開不推） | 已註冊 |`）⟹
**§九 之「未列 M23」及 11-21 handoff 內同句屬錯述**，成因是 `scripts/48` 於 11-21 該輪執行時該列尚未加入；
本輪重跑 `48` 已無 `P3 M23` 之 FAIL。

真問題（由 M23 界定）：該行**狀態字串過時**（`已註冊／只開不推` vs 實際 `partial + NG1′ + SC1`）。
本 M **不代改根 README**（scope 外），只回執並記錄。
""")

# ── 3) README ─────────────────────────────────────────────────────────────
p = ROOT / "README.md"
t = p.read_text(encoding="utf-8")
t = re.sub(r"(## 狀態: 🟡 partial — \*\*R1–R)\d+", r"\g<1>35", t, count=1)
anchor = [l for l in t.splitlines() if l.startswith("| `docs/50_")][0]
row = ("| `docs/51_r35_upstream_reconciliation.md` | **R35 上游七條入向核實**（`scripts/57` P1–P6 全 PASS）："
       "★ M14 定理核實 —— `dim_ℚ span{1,γ_1..γ_44} = φ(90)/2 = 12`（`rank_ℚ = 12`，精確）⟹ 12 有**原生譜場身份**，"
       "R31 理由 (d) 撤回（`3 = h11/12` 仍死，殺因只剩無算子＋`B−1` 冗餘）；"
       "M21 W1 對本 M 不適用（無 sector 讀法）；M27 Δ／mod 3 約束零影響（登錄 `OP9` 附註）；"
       "M23 更正本 M「缺列」錯述；M20 已採 R27 σ，新立 `OP11`（禁帶「內含 0」語義） | ✅ |")
assert row.count("|") == 4, row.count("|")
t = t.replace(anchor, anchor + "\n" + row, 1)
p.write_text(t, encoding="utf-8")
print("README ok")

# ── 4) final_result ──────────────────────────────────────────────────────
p = ROOT / "final_result.md"
t = p.read_text(encoding="utf-8")
t = re.sub(r"(\*\*R1–R)\d+( 完成\*\*)", r"\g<1>35\g<2>", t, count=1)
a = "## 驗證｜水位"
sec = """## R35 — 上游七條入向核實（2026-11-30）

`docs/51`／`scripts/57`（P1–P6 全 PASS）。入向 **18 → 25**。

| 判 | 內容 | 結果 |
|:-:|:--|:--|
| **P1/P2** | M14 定理：`dim_ℚ span{1,γ_1..γ_44} = φ(90)/2` | `φ(90)=24` ⟹ `12`；`deg minpoly(2cos 4°) = 12`；`rank_ℚ = 12` ⟹ **成立** |
| **P3** | 三條自洽 | `γ_44 ≡ 2 + c₁`；`γ_n+γ_{45−n} = 4`；`c₁` 與 M14 差 `2.6e−20` |
| **P4** | `/88` 場次數提醒 | `φ(88)/2 = 20`；本 M 從未宣稱 `dim 40`（0 命中）⟹ 不需【待核】 |
| **P5** | M21 W1（Galois sector 障礙） | 障礙成立（`m=36` 反例 `13↦39`），但本 M **無** sector `{1..m}` 讀法 ⟹ **不適用** |
| **P6** | M27 Δ／mod 3 約束 | 本 M 零用法 ⟹ 零下游影響；登錄 `OP9` 附註 |

**R31 更正**：`12` 之出處升級為**譜場次數** `φ(90)/2`（群幾何三計數降旁證）；`3 = h11/12` **仍判死**，但理由 (d) 撤回，殺因只剩 (b) 無連結算子 ＋ (c) `B−1` 冗餘。
**殘留**：`OP9` 增量化要求（斜率 `−0.747`、Δ 三約束）；新立 **`OP11`**（禁帶「內含 0」語義待 M20 澄清）。

"""
assert t.count(a) == 1
t = t.replace(a, sec + a, 1)
t = re.sub(r"`docs/01–\d+`；`scripts/01–\d+`", "`docs/01–51`；`scripts/01–57`", t, count=1)
p.write_text(t, encoding="utf-8")
print("final_result ok")

# ── 5) 01_problem_record ────────────────────────────────────────────────
p = ROOT / "01_problem_record.md"
t = p.read_text(encoding="utf-8")
r34 = [l for l in t.splitlines() if l.startswith("| R34 |")][0]
r35 = ("| R35 | `docs/51` | 上游七條入向核實：M14 定理 `dim_ℚ = φ(90)/2 = 12` 成立（`rank_ℚ = 12`）⟹ 12 有原生譜場身份、"
       "R31 理由 (d) 撤回；M21 W1 不適用；M27 約束零影響；M23 更正「缺列」錯述；M20 σ 已採；新立 `OP11` |")
assert r35.count("|") == 4
t = t.replace(r34, r34 + "\n" + r35, 1)
t = re.sub(r"(🟡 \*\*狀態：partial — R1–R)\d+", r"\g<1>35", t, count=1)
p.write_text(t, encoding="utf-8")
print("01 ok")

# ── 6) SESSION_START ───────────────────────────────────────────────────
p = ROOT / "SESSION_START.md"
s = p.read_text(encoding="utf-8")
s = re.sub(r"(## 狀態行（[^）]*）：\*\*R1–R)\d+", r"\g<1>35", s, count=1)
if "OP11" not in s:
    s = s.rstrip("\n") + """

---

## 殘留增量（R35，2026-11-30；`docs/51 §七`）
- `OP9` 增量化要求：可達集須沿**斜率 `−0.747`**（M20）；**Δ 標籤三約束**（先合併 `σ`-對／禁 `mod 3` 殘差／三分存在≠可選出）
- `OP10` 不變（待 M20 澄清載體宇稱類）
- **`OP11`（新）**：`ρ_d` 禁帶 `(48/119, 138/329)`「內含 0」之語義待 M20 澄清
- **R31 之 12**：已升級為**譜場次數** `φ(90)/2 = 12`；`3 = h11/12` 仍判死，殺因只剩無連結算子 ＋ `B−1` 冗餘
"""
    p.write_text(s, encoding="utf-8")
print("SESSION_START ok")
sys.exit(0)