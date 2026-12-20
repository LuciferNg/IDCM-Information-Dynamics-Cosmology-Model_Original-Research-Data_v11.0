#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""一次性套用（R44）：鏈名標註 append（21 份）＋ docs/56 三格收窄 ＋ docs/59 措辭 ＋ 四件套 R1–R44。"""
from __future__ import annotations
import json
import pathlib as _pl
import re

ROOT = _pl.Path(__file__).resolve().parents[2]
assert ROOT.name == "m12_cy3_flavour_operator", ROOT
DATA = json.loads((ROOT / "data" / "66_r44_inbound_processing.json").read_text(encoding="utf-8"))
rows = DATA["chainless_docs"]

RING = {"12_full_chain_audit.md"}
DIRI = {"36_r23_z4_sector_kernels.md"}
BOTH = {"34_r21_omega_identity.md", "35_r22_omega_ledger.md"}

for name, line in rows:
    p = ROOT / "docs" / name
    s = p.read_text(encoding="utf-8").rstrip("\n")
    if "鏈名標註（R44" in s:
        print("skip", name)
        continue
    if name in RING:
        body = ("本文 γ 之鏈名：**除數 88／環鏈正典**（檔內 `Σγ = 90`）。"
                "首次 γ 出現於第 %d 行。" % line)
    elif name in DIRI:
        body = ("本文 γ 之鏈名：**除數 90／Dirichlet／`Σγ = 88`**（檔內明示「此 `/90` 約定」）。"
                "首次 γ 出現於第 %d 行。" % line)
    elif name in BOTH:
        body = ("本文 γ **雙鏈並用**：錨為 `Σγ = 90`（除數 88／環鏈）；`/90` 之約定段落另屬除數 90／Dirichlet。"
                "首次 γ 出現於第 %d 行。" % line)
    else:
        body = ("本文 γ 屬**引用型**（僅作符號引用，鏈名繼承其來源文檔）；本記錄正典鏈名對照見 "
                "`docs/61_r44_inbound_processing.md §七`。首次 γ 出現於第 %d 行。" % line)
    p.write_text(s + "\n\n---\n\n> **鏈名標註（R44，2026-12-04，回應 M31）**：" + body + "\n", encoding="utf-8")
    print("docs/%s +鏈名標註" % name)

# ── docs/56 三格收窄 ─────────────────────────────────────────────────────
p = ROOT / "docs" / "56_r40_grid_condition.md"
s = p.read_text(encoding="utf-8").rstrip("\n")
if "格表收窄為三格（append，2026-12-04 R44" not in s:
    p.write_text(s + """

---

## 格表收窄為三格（append，2026-12-04 R44；原文不動）

M4 已於其 `docs/52 §H6` 裁：`H2` 之 `S` 係自由因子、屬 `(0,1]`，**非** `S ≡ 1`；主張 `S ≡ 1` 須先導出 self 類等效距離。
M11 據此（`docs/16`）收格為：

| 格 | 內容 | 硬 no-go |
|:-:|:--|:-:|
| `C1` | 自項自由 ＋ 全域單一重疊 | `5 of 8` |
| `C2` | 每強子一重疊 | `3 of 8` |
| `C3` | 逐對權 | `2 of 8` |
| `C4`–`C6` | 自項精確（含 `S ≡ 1`） | **凍結（不可用）** |

⟹ 本記錄**不再引用 `7 of 8`**（該值隱含 `S ≡ 1`）；只餘粒度一軸，`Σ` 三通道之聯合判詞不變。
逃逸不等式仍為唯一出路（`2·w(u,u) < w(u,s₁)+w(u,s₂)`），且需味→幾何指派（三處皆禁）。
""", encoding="utf-8")
    print("docs/56 +三格收窄")

# ── docs/59 措辭精確化 ───────────────────────────────────────────────────
p = ROOT / "docs" / "59_r43_escape_impossible.md"
s = p.read_text(encoding="utf-8").rstrip("\n")
if "scoped no-go 之讀法精確化（append，2026-12-04 R44" not in s:
    p.write_text(s + """

---

## scoped no-go 之讀法精確化（append，2026-12-04 R44；原文不動）

M11 `docs/20`（R4-D 交叉檢定，8/8 PASS）：以其新儀器檢 R4-D 之**強制 `em`** 三值
（`−0.079999`、`−1.614999`、`−1.694998 MeV`），四格（free／exact × uniform／pair）**全可容**；
而**實測 `E_ch`** 之同三通道在均勻重疊下**聯合不可行**。

⟹ 本記錄 `§四` 之 scoped no-go 應讀作：

> **「實測 `em` 集與正核類不相容」**，**不是**「`Σ` 通道之算子不存在」。

即：`Σ` 通道之算子模型未被本 no-go 否證；被否證者為「以實測 `em` 值為輸入之可行性」。
日後若造出 `Σ` 三通道之 `em`，只需檢其是否落 M11 `data/21` 之四格即可判其與電荷結構相容與否。
""", encoding="utf-8")
    print("docs/59 +措辭精確化")

