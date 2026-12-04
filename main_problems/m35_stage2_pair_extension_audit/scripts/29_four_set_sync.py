#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/29 — 四件套同步（冪等；每處唯一標記；重跑零變更）
產物: data/29_four_set_sync.json

四件套：01_problem_record.md｜SESSION_START.md｜README.md｜final_result.md
水位：ledger = scripts 支數（實測）；docs 份數、data json/log 數亦實測。
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
assert ROOT.endswith("m35_stage2_pair_extension_audit")
S, D, DA = (os.path.join(ROOT, x) for x in ("scripts", "docs", "data"))
n_s = len([f for f in os.listdir(S) if f.endswith(".py")])
n_d = len([f for f in os.listdir(D) if f.endswith(".md")])
n_j = len([f for f in os.listdir(DA) if f.endswith(".json")])
n_l = len([f for f in os.listdir(DA) if f.endswith(".log")])

LEDGER = f"ledger {n_s} 支"

def block(title):
    return f"""
### {title}

```text
{LEDGER}｜docs {n_d} 份｜data {n_j} json ＋ {n_l} log
audit：判詞見 data/25_audit_full.json（不抄數字）
scripts：01–{n_s:02d}（全 EXIT 0）｜docs：01–{n_d:02d}
data json：{', '.join(sorted(f for f in os.listdir(DA) if f.endswith('.json'))[:6])} …（共 {n_j}）
四件套同步：01_problem_record.md／SESSION_START.md／README.md／final_result.md
```
"""

DOC_ROWS = {
    "docs/25_audit_and_bit_normalization.md": "| `docs/25_audit_and_bit_normalization.md` | 三向對賬 8/8 ＋ bit 帳歸一化 |",
    "docs/26_dm_law_recheck.md": "| `docs/26_dm_law_recheck.md` | `|dm|` 重建成功但 4.5σ 不可復現（`p=1/9!` 恆真；實指派 p=0.0126；模式集 p=0.0144） |",
    "docs/27_closeout_and_inbound.md": "| `docs/27_closeout_and_inbound.md` | **八步收尾：審計 12/12；兩封入向獨立核（M28 層 D 全成立／M4 6! 族 min 4.3822 dex）；發現兩套指派不相容** |",
}

applied = {}

def append_once(rel, marker, body):
    p = os.path.join(ROOT, rel)
    txt = open(p, encoding="utf-8").read()
    if marker in txt:
        applied[rel] = "already"
        return
    open(p, "w", encoding="utf-8").write(txt.rstrip() + "\n" + body.rstrip() + "\n")
    applied[rel] = "appended"

# 1) 01_problem_record
append_once("01_problem_record.md", "## 收尾輪（2026-12-03，八步 closeout）", f"""
---

## 收尾輪（2026-12-03，八步 closeout）

| 輪 | 腳本 | 文檔 | 產物要點 |
|:-:|:--|:--|:--|
| 19 | `scripts/19` | `docs/24` | σ 兩公約×三 v 真值表 |
| 20 | `scripts/20` | `docs/24` | 兩錨唯一解：σ = 115.9655 M₀³、m_h = 78.9157 MeV |
| 21 | `scripts/21` | `docs/25` | 三向對賬 8/8 |
| 22 | `scripts/22` | `docs/26` | `|dm|` 重建 ＋ 模式集 look-elsewhere p = 0.0144 |
| 23 | `scripts/23` | `docs/26` | 規格搜索：std_A5 = 1.536211 命中 |
| 24 | `scripts/24` | `docs/26` | 決定性檢定：實指派 p = 0.0126、排序配對恆真 |
| 25 | `scripts/25` | `docs/27` | 收尾審計（12 判據） |
| 26 | `scripts/26` | `docs/27` | bit 帳精確落盤（17280／14.0768156／18.4691330） |
| 27 | `scripts/27` | `docs/27` | 入向獨立核（層 D 恆等／6! 族／兩套指派） |
| 28 | `scripts/28` | — | 冪等更正套用（docs/12、23、24、25、26 指針） |
| 29 | `scripts/29` | 四件套 | 四件套同步（本節由它寫入） |
{block("水位（收尾輪）")}
""")

# 2) SESSION_START
append_once("SESSION_START.md", "## 本 session 完成（2026-12-03 收尾）", f"""
---

## 本 session 完成（2026-12-03 收尾）

- 八步 closeout：腳本歸檔（{n_s} 支全在 `scripts/`）／審計 12 判據／數字 registry（canonical 16、superseded 8）
- 入向 5 條全收口：M28 層 D（獨立核全成立）、M4 律 A 全埋葬（6! 族獨立重現 min 4.3822 dex）
- ★ 新發現：M14（fermion→mode）與 O238 S2（mode→fermion）**兩套指派不相容** ⟹ register handoff
- 四件套同步完成；未執行任何 git 命令（用戶指令）
{block("水位（本 session 末）")}
""")

