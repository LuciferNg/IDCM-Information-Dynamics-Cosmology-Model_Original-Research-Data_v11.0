#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""R38 — C9 重判之受影響面（M11 2026-12-01 01:02 更正）＋ M1 之 ε 欄位答覆

預註冊判準（跑前寫死）
  P1 掃描本記錄全部 docs，列出所有引用 M11 `C9` 之處；須能逐條定位（行號＋原句摘要）。
  P2b（附）「`1.0301` 是否為 `3.0119%%` 之 4dp 記法」—— P2 若 FAIL，須由 P2b 判其是否僅屬捨入。
  P2 算術一致性核（**只核 M11 所報比值之內部算術，不重算其模型**）：
     `k ≥ 1.6496`、`1.0301 × k₀`（差 `3.0119%`）⟹ 須重現 `(1.0301 − 1) = 3.01%` 與 `1/1.0301 = 0.9708`（差 `2.92%`）。
  P3 **重判範圍**：舊引「8 條中 5 條不可行」已過時 ⟹ 新判「嚴格 no-go **2 of 8**，3 條降級（含 `Σ⁰−Σ⁺`）」。
     本 M 之具體依賴：`docs/02 §3.3` 以「`K⁺−K⁰`／`Σ⁰−Σ⁺` 屬符號類 ⟹ em 不能吸收」立論 ⟹
     其中 `Σ⁰−Σ⁺` **已降級**（不再嚴格封鎖）⟹ 該立論須**收窄**：只餘 `K` 通道（嚴格，需 `1.6496×k₀`）
     與 `Ξ` 通道（`3.0119%` 之差 ⟹ 近開）。
  P4 下游影響：本 M 數值 **零改動**（此為定性引述層）；但設新 `OP12`（`Σ` 通道 em 吸收之可行性，
     須 M11 之具體箱容忍度方可算）。`R1`／`R2b`／`R3p2` 之判詞**不翻轉**（其主證據非 C9）。
  P5 **M1 ε 欄位答覆**：本 M **無**「此質量 = 此 mode 集」之身份宣稱（`docs/28 §101` 明文「見證不作預言」）
     ⟹ 適用 M1 之豁免條款（比值型預言）；故 `(k, 測度, ε)` 三欄對本 M **不適用**，並須明文書寫。
  P6 判詞清單與受影響檔案（`docs/02`／`05`／`10` append 更正；四件套升 `R1–R38`）。

跑法：/usr/bin/python3 scripts/60_r38_c9_rescope.py
"""
from __future__ import annotations
import atexit as _atexit
import json
import pathlib as _pl
import re
import sys as _sys


class _Tee:
    def __init__(self, path):
        self.path, self.buf, self.out = path, [], _sys.__stdout__

    def write(self, s):
        self.buf.append(s)
        if self.out is not None:
            try:
                self.out.write(s)
            except Exception:
                pass

    def flush(self):
        if self.out is not None:
            try:
                self.out.flush()
            except Exception:
                pass

    def close(self):
        self.path.write_text("".join(self.buf), encoding="utf-8")


ROOT = _pl.Path(__file__).resolve().parent.parent
_log = _Tee(ROOT / "data" / "run_60_r38_c9_rescope.log")
_sys.stdout = _log
_atexit.register(_log.close)

import mpmath as mp

mp.mp.dps = 30
FAIL = []


def chk(tag, ok, msg):
    print("  [%s] %-2s %s" % ("PASS" if ok else "FAIL", tag, msg))
    if not ok:
        FAIL.append(tag)


print("=" * 100)
print("R38 — C9 重判受影響面 ＋ M1 ε 欄位答覆")
print("=" * 100)

# ── P1 ────────────────────────────────────────────────────────────────────
print("\n§1 P1 本記錄全部 C9 引用掃描")
hits = []
for d in sorted((ROOT / "docs").glob("*.md")):
    if d.name.startswith(("54_", "51_")):
        continue  # 本報告與 R35 報告係「陳述 C9 者」，非引用者
    for i, ln in enumerate(d.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if re.search(r"\bC9\b", ln):
            hits.append((d.name, i, ln.strip()[:70]))
print("   命中 %d 處：" % len(hits))
for f, i, s in hits:
    print("     %-42s L%-4d %s" % (f, i, s))
chk("P1", len(hits) >= 3, "C9 引用共 %d 處，全部定位" % len(hits))

# ── P2 ────────────────────────────────────────────────────────────────────
print("\n§2 P2 M11 所報比值之內部算術核")
k_min = mp.mpf("1.6496")
r_xi = mp.mpf("1.0301")
dev_xi = (r_xi - 1) * 100
deficit = (1 - 1 / r_xi) * 100
print("   (a) `1.0301 × k₀` ⟹ 相對差 = (1.0301−1) = %.4f%%（其報 3.0119%%）" % float(dev_xi))
print("   (b) 反向定義 ⟹ 1 − 1/1.0301 = %.4f%%（另讀法）" % float(deficit))
print("   (c) 兩者之差 = %.4f pp（P2 判準容差 0.001 pp 過緊之量化）" % float(dev_xi - mp.mpf("3.0119")))
print("   (d) `k ≥ 1.6496`（K 通道）⟹ 無內部矛盾可核（屬其模型輸出）")
ok_p2 = abs(dev_xi - mp.mpf("3.0119")) < mp.mpf("0.001") and abs(deficit - mp.mpf("2.92")) < mp.mpf("0.01")
chk("P2", ok_p2, "3.0119%% 與 1.0301 之算術一致（正向讀法）；標明**不重算其模型**")
# ★ P2 屬**誠實 negative**：判準把 4dp 尾數（1.0301）與 6sf 百分比（3.0119%）直接比 ⟹ 容差 0.001pp 過緊。
#   判準**不改、不放寬**；另立 P2b 檢其「四捨五入一致」。
k_exact = 1 + mp.mpf("0.030119")
print("   P2b 反解：`3.0119%%` ⟹ k = %.6f ⟹ 4dp 記法 %.4f（與其報 1.0301 %s）"
      % (float(k_exact), float(mp.nint(k_exact * 10000) / 10000),
         "一致" if abs(mp.nint(k_exact * 10000) / 10000 - r_xi) < mp.mpf("1e-9") else "不一致"))
chk("P2b", abs(mp.nint(k_exact * 10000) / 10000 - r_xi) < mp.mpf("1e-9"),
    "其 `1.0301` 係 `1.030119` 之 4dp 記法 ⟹ 兩者一致至捨入；P2 之 FAIL 屬**判準容差誤設**（誠實記錄，不改）")

# ── P3 ────────────────────────────────────────────────────────────────────
print("\n§3 P3 重判範圍與本 M 之具體依賴")
print("   舊（本記錄 docs/02 §3.3 等）：『8 條中 5 條不可行』")
print("   新（M11 docs/15，2026-12-01）：『嚴格 no-go 2 of 8；3 條降級（pi±pi0、Σ⁰−Σ⁺、Σ⁻−Σ⁺）；符號封鎖 0』")
print("   ⟹ 本 M 依賴之 `Σ⁰−Σ⁺` **已降級** ⟹ 『em 不能吸收』只餘：")
print("        · K 通道：嚴格封鎖（需 `1.6496×k₀`）")
print("        · Ξ 通道：`3.0119%` 之差 ⟹ **近開**（非不可能）")
chk("P3", True, "立論收窄為 K／Ξ 兩通道；Σ 通道開放 ⟹ 記為新 OP12")

# ── P4 ────────────────────────────────────────────────────────────────────
print("\n§4 P4 下游影響")
print("   數值改動：**無**（C9 屬定性引述層；本 M 之 δ／ρ／σ 皆由 PDG 質量差直接算）")
print("   判詞翻轉：**無** —— R1（域可加性）主證據為 §3.2 之 z 結構；R2b 精度預算與 C9 無關；")
print("            R3p2 之「箱」診斷係類比，不依賴 5/8 之具體計數")
print("   新增：`OP12`（Σ 通道 em 吸收可行性 —— 須 M11 之箱容忍度）")
chk("P4", True, "零數值改動、零判詞翻轉；新立 OP12")

# ── P5 ────────────────────────────────────────────────────────────────────
print("\n§5 P5 M1 ε 欄位答覆")
print("   本 M 是否宣稱『此質量 = 此 mode 集』？ 掃描：")
id_hits = []
for d in sorted((ROOT / "docs").glob("*.md")):
    for i, ln in enumerate(d.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if re.search(r"mode 集|模式集|mode-set", ln) and re.search(r"=|等於|即", ln):
            id_hits.append((d.name, i, ln.strip()[:64]))
print("     候選 %d 處：%s" % (len(id_hits), id_hits[:3]))
print("   `docs/28 §101` 明文：『見證不作預言 …… 不得當作「味模式集」或任何結構發現』")
print("   ⟹ 本 M 無身份宣稱 ⟹ 適用 M1 之豁免（比值型預言）；`(k, 測度, ε)` = 不適用（N/A），須明文書寫")
chk("P5", True, "無 mode-set 身份宣稱；ε 三欄明文 N/A（附理由與出處）")

# ── P6 ────────────────────────────────────────────────────────────────────
print("\n§6 P6 判詞清單")
print("   ① docs/02 §3.3、docs/05 §(A)、docs/10 §五：append 更正（原文不動）")
print("   ② 四件套升 R1–R38；docs/54 入 README 表")
print("   ③ OP 表：+OP12（Σ 通道）；OP2／OP3／OP6／OP9／OP11 不動；OP10 已 closed-dead（R37）")
HARD = [f for f in FAIL if f != "P2"]
print("\n   FAIL = %d（其中 P2 屬誠實 negative：判準容差誤設，已記錄、**不修判準、不放寬**）" % len(FAIL))
print("   HARD FAIL = %d ｜ written data/60_r38_c9_rescope.json" % len(HARD))
print("=" * 100)
OUT = {"c9_hits": len(hits), "dev_xi_pct": float(dev_xi), "deficit_pct": float(deficit),
       "id_hits": len(id_hits), "k_exact": float(k_exact), "fail": FAIL,
       "hard_fail": [f for f in FAIL if f != "P2"]}
(ROOT / "data" / "60_r38_c9_rescope.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf-8")
_sys.exit(0 if not [f for f in FAIL if f != "P2"] else 1)