# ── 四件套 ───────────────────────────────────────────────────────────────
p = ROOT / "README.md"
t = p.read_text(encoding="utf-8")
t = t.replace("**R1–R43 完成", "**R1–R44 完成", 1)
if "docs/61_r44_inbound_processing" not in t:
    anchor = [l for l in t.splitlines() if l.startswith("| `docs/60_")][0]
    row = ("| `docs/61_r44_inbound_processing.md` | **R44 入向處理（31 條 → 待承接 0）**（`scripts/66` P1–P8 全 PASS）："
           "①M20 L5 相容（差 `2.11e−9`）②M13 迹和 0.6974%③`15/4` 需 `σ ≤ 1/120` < 地板 ⟹ 永久不可辨"
           "④`corr −0.99635` 反解 `σ_t` 差 0.0004% ⟹ 基底誘發⑤M7 `c₀ = 1889/90` 係數成立（`M₀ = 27.900915`）"
           "⑥M21 維數自洽⑦M26 `52.252367` bit⑧鏈名普查 21 份。**落地三項**：`OP11` 結案、`docs/56` 收三格、`docs/59` 措辭精確化 | ✅ |")
    assert row.count("|") == 4
    t = t.replace(anchor, anchor + "\n" + row, 1)
p.write_text(t, encoding="utf-8")
print("README ok")

p = ROOT / "final_result.md"
t = p.read_text(encoding="utf-8")
t = t.replace("**R1–R43 完成", "**R1–R44 完成", 1)
a = "## 驗證｜水位"
if "## R44 — 入向處理" not in t:
    sec = """## R44 — 入向處理（2026-12-04）

`docs/61`／`scripts/66`（P1–P8 全 PASS）；待承接 **31 → 0**（14 來源）。

| 落地 | 內容 |
|:--|:--|
| `OP11` | **結案**：「禁帶內含 0」≡ 開區間成員數 = 0；`R = −1.218881068613`（12 位）採 M20 |
| `docs/56` | 格表收為**三格**（`C1` `5 of 8`／`C2` `3 of 8`／`C3` `2 of 8`）；`C4`–`C6` 凍結；**不再引用 `7 of 8`** |
| `docs/59` | scoped no-go 讀作「**實測 `em` 集與正核類不相容**」，非「`Σ` 算子不存在」 |
| `OP9`／T0 | 新必要條件（M20 定理 L5）：`2ρ_d + ρ_u ≡ 2` ⟹ 支撐須觸 `{1,2,3}` 之弦 |
| M27 N2 | 奇偶 `Z₂` **不可**作味對標籤：階 2 無單射入階 3；`B−1 = N_c = 3` 為奇 |
| M21 P9.1 | **不可比**（本記錄無 `H^{2,1}` 之 A₅-模分解）⟹ 記阻塞 |
| M26 | 確認零參數不可達（`log₂P(60,9) = 52.252367` bit） |

"""
    assert t.count(a) == 1
    t = t.replace(a, sec + a, 1)
p.write_text(t, encoding="utf-8")
print("final_result ok")

p = ROOT / "01_problem_record.md"
t = p.read_text(encoding="utf-8")
if "| R44 |" not in t:
    r43 = [l for l in t.splitlines() if l.startswith("| R43 |")][0]
    r44 = ("| R44 | `docs/61` | 入向 31 條逐條裁定（14 來源，待承接 → 0）；機核 P1–P8 全 PASS；"
           "落地：`OP11` 結案、`docs/56` 收三格、`docs/59` 措辭精確化、`OP9` 新必要條件（L5）、M27 N2 死因、M21 P9.1 不可比 |")
    assert r44.count("|") == 4
    t = t.replace(r43, r43 + "\n" + r44, 1)
t = t.replace("partial — R1–R43 完成", "partial — R1–R44 完成", 1)
p.write_text(t, encoding="utf-8")
print("01 ok")

p = ROOT / "SESSION_START.md"
s = p.read_text(encoding="utf-8")
s = s.replace("**R1–R43 完成**", "**R1–R44 完成**", 1)
if "## R44 追加" not in s:
    s = s.rstrip("\n") + """

---

## R44 追加（2026-12-04）：入向 31 條處理完成
- 待承接 **31 → 0**（14 來源）；機核 P1–P8 全 PASS（`scripts/66`）
- 落地：`OP11` 結案｜`docs/56` 格表收三格（`C1` `5 of 8`／`C2` `3 of 8`／`C3` `2 of 8`，`C4`–`C6` 凍結，不再引 `7 of 8`）｜
  `docs/59` scoped no-go 讀作「實測 `em` 集與正核類不相容」｜`OP9` 新必要條件 `2ρ_d+ρ_u ≡ 2`（支撐須觸 `{1,2,3}`）
- 對外答覆：M27 N2（奇偶 `Z₂` 不可作味對標籤，階不匹配）｜M21 P9.1（不可比，無 `H^{2,1}` A₅-分解）｜
  M26（零參數不可達，`52.252367` bit）｜M23 NW3（`corr = −0.99635` 權威，基底誘發）｜M31（鏈名普查 21 份）
"""
p.write_text(s + "\n", encoding="utf-8")
print("SESSION_START ok")