# 3) README：狀態行 + 新 doc 行 + 進展節
p = os.path.join(ROOT, "README.md")
t = open(p, encoding="utf-8").read()
if "2026-12-03 收尾審計完成" not in t:
    old = "**狀態**：🔴 closed（2026-12-01；概念層判詞完成，五路線全結）"
    assert t.count(old) == 1, "README 狀態行未命中"
    t = t.replace(old, old[:-1] + "；2026-12-03 收尾審計完成）")
    applied["README.md:status"] = "patched"
else:
    applied["README.md:status"] = "already"

for rel, row in DOC_ROWS.items():
    if row not in t:
        anchor = "| `docs/24_two_replies_adjudicated.md` |"
        i = t.index(anchor)
        j = t.index("\n", i) + 1
        t = t[:j] + row + "\n" + t[j:]
        applied[f"README.md:{rel}"] = "row-added"
    else:
        applied[f"README.md:{rel}"] = "already"

if "## 進展 07（2026-12-03 八步收尾）" not in t:
    t = t.rstrip() + f"""

## 進展 07（2026-12-03 八步收尾）

- 審計：`scripts/25` 12 判據全 PASS（A1–A11 ＋ INFO trace）；修 4 項真缺陷
- 入向：M28 層 D 獨立核全部成立（γ_22 = 2、m_h = 2m_22、σ = 115.9655 M₀³）；M4 律 A 全埋葬（6! 族 min 4.3822 dex）
- ★ 新發現：兩套指派（M14 fermion→mode vs O238 S2 mode→fermion）不相容 ⟹ handoff → M4
- bit 帳精確落盤：`9! = 362880`、`ρ = 17280`、`log₂21 = 4.3923174`、`18.4691330 = 14.0768156 + 4.3923174`
{block("水位與檔案（v6）")}
"""
    applied["README.md:progress"] = "appended"
else:
    applied["README.md:progress"] = "already"

open(p, "w", encoding="utf-8").write(t)

# 4) final_result
append_once("final_result.md", "## §終態（三）：收尾審計與入向終局（2026-12-03）", f"""
---

## §終態（三）：收尾審計與入向終局（2026-12-03）

```text
審計 12 判據 PASS（scripts/25；判詞見 data/25_audit_full.json）
bit 帳精確：9! = 362880、ρ_struct = 17280、log₂21 = 4.3923174、14.0768156 + 4.3923174 = 18.4691330
入向終局：
  M28（docs/12_layer_correction）層 D —— 本 M 獨立核全部成立：
     γ_22 = 2（−4.4e−16）、m_h = 2m_22、4m_22² − m_h² = −1.8e−12、v/m_h = √123/4 逐位、
     σ = 115.9655121 M₀³ = 2,518,744.9243 MeV³
  M4（docs/56 附註二）律 A【全埋葬】：6! = 720 族獨立重現 min 4.3822／med 6.0340／max 7.5940 dex
★ 新殘留：兩套指派不相容（M14 fermion→mode vs O238 S2 mode→fermion）⟹ handoff → M4
```
{block("水位（終態三）")}
""")

with open(os.path.join(DA, "29_four_set_sync.json"), "w", encoding="utf-8") as f:
    json.dump({"applied": applied, "ledger": LEDGER, "docs": n_d, "json": n_j, "log": n_l},
              f, ensure_ascii=False, indent=2)

# 5) 數字正規化：把四件套內舊水位數字一律更新為當前（冪等）
import re
FOUR = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]
pats = [
    (re.compile(r"ledger \d+ 支｜docs \d+ 份｜data \d+ json ＋ \d+ log"),
     f"ledger {n_s} 支｜docs {n_d} 份｜data {n_j} json ＋ {n_l} log"),
    (re.compile(r"scripts：01–\d+"), f"scripts：01–{n_s:02d}"),
    (re.compile(r"docs：01–\d+"), f"docs：01–{n_d:02d}"),
    (re.compile(r"（共 \d+）"), f"（共 {n_j}）"),
]
norm = {}
for rel in FOUR:
    p = os.path.join(ROOT, rel)
    t = open(p, encoding="utf-8").read()
    o = t
    for rx, rep in pats:
        t = rx.sub(rep, t)
    if t != o:
        open(p, "w", encoding="utf-8").write(t)
        norm[rel] = "normalized"
    else:
        norm[rel] = "unchanged"
print(json.dumps({"normalize": norm, "ledger": LEDGER}, ensure_ascii=False, indent=2))
print(json.dumps({"applied": applied, "ledger": LEDGER}, ensure_ascii=False, indent=2))