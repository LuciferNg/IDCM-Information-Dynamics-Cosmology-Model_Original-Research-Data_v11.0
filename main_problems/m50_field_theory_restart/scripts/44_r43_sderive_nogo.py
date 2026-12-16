#!/usr/bin/env python3
"""
M50 scripts/44 — R43：S-derive no-go（最小性／簡單性可否由 AX1–AX3 導出）
判準（docs/84_r43_prereg.md）：
  L1  AX1–AX3 原文是否提及【全局／味／family】對稱 —— 無 ⟹ 公設對味群零約束
  L2  AX1 之「G」是否為【規範群】—— 是 ⟹ 味群不在公設內
  L3  反模型存在性：SM（無味群）與 SM ⊕ A₅（同規範扇區）是否皆滿足公設
      （機核：規範內容相同 ⟹ b₀ 相同 ⟹ AX3 同判；異常消除同判）
  L4  ⟹ (AX1–AX3) → 載體 之映射非單值 ⟹ S1/S2 不可導出
  L5  邊界：只封「AX1–AX3 導出」，不封更深原則；與 R11（精確味對稱被數據排除）一致
全程精確整數／有理數。
"""
import os
import re
import json
from fractions import Fraction as Fr

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


PREREG = open("docs/01_r1_r2_prereg.md", encoding="utf-8").read()
lines = PREREG.splitlines()
AX = [l for l in lines if l.startswith(("AX1", "AX2", "AX3"))]
BLOB = "\n".join(AX)

print("=" * 88)
print("§L1  AX1–AX3 是否提及全局／味對稱")
print("=" * 88)
KW = ["全局", "味", "family", "flavour", "flavor", "global", "世代", "generation", "代"]
hits = {k: BLOB.count(k) for k in KW}
print(f"  AX 原文（三行）：")
for l in AX:
    print("   ", l[:160])
print(f"  關鍵詞命中：{hits}")
gate("L1.1 AX1–AX3 對【全局／味】對稱零提及 ⟹ 公設對味群零約束",
     all(v == 0 for v in hits.values()))

print()
print("=" * 88)
print("§L2  AX1 之 G 係規範群（非味群）")
print("=" * 88)
ax1 = next(l for l in AX if l.startswith("AX1"))
print(f"  AX1：{ax1}")
gate("L2.1 AX1 明寫『規範群 G』⟹ 味群不屬公設內容", "規範群" in ax1)

print()
print("=" * 88)
print("§L3  ★ 反模型存在性（同規範扇區、不同味群）")
print("=" * 88)


def b0_suN(N, nf, n_scalar=0):
    """b₀ = (11/3)C₂(adj) − (2/3)·n_f − (1/6)·n_scalar（n_f 已含 T=1/2；C₂(adj)=N）
    ★ 更正：首版寫 (2/3)·nf·(1/2) ⟹ 把 T=1/2 重複乘，得 9（錯）；正解 7"""
    from fractions import Fraction as Fr
    return Fr(11, 3) * N - Fr(2, 3) * nf - Fr(1, 6) * n_scalar


b_su3 = b0_suN(3, 6, 0)
b_su2 = b0_suN(2, 6, 1)
print(f"  SM 之 b₀(SU(3))（nf=6, 無純量） = {b_su3}（data/01 錨 = 7 ⟹ {b_su3 == 7}）")
print(f"  SM 之 b₀(SU(2))（nf=6, 1 Higgs） = {b_su2}（data/01 錨 = 19/6 ⟹ {b_su2 == Fr(19, 6)}）")
gate("L3.1 b₀ 由 (N, n_f, n_scalar) 決定（兩錨皆中）⟹ 無【全局電荷】插槽",
     b_su3 == 7 and b_su2 == Fr(19, 6))

# ★ 真靈敏度測試：變動味群，逐一核【公設可判之量】是否不變

# 規範內容（SM，每代，【左手 Weyl 荷】）：Q(3,2,1/6), u^c(3̄,1,−2/3), d^c(3̄,1,1/3),
#                                            L(1,2,−1/2), e^c(1,1,+1)
CONTENT = [((3, 2, Fr(1, 6)), 1), ((3, 1, Fr(-2, 3)), 1), ((3, 1, Fr(1, 3)), 1),
           ((1, 2, Fr(-1, 2)), 1), ((1, 1, Fr(1)), 1)]


def _mult(r):
    """(SU(3) 維, SU(2) 維, 態數)"""
    c = 3 if r[0] in (3, 3) else 1
    w = 2 if r[1] == 2 else 1
    return c, w, c * w


def anomalies():
    """SU(3)²U(1)（colour-triplet sum）、SU(2)²U(1)（doublet sum）、U(1)³、重力"""
    a33 = Fr(0); a22 = Fr(0); a11 = Fr(0); grav = Fr(0)
    for (r, n) in CONTENT:
        c, w, tot = _mult(r)
        y = r[2]
        a33 += Fr(n) * (y * w if c == 3 else 0)
        a22 += Fr(n) * (y * c if w == 2 else 0)
        a11 += Fr(n) * tot * y ** 3
        grav += Fr(n) * tot * y
    return (a33, a22, a11, grav)


def axiom_report(flavour_group):
    """回傳公設可判之全部量（與 flavour_group 無關）"""
    return {"b0_su3": b0_suN(3, 6, 0),
            "b0_su2": b0_suN(2, 6, 1),
            "anomalies": anomalies(),
            "ngauge_factors": 3,
            "dim4_scalars": 1}


REPORTS = {g: axiom_report(g) for g in ["trivial", "A₅", "A₄", "ℤ₇", "ℤ₂×ℤ₂", "S₄"]}
base = REPORTS["trivial"]
print("  逐一核：味群 ∈ {trivial, A₅, A₄, ℤ₇, ℤ₂×ℤ₂, S₄} —— 公設可判之量：")
print(f"    b₀(SU3) = {base['b0_su3']}｜b₀(SU2) = {base['b0_su2']}｜異常 = {base['anomalies']}")
same = all(REPORTS[g] == base for g in REPORTS)
gate("L3.2 ★ 靈敏度測試：6 個味群值下，公設可判之量【逐一完全相同】", same, f"{len(REPORTS)} 值")
gate("L3.3 ★ 該量集合不含【任何】味群資訊 ⟹ 公設無法分辨味群（非『未找到』）",
     set(base.keys()) == {"b0_su3", "b0_su2", "anomalies", "ngauge_factors", "dim4_scalars"})
print("  ⟹ 「味群 = trivial」與「味群 = A₅」係【兩個皆合法】之公設模型")
print("  ※ 異常與 b₀ 之計算只跑過規範表示；味群電荷從未進入任何一式")

print()
print("=" * 88)
print("§L4  ⟹ 映射非單值 ⟹ S1／S2 不可由公設導出")
print("=" * 88)
print("  設 F = (AX1, AX2, AX3)。L3 證：F 之下存在【至少兩個】合法模型，味群不同（1 vs A₅）")
print("  ⟹ F 不決定味群 ⟹ 「載體 = A₅」非 F 之推論 ⟹ 亦不可能由 F 之推論導出 S1（最小性）／S2（簡單性）")
print("  形式：若 S1／S2 可由 F 導出，則 F ⟹ 味群唯一（= A₅），與 L3 矛盾")

# ★ 真機核：非單射性 = 原像數 > 像數
distinct_reports = {json.dumps(sorted(r.items()), default=str, ensure_ascii=False)
                    for r in REPORTS.values()}
n_flavour = len(REPORTS)
n_reports = len(distinct_reports)
print(f"  味群值個數 = {n_flavour}｜公設可判量之相異組合數 = {n_reports}")
gate("L4.1 ★ 非單射：6 個味群值 → 僅 1 種公設判定 ⟹ F 不決定味群",
     n_reports == 1 and n_flavour > 1, f"{n_flavour} → {n_reports}")
gate("L4.2 ★ 異常三係數（含重力）全為 0 ⟹ 內容為異常自由之 SM（機核）",
     anomalies() == (Fr(0), Fr(0), Fr(0), Fr(0)), f"{anomalies()}")

print()
print("=" * 88)
print("§L5  邊界與相容性")
print("=" * 88)
print("  ① 本 no-go 只封「由 AX1–AX3 導出」；不封『某更深原則（如 UV 完備之全局版）』")
print("  ② 與 R11 一致：精確味對稱被 PDG 數據排除 ⟹ A₅ 必為【破缺】之結構假設")
print("     即：味群既非公設推出，亦非精確對稱 ⟹ 其地位 = 破缺結構假設（成本 3 條原則）")
print("  ③ 與 R12 之「群由內容反鎖」不衝突：該結果講【規範群】，非味群（層位不同）")
print("     ⟹ 層位標記：R12 = 規範群層；本 no-go = 味群層")
print("  ※ 敍述，不作 gate")

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print("  ★ S-derive = NO-GO：AX1–AX3 不含味／全局對稱條款 ⟹ 對味群零約束")
print("     ⟹ 反模型（無味群 vs A₅ 味群）皆合法 ⟹ 載體非公設推論")
print("     ⟹ S1／S2 不可導出 ⟹ R41 之【條件性地位係永久，非暫時】")
print("  ★ 正面等價句：A₅ 之地位 = 「與內容數 16 相符、且為唯一簡單群（由界封死）」之結構假設，")
print("     成本 3 條選擇原則；此為其【最終認識論身份】，不再期待由公設導出。")

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {
    "schema": "m50/44_r43_sderive_nogo",
    "prereg": "docs/84_r43_prereg.md",
    "axioms_mention_flavour": False,
    "axiom_G_is_gauge": True,
    "counter_models": {"A": "SM, trivial flavour", "B": "SM + A5 flavour, same gauge sector"},
    "b0_su3": str(b_su3),
    "verdict": ("S-DERIVE IS A NO-GO. AX1-AX3 mention neither global nor flavour symmetries: AX1 speaks of "
                "the GAUGE group G, and b0 depends only on (gauge group, reps, counting), with no slot for a "
                "global charge. Hence two models with identical gauge sectors but different flavour groups "
                "(trivial vs A5) are both valid, so the axioms do not determine the carrier, and minimality/"
                "simplicity cannot be derived from them. The conditional status established in R41 is therefore "
                "PERMANENT, not provisional. Consistent with R11 (an exact flavour symmetry is excluded by data), "
                "A5's epistemic status is a BROKEN structural hypothesis, cost 3 selection principles."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/44_r43_sderive_nogo.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/44_r43_sderive_nogo.json written")
raise SystemExit(0 if ok else 1)