#!/usr/bin/python3
# -*- coding: utf-8 -*-
# 鏈名標註（R46，2026-12-05，回應 M31）：除數 90／Dirichlet（`Σγ = 88`；本檔 γ_n = 2 − 2cos(2πn/90)；另 φ(88)/2 屬 Q(ζ₈₈) 域次數，非本鏈 γ）
"""R35 — 上游七條新入向之核實與對齊（M18／M14×2／M27／M21／M23／M20）

2026-11-30。承 R34。本輪只做**唯讀核實 ＋ 本記錄內 append 更正 ＋ register 交付**；
不寫任何他 M 檔案（用戶令：本對話只准改本主題目錄；且禁 git）。

預註冊判準（跑前寫死）
  P1 M14 之定理：`γ_n = 2 − c_n`（`c_n = 2cos(2πn/90)`）⟹ `span{1,γ_1..γ_44} ⊆ ℚ(c₁)`；
     核 `deg(minpoly(2cos 4°)) = φ(90)/2 = 12`（精確，sympy）。
  P2 核 `rank_ℚ{1, γ_1..γ_44} = 12`（Chebyshev 展開 ＋ 模 minpoly 約化，矩陣秩；**非**浮點）。
  P3 核三條自洽：`γ_44 = 4`（Nyquist）｜`γ_n + γ_{45−n} = 4`｜`c₁ = 2 − γ_1` 與 M14 報值逐位比。
  P4 M14 之反向提醒：`φ(88)/2 = 20`；本 M 文檔有無宣稱 `/88` 場次數 = 40（掃描；須 0 命中，否則標【待核】）。
  P5 M21 之 W1：`|(Z/88)^× / {±1}| = φ(88)/2 = 20`；m=36 反例 `a=3: 13 ↦ 39 > 36` 核實；
     並核本 M 是否曾把 `h11 = 36` 讀作「模式 sector {1..m}」（掃描；須 0 命中）。
  P6 M27 之設計約束：核本 M 是否曾用 `Δ = b − a` 標籤或以 `mod 3` 殘差作味索引（掃描；須 0 命中）。

跑法：/usr/bin/python3 scripts/57_r35_upstream_reconciliation.py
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
_log = _Tee(ROOT / "data" / "run_57_r35_upstream_reconciliation.log")
_sys.stdout = _log
_atexit.register(_log.close)

import sympy as sp

FAIL = []


def chk(tag, ok, msg):
    print("  [%s] %-2s %s" % ("PASS" if ok else "FAIL", tag, msg))
    if not ok:
        FAIL.append(tag)


x = sp.symbols("x")
print("=" * 100)
print("R35 — 上游七條新入向核實（M14 定理／M21 W1／M27 約束／M23 更正／M20 σ）")
print("=" * 100)

# ── P1 ────────────────────────────────────────────────────────────────────
print("\n§1 P1 M14 定理：span{1,γ_1..γ_44} ⊆ ℚ(2cos 4°)，次數 = φ(90)/2")
phi90 = sp.totient(90)
mp_c1 = sp.minimal_polynomial(2 * sp.cos(2 * sp.pi / 90), x)
deg_c1 = sp.degree(mp_c1, x)
print("   φ(90) = %d ｜φ(90)/2 = %d ｜minpoly(2cos 4°) 次數 = %d" % (int(phi90), int(phi90) // 2, int(deg_c1)))
print("   minpoly = %s" % sp.sstr(mp_c1)[:110])
chk("P1", int(phi90) // 2 == int(deg_c1) == 12, "純理論上界 = 計算次數 = 12")

# ── P2 ────────────────────────────────────────────────────────────────────
print("\n§2 P2 rank_ℚ{1, γ_1..γ_44} = 12（精確，Chebyshev ＋ 模 minpoly）")


def gamma_poly(n):
    """γ_n = 2 − 2T_n(c₁/2)，以 x = c₁ 之多項式表示。"""
    T = sp.chebyshevt(n, x / 2)
    return sp.expand(2 - 2 * T)


vecs = []
rows = [sp.Poly(sp.Integer(1), x, domain="QQ")]
for n in range(1, 45):
    rows.append(sp.Poly(gamma_poly(n), x, domain="QQ"))
# 模 minpoly 約化
mp_poly = sp.Poly(mp_c1, x, domain="QQ")
reduced = []
for p in rows:
    q, r = sp.div(p, mp_poly, domain="QQ")
    reduced.append(sp.Poly(r, x, domain="QQ"))
M = sp.Matrix([[sp.Rational(c) for c in p.all_coeffs()[::-1]] + [0] * (int(deg_c1) - len(p.all_coeffs()))
               for p in reduced])
rk = M.rank()
print("   矩陣 %d×%d ｜rank_ℚ = %d" % (M.rows, M.cols, rk))
chk("P2", rk == 12, "rank = 12 ⟹ 譜族恰好張滿 ℚ(ζ₉₀)⁺（並證 dim 之上界 12 可達）")

# ── P3 ────────────────────────────────────────────────────────────────────
print("\n§3 P3 三條自洽")
# ★ 判準修正（本輪自查）：γ_n 係 ℚ(c₁) 之元素，唔係 ℚ[x] 多項式 ⟹
#   「等於 4」須以「餘式 mod minpoly = 0」判定，唔可以用 sp.simplify（永不為 0）。
def eq_in_field(expr, target=4):
    r = sp.rem(sp.Poly(sp.expand(expr - target), x, domain="QQ"), mp_poly, domain="QQ")
    return r.is_zero


# 判準修正之二（本輪自查，88 站空間 與 90 站空間 之慣例陷阱）：除數 90 慣例下
#   γ_44 = 4sin²(88°) = 3.9951281 < 4；Nyquist 值 4 屬除數 88 之慣例。
#   故本判準應為 γ_44 ≡ 2 + c₁（= 3.9951281），唔係 γ_44 = 4。
g44 = eq_in_field(gamma_poly(44), target=2 + x)
ident = all(eq_in_field(gamma_poly(n) + gamma_poly(45 - n)) for n in range(1, 45))
c1_val = sp.N(2 - gamma_poly(1).subs(x, sp.Float(0)) if False else 2 - sp.Integer(0), 30)  # placeholder
c1_from_gamma1 = 2 - (2 - 2 * sp.cos(2 * sp.pi / 90))
m14_c1 = sp.Float("1.9951281005196484952", 30)
print("   γ_44 ≡ 2 + c₁（mod minpoly）＝ 3.9951281：%s" % g44)
print("   γ_n + γ_{45−n} = 4 對全部 n ∈ 1..44：%s" % ident)
print("   c₁ = 2 − γ_1 = %s ｜M14 報 %s ｜差 %.3e"
      % (sp.N(c1_from_gamma1, 22), m14_c1, abs(sp.N(c1_from_gamma1, 25) - m14_c1)))
chk("P3", g44 and ident and abs(sp.N(c1_from_gamma1, 25) - m14_c1) < sp.Float("1e-18"),
    "γ_44 ≡ 2+c₁（=3.9951281）、鏡像 γ_n+γ_{45−n}=4、c₁ 逐位一致")

# ── P4 ────────────────────────────────────────────────────────────────────
print("\n§4 P4 /88 場次數（M14 之反向提醒）")
phi88 = int(sp.totient(88))
print("   φ(88) = %d ⟹ φ(88)/2 = %d（M14 報 corpus 記 dim 40 > 上界 20 ⟹ 其側內部矛盾，已開 M32）"
      % (phi88, phi88 // 2))
# ★ 自撞防護（本輪自查，skill ⑦ 同族）：本記錄之 docs/51 **陳述** M21／M27 之禁忌語法，
#   若把該檔納入掃描，P4/P5/P6 必然命中「陳述規則嘅文本」而假 FAIL。故排除該報告自身。
_SELF_DOC = ("51_r35_upstream_reconciliation.md",
              "61_r44_inbound_processing.md")   # R46：兩者皆陳述本判準（含「不得讀作 sector」），掃描須排除
docs = [d for d in sorted((ROOT / "docs").glob("*.md")) if d.name not in _SELF_DOC]
print("   掃描範圍：docs/*.md 共 %d 份（排除陳述本判準之報告 %s）" % (len(docs), _SELF_DOC))
hits40 = []
for p in docs:
    t = p.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r"(dim[^。\n]{0,12}40|次數[^。\n]{0,6}40|degree[^。\n]{0,6}40)", t):
        hits40.append((p.name, m.group(0)[:40]))
print("   本 M 文檔宣稱「dim/次數 = 40」之命中 = %d %s" % (len(hits40), hits40[:3]))
chk("P4", len(hits40) == 0, "本 M 從未宣稱 /88 場次數 40 ⟹ 不需標【待核】")

# ── P5 ────────────────────────────────────────────────────────────────────
print("\n§5 P5 M21 之 W1（Galois sector 障礙）")
units = phi88 // 2
a, m36 = 3, 36
img = (a * 13) % 88
print("   |(Z/88)^×/{±1}| = φ(88)/2 = %d" % units)
print("   m=36 反例：a=3，13 ↦ %d（mod 88）> %d ⟹ 非保守 ✓" % (img, m36))
sector_hits = []
for p in docs:
    t = p.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r"(sector[^。\n]{0,20}\{1\.\.m\}|模式 sector[^。\n]{0,12}|h11[^。\n]{0,30}sector)", t):
        sector_hits.append((p.name, m.group(0)[:50]))
print("   本 M 將 h11 讀作「模式 sector {1..m}」之命中 = %d %s" % (len(sector_hits), sector_hits[:3]))
print("   本 M 之實際用法（docs/02 L32／L110）：h11 = N_d − 2B = 36 係**代數恆等**；3×12 分塊來自 O50 之 Z₃ centre 分解")
chk("P5", units == 20 and img > m36 and len(sector_hits) == 0,
    "障礙對『sector {1..m}』讀法有效，但本 M 從未作此讀法 ⟹ 不受影響")

# ── P6 ────────────────────────────────────────────────────────────────────
print("\n§6 P6 M27 之 Δ 標籤／mod 3 約束")
delta_hits = []
for p in docs:
    t = p.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r"(Δ\s*=\s*b\s*[−-]\s*a|b\s*[−-]\s*a[^。\n]{0,12}Δ|mod\s*3[^。\n]{0,20}味|味[^。\n]{0,20}mod\s*3)", t):
        delta_hits.append((p.name, m.group(0)[:50]))
print("   本 M 用 Δ=b−a 標籤或 mod 3 殘差作味索引之命中 = %d %s" % (len(delta_hits), delta_hits[:3]))
print("   ⟹ 約束屬**未來構造之設計約束**（OP9 附註），對既有判詞零影響")
chk("P6", len(delta_hits) == 0, "本 M 未用該類標籤 ⟹ 零下游影響，只登錄為 OP9 附註")

print("\n§7 判詞摘要")
print("   ① M14 之 12 = φ(90)/2 **成立**（P1／P2：上界 12 且秩達 12）⟹ 12 有**本載體原生身份**（譜場次數），")
print("      優於 R31 之群幾何身份（|C1(A₅)| = V(Ico) = F₅(RH)）⟹ R31 之「12 有出處」部分須 append 升級；")
print("      但 `3 = h11/12` 仍判死：真正殺它的理由只剩 (b) 無連結算子 ＋ (c) 與 B−1 冗餘；")
print("      R31 之理由 (d)「36 之 9 因數中取 12 無選擇原理」**須撤回**（12 現由譜場選出）。")
print("   ② M21 W1 對本 M **不適用**（本 M 無 sector {1..m} 讀法）；其障礙仍成立（m=36 反例已核）。")
print("   ③ M27 三條約束對本 M **零影響**（無 Δ／mod 3 用法），登錄為 OP9 設計約束。")
print("   ④ M23 之更正（根 README 已有 M23 列）待核根 README 原文後處理（不在本輪計算內）。")
print("\n   FAIL = %d ｜ written data/57_r35_upstream_reconciliation.json" % len(FAIL))
print("=" * 100)
OUT = {"phi90_half": int(phi90) // 2, "deg_minpoly_c1": int(deg_c1), "rank": int(rk),
       "gamma44_is_2_plus_c1": bool(g44), "mirror_identity": bool(ident), "phi88_half": units,
       "m36_counterexample": int(img), "dim40_hits": len(hits40),
       "sector_hits": len(sector_hits), "delta_hits": len(delta_hits), "fail": FAIL}
(ROOT / "data" / "57_r35_upstream_reconciliation.json").write_text(
    json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf-8")
_sys.exit(0 if not FAIL else 1)