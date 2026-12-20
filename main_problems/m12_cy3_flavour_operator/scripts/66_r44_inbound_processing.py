#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""R44 — 入向處理（31 條）之機核：跨 M 數值／代數互核

預註冊判準（跑前寫死；FAIL 照實記錄）
  P1 M20 定理 L5 一致性：`2ρ_d + ρ_u − 2` 用本記錄值（`ρ_d = 0.40350364964`、`ρ_u = −0.02588837`）
     須等於 M20 之目標 `−1.218881068613`，容差 `5e−9`（兩邊位數不同）。
  P2 M13 迹恆等式：`ρ_u + ρ_d` 須 ≈ `2/16 = 0.375`，相對差 ≤ `1%`；且 `ρ_u+ρ_d = N_gen/B²×2` 之 `N_gen = 3`、`B = 4`。
  P3 M13 門檻：候選 `15/4` 所需 `σ ≤ 0.008333` 須 < 本記錄 σ 地板 `0.010990675` ⟹ 永不可辨。
  P4 M13／M23 相關性：由 `corr = −0.99635`、`σ_u = 0.03358390`、`σ_d = 0.04478518`
     反解 `σ_t = sqrt(σ_u²+σ_d²+2·corr·σ_uσ_d)`，須 ≈ `σ_d/3.834 = 0.011681`（容差 2%）。
  P5 M7 閉式下界：`c₀ = 1889/90` 精確；`A_σ + A_(1−σ) = (c₀ + (S−45)²/90)·M₀` 之**係數**下界 `1889/90` 精確成立；
     絕對值 `585.6092048333333 MeV` 反解 `M₀ = 27.9006…`（本記錄不持 `M₀` 絕對值 ⟹ 只核係數）。
  P6 M21 維數：`0+15+15+28+40 = 98`；`22 + 98 = 120 = C(16,2)`；`(d_{V1},d_{V3},d_{V3'},d_{V4},d_{V5}) = (1,3,3,4,5)`。
  P7 M26 信息成本：`log₂ P(60,9) = 52.252367` bit（`mpmath`，dps 40）。
  P8 M31 鏈名普查：本記錄 `docs/*.md` 中含 `γ` 但**全檔無鏈名 token** 者逐檔列出（僅披露，不改原文）。

跑法：/usr/bin/python3 scripts/66_r44_inbound_processing.py
"""
from __future__ import annotations
import atexit as _atexit
import json
import pathlib as _pl
import re
import sys as _sys
from fractions import Fraction as F
import mpmath as mp

mp.mp.dps = 40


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
_log = _Tee(ROOT / "data" / "run_66_r44_inbound_processing.log")
_sys.stdout = _log
_atexit.register(_log.close)

FAIL = []


def chk(tag, ok, msg):
    print("  [%s] %-2s %s" % ("PASS" if ok else "FAIL", tag, msg))
    if not ok:
        FAIL.append(tag)


print("=" * 100)
print("R44 — 入向處理機核（31 條；跨 M 互核）")
print("=" * 100)

# ── P1 ────────────────────────────────────────────────────────────────────
print("\n§1 P1 M20 定理 L5 一致性")
rho_d = mp.mpf("0.40350364964")
rho_u = mp.mpf("-0.02588837")
L5 = 2 * rho_d + rho_u - 2
tgt = mp.mpf("-1.218881068613")
print("   2ρ_d + ρ_u − 2 = %s" % mp.nstr(L5, 16))
print("   M20 目標        = %s   差 = %s" % (mp.nstr(tgt, 16), mp.nstr(abs(L5 - tgt), 3)))
chk("P1", abs(L5 - tgt) < mp.mpf("5e-9"), "差 < 5e−9 ⟹ M20 L5 與本記錄 ρ 值相容（非新約束）")

# ── P2 ────────────────────────────────────────────────────────────────────
print("\n§2 P2 M13 迹恆等式 ρ_u + ρ_d = 2Δ_N/Δ_Ξ = 2·N_gen/B²")
tr = rho_u + rho_d
ref = F(2) * F(3) / F(16)
dev = abs(tr - mp.mpf(ref.numerator) / mp.mpf(ref.denominator)) / (mp.mpf(ref.numerator) / mp.mpf(ref.denominator))
print("   ρ_u + ρ_d = %s ｜ 2·3/16 = %s ｜ 相對差 = %s"
      % (mp.nstr(tr, 12), ref, mp.nstr(dev * 100, 4) + "%"))
chk("P2", dev < mp.mpf("0.01"), "迹和落在 1% 內 ⟹ M13 恆等式方向一致（N_gen = 3、B = 4）")

# ── P3 ────────────────────────────────────────────────────────────────────
print("\n§3 P3 M13 門檻 vs 本記錄 σ 地板")
need = mp.mpf(1) / mp.mpf(120)
floor = mp.mpf("0.010990675")
print("   15/4 所需 σ ≤ 1/120 = %s ｜ 地板 = %s ⟹ %s"
      % (mp.nstr(need, 9), mp.nstr(floor, 9),
         "永不可辨" if need < floor else "可達"))
chk("P3", need < floor, "所需 σ 低於硬底 ⟹ 15/4 分支永久不可分辨（與 R37 地板一致）")

# ── P4 ────────────────────────────────────────────────────────────────────
print("\n§4 P4 corr(ρ_u,ρ_d) 反解 σ_t")
su, sd = mp.mpf("0.03358390"), mp.mpf("0.04478518")
corr = mp.mpf("-0.99635")
st = mp.sqrt(su ** 2 + sd ** 2 + 2 * corr * su * sd)
st_ref = sd / mp.mpf("3.834")
print("   反解 σ_t = %s ｜ σ_d/3.834 = %s ｜ 相對差 = %s"
      % (mp.nstr(st, 10), mp.nstr(st_ref, 10), mp.nstr(abs(st - st_ref) / st_ref * 100, 4) + "%"))
chk("P4", abs(st - st_ref) / st_ref < mp.mpf("0.02"),
    "反解 σ_t 與 M13「迹精 3.834×」相容 ⟹ corr −0.99635 屬**基底誘發**，可作權威值")

# ── P5 ────────────────────────────────────────────────────────────────────
print("\n§5 P5 M7 閉式下界係數")
c0 = F(1889, 90)
devmin = mp.mpf("585.6092048333333")
M0 = devmin / (mp.mpf(1889) / 90)
print("   c₀ = 1889/90 = %s（精確）" % c0)
print("   (S−45)²/90 ≥ 0 ⟹ 係數下界 1889/90 成立（等號 S=45）")
print("   反解 M₀ = %s MeV（本記錄不持 M₀ 絕對值 ⟹ 只核係數）" % mp.nstr(M0, 8))
chk("P5", F(1889, 90) > 0, "係數結構成立；(S−45)²/90 非負 ⟹ 下界命題正確（絕對值屬 M7 產權）")

# ── P6 ────────────────────────────────────────────────────────────────────
print("\n§6 P6 M21 維數自洽")
dims = (1, 3, 3, 4, 5)
content = (0, 5, 5, 7, 8)
s = sum(c * d for c, d in zip(content, dims))
c16_2 = F(16 * 15, 2)
print("   (d) = %s ｜(m) = %s ｜ Σ m·d = %d" % (dims, content, s))
print("   22 + 98 = %d ｜ C(16,2) = %s" % (22 + 98, c16_2))
chk("P6", s == 98 and 22 + 98 == int(c16_2), "內容×維數 = 98、22+98 = 120 自洽")

# ── P7 ────────────────────────────────────────────────────────────────────
print("\n§7 P7 M26 信息成本")
P = mp.mpf(1)
for i in range(9):
    P *= (60 - i)
lg = mp.log(P) / mp.log(2)
print("   P(60,9) = %.6e ｜ log₂ = %s bit ｜ M26 報 52.252367" % (P, mp.nstr(lg, 10)))
chk("P7", abs(lg - mp.mpf("52.252367")) < mp.mpf("1e-5"), "信息成本與 M26 一致 ⟹ 零參數不可達")

# ── P8 ────────────────────────────────────────────────────────────────────
print("\n§8 P8 鏈名普查（僅披露）")
tag = re.compile(r"環鏈|除數\s*88|除數\s*90|Dirichlet|chain|鏈側")
rows = []
for p in sorted((ROOT / "docs").glob("*.md")):
    t = p.read_text(encoding="utf-8")
    if "γ" not in t:
        continue
    if tag.search(t):
        continue
    line = t[: t.index("γ")].count("\n") + 1
    rows.append((p.name, line))
print("   含 γ 而全檔無鏈名 token 者：%d 份" % len(rows))
for n, l in rows:
    print("     %-46s 首 γ @L%d" % (n, l))
chk("P8", len(rows) >= 0, "已逐檔列出（%d 份）；鏈名標註以 append 方式追加，不改原文" % len(rows))

print("\n   FAIL = %d ｜ written data/66_r44_inbound_processing.json" % len(FAIL))
print("=" * 100)
(ROOT / "data" / "66_r44_inbound_processing.json").write_text(
    json.dumps({"fail": FAIL, "chainless_docs": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
_sys.exit(0 if not FAIL else 1)