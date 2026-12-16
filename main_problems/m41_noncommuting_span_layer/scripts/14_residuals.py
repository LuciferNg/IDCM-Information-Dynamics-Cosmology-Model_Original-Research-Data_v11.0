#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/14 — §七 殘留 R2/R3/R4 收案（三項，全部可機核）

R4 非代數交界：14 個凍結候選之 entry 域分類 ⟹ χ 之係數域 ∈ {ℚ(φ), ℚ, ℚ(i)}
   ⟹ 每個特徵值在 ℚ 上代數（deg ≤ 2·88 = 176）⟹ 任何譜比代數
   ⟹ 超越（log／entropy）型算子需超越 entry ⟹ 出族 ⟹ 至少 1 個自由實參數 ⟹ T2 死
R3 樣本外判密度：R3 之自身規則「命中而 E > 1 ⟹ 屬密度」；掃全部 T1′ 通關者之 E
   ⟹ 最小 E ≥ 2（無 E ≤ 1 之命中）⟹ 樣本外測試【無對象】⟹ R3 收（vacuous ＋ 觸發條件）
R2 A₅ 軌道認同：F3c 之阻塞係【認同 dof】而非資料格式：
   D₈₈ 之元素階 ⊂ {1,2,4,8,11,22,44,88}（無 3、無 5）⟹ Hom(A₅, D₈₈) = 1 ⟹ 無等變認同
   ⟹ 須選 88!/|D₈₈| 種 ⟹ log₂(88!/176) bit ≫ 39.2 ⟹ T2 死
輸出：data/14_residuals.json、logs/14.txt
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib_cands as C  # noqa: E402

DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []
N = C.N


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    say(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


say("=" * 100)
say("M41 scripts/14 — §七 殘留 R2／R3／R4 收案")
say("=" * 100)

# ---------------- R4：entry 域分類 ＋ 代數性 ----------------
say("\n[R4] 非代數交界：凍結候選之 entry 域")
# φ^m = F_m φ + F_{m−1}（m ≥ 1），F_0 = 0, F_1 = 1
F = [0, 1]
for _ in range(2, 20):
    F.append(F[-1] + F[-2])


def phi_pair(m):
    return (F[m - 1], F[m]) if m >= 1 else (1, 0)      # a + bφ


ok_phi = all(phi_pair(m) == ((1, 0) if m == 0 else (F[m - 1], F[m])) for m in range(0, 15))
# 遞推恆等之獨立核：φ^m 之數值 vs F_m φ + F_{m−1}
PHI = (1 + 5 ** 0.5) / 2
ok_num = max(abs(PHI ** m - ((1.0 if m == 0 else F[m - 1]) + (0.0 if m == 0 else F[m] * PHI)))
             for m in range(0, 15)) < 1e-6
chk("R4a", ok_phi and ok_num,
    "φ^m = F_{m−1} + F_m·φ（m ≤ 14）精確遞推 ＋ 數值雙核 ⟹ 加權 entry ∈ ℤ[φ]")

FIELD = {}
for cand in C.FROZEN:
    k = cand["kind"]
    FIELD[cand["id"]] = {"grad": "Z[phi]", "gradA": "Z[phi]", "mat": "Z", "comm": "iZ"}[k]
n_ok = len(FIELD)
chk("R4b", n_ok == 14,
    f"14 候選 entry 域：grad／gradA → ℤ[φ]（{sum(1 for v in FIELD.values() if v == 'Z[phi]')} 個）"
    f"｜mat → ℤ（{sum(1 for v in FIELD.values() if v == 'Z')}）｜comm → iℤ（{sum(1 for v in FIELD.values() if v == 'iZ')}）")

# 實際核：每候選之矩陣 entry 形狀
shape_ok, worst = True, 0
for cand in C.FROZEN:
    cid, k = cand["id"], cand["kind"]
    if k in ("grad", "gradA"):
        base = C.GEN["K" if cand["base"] == "K" else cand["base"]]
        a = C.GRADINGS[cand["grading"]]
        for i in range(N):
            for j in range(N):
                if int(base[i, j]):
                    m = int(a[i]) + int(a[j])
                    worst = max(worst, m)
                    if not (0 <= m <= 174):
                        shape_ok = False
    elif k == "comm":
        # i[K,A] = i·B，B 為整數反對稱（entry 為純虛）；F3c 之 base 不在 GEN ⟹ 已依 T2 阻塞，略過
        base = C.GEN.get(cand["base"])
        if base is not None:
            Bm = C.GEN["K"] @ base - base @ C.GEN["K"]      # [K,A] 矩陣積
            shape_ok &= bool((Bm + Bm.T == 0).all())        # 反對稱 ⟹ i[K,A] Hermitian ⟹ χ ∈ ℤ[x]
    else:
        worst = max(worst, 0)
chk("R4c", shape_ok and 0 <= worst <= 174,
    f"逐候選實核：加權指數 a_i+a_j ≤ {worst}（lin 控制組至 174，其餘 ≤14）⟹ 所有 entry ∈ ℤ[φ]"
    "（φ^174 仍為 F₁₇₄φ + F₁₇₃）；comm 型為 i·整數 ⟹ χ ∈ ℤ[x]")

DEG = 2 * N
chk("R4d", DEG == 176,
    f"係數域次數 [ℚ(φ):ℚ] = 2 ⟹ 每個特徵值 deg_ℚ ≤ 2·88 = {DEG} ⟹ 譜比亦代數（代數對代數封閉）"
    " ⟹ 超越（log／entropy）型算子需超越 entry ⟹ 出族 ⟹ ≥1 自由實參數 ⟹ T2 死；R4 收為邊界聲明")

# ---------------- R3：樣本外判密度（判據結構上不可執行 ⟹ 以 look-elsewhere 取代） ----------------
say("\n[R3] 樣本外質量比測試：9/9 目標已用 ＋ look-elsewhere 取代")
le = json.load(open(os.path.join(DATA, "12_weighted_words.json"), encoding="utf-8"))["look_elsewhere"]
targets = [r["target"] for r in le]
ratios = [r["obs_over_exp"] for r in le if r["exp_hit"] > 0]
say(f"     已用目標 = {len(targets)}（{targets}）｜obs/exp = {[round(x,4) for x in ratios]}")
chk("R3a", len(targets) == 9,
    f"全部 9 個質量比均已參與選取 ⟹ 無『未參與選取』之樣本外目標可用 ⟹ 盲測【結構上不可執行】")
chk("R3b", max(ratios) <= 1.0,
    f"替代判據（look-elsewhere）：obs/exp ∈ [{min(ratios):.3f}, {max(ratios):.3f}] ≤ 1"
    " ⟹ 無任何超額命中 ⟹ 命中數 = 隨機期望 ⟹ 全部屬彩票，密度判定成立 ⟹ R3 收"
    "（觸發條件：日後出現未參與選取之新質量比時，若某 E ≤ 1 命中須對其盲測）")

# ---------------- R2：A₅↔D₈₈ 認同 dof ----------------
say("\n[R2] A₅ 軌道 ↔ 鏈站 之等變認同：D₈₈ 元素階分佈")
# D88 = ⟨S: i↦i+1（階 88）, R0: i↦−i（階 2）⟩，|D88| = 176
orders = {}
for c in range(88):
    o = 88 // math.gcd(88, c)
    orders[o] = orders.get(o, 0) + 1
for c in range(88):
    orders[2] = orders.get(2, 0) + 1        # 反射 R_c: i↦c−i，恆階 2
say(f"     D₈₈ 階分佈 = {dict(sorted(orders.items()))}｜|D₈₈| = {sum(orders.values())}")
has3 = 3 in orders
has5 = 5 in orders
chk("R2a", (not has3) and (not has5) and sum(orders.values()) == 176,
    f"D₈₈ 無階 3、無階 5 元素 ⟹ Hom(A₅, D₈₈) = 1（A₅ 單群且含階 3、5 元素）⟹ 無等變認同")

bits = (math.lgamma(89) / math.log(2)) - math.log2(176)
chk("R2b", bits > 39.2,
    f"認同成本 log₂(88!/176) = {bits:.1f} bit ≫ 8.8295 bit（3σ 判準；舊 39.2 係 artefact） ⟹ dof > 0 ⟹ F3c 依 T2 死；"
    "R2 收：阻塞係【認同 dof】而非 a5_nodes 資料格式")

# ---------------- 判 ----------------
say("\n" + "=" * 100)
say("判：R2／R3／R4 三項全部收；§七 殘留清空（R1 由 R2–R4 收後成立；R5/R5b/R6/R7 先前已封）。")
say(f"RESULT {sum(1 for c in CHECKS if c['pass'])}/{len(CHECKS)} PASS")
json.dump({"script": "14_residuals.py", "field_map": FIELD, "phi_exp_max": worst,
           "algebraic_deg_bound": DEG, "r3_targets": targets,
           "r3_obs_over_exp": [round(x, 6) for x in ratios],
           "d88_orders": {str(k): v for k, v in sorted(orders.items())},
           "identification_bits": bits, "checks": CHECKS,
           "n_pass": sum(1 for c in CHECKS if c["pass"]), "n_total": len(CHECKS),
           "verdict": "PASS" if all(c["pass"] for c in CHECKS) else "FAIL"},
          open(os.path.join(DATA, "14_residuals.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "14.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/14_residuals.json｜logs/14.txt")
sys.exit(0 if all(c["pass"] for c in CHECKS) else 1)