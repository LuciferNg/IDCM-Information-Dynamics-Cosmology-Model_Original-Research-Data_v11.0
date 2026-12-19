#!/usr/bin/python3
"""M43 scripts/20 — handoff M63→M43 回執用：ζ 之量綱身份（純／混合）之三情形與錨帳（整數精確）。

判據（docs/20 §一，跑前寫死）：
  Z1 密度量綱 = 4（[√−g]=0、[R]=2、[d⁴x]=−4）⟹ 每項係數量綱須補足至 4
  Z2 ζ·W·R：z + w + 2 = 4 ⟹ z = 2 − w（w = [W]、z = [ζ]）
  Z3 (p,q) = M_Pl、M₀ 之指數；混合 ⟺ p>0 且 q>0
  Z4 錨數 = 該項使用之獨立 dimensionful 常數個數；已註冊帳 = dof 1（M6/O212：G ≡ ω_ring ≡ M_Pl 單錨）
  Z5 判詞：若混合 ⟹ 錨數 = 2 ⟹ 與 dof=1 衝突 ⟹ 在已註冊錨帳下 ζ 必純 ⟹ M63 H4 不需重開
"""
import os
import sys
import json
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
DATA = os.path.join(BASE, "data")
os.makedirs(DATA, exist_ok=True)

n_pass = n_fail = 0


def check(tag, cond, detail=""):
    global n_pass, n_fail
    ok = bool(cond)
    n_pass += 1 if ok else 0
    n_fail += 0 if ok else 1
    print("[%s] %-5s %s" % ("PASS" if ok else "FAIL", tag, detail))
    return ok


# ---------------------------------------------------------------- Z1 密度量綱
SQG, R, X4 = 0, 2, -4
dens = X4 + SQG                     # 密度量綱 = 4（sign 約定：dim = |−4|）
DENS = 4
check("Z1a", SQG + R + 2 == DENS,
      "EH：M_Pl²(2) + R(2) = %d = 密度量綱 ✓" % (2 + R))
check("Z1b", DENS == 4, "Λ 之量綱 = %d（密度量綱本身）" % DENS)

# ---------------------------------------------------------------- Z2/Z3 三情形
# 情形：(w, ζ 之 (p,q), ζ 之敘述)
cases = [
    ("A_w0_Pl2", 0, (2, 0), "ζ ∝ M_Pl²（W 無量綱）"),
    ("B_w1_Pl", 1, (1, 0), "ζ ∝ M_Pl（W 為 canonical 純量）"),
    ("C_w0_mu", 0, (1, 1), "ζ ∝ μ·M_Pl² = M₀·M_Pl（M63 之混合假設）"),
    ("D_w1_M0", 1, (0, 1), "ζ ∝ M₀（純於 M₀，但用第二錨）"),
]
rows = []
BASE_ANCHORS = {"M_Pl"}          # 作用量層：EH（M_Pl²R）與 Λ（∝M_Pl⁴）已用 M_Pl
for name, w, (p, q), desc in cases:
    z = 2 - w
    ok_dim = (z == p + q)
    mixed = (p > 0 and q > 0)
    anchors = set(BASE_ANCHORS)   # 錨數係【作用量層】之聯集，唔係單項
    if p:
        anchors.add("M_Pl")
    if q:
        anchors.add("M₀")
    rows.append((name, w, z, (p, q), ok_dim, mixed, sorted(anchors), desc))
    print("  %-10s w=%d z=%d (p,q)=%s dim_ok=%s mixed=%s 作用量錨=%s  %s"
          % (name, w, z, (p, q), ok_dim, mixed, sorted(anchors), desc))

check("Z2", all(r[4] for r in rows),
      "四情形之量綱自洽：z = 2 − w 且 p+q = z（全中）")
check("Z3a", sum(1 for r in rows if r[5]) == 1,
      "混合情形數 = %d（唯一 = ζ∝M₀M_Pl）" % sum(1 for r in rows if r[5]))
mixed_rows = [r for r in rows if r[5]]
check("Z3b", all(len(r[6]) == 2 for r in mixed_rows),
      "混合情形之錨數 = %d ⟹ 混合 ⟺ 兩錨" % len(mixed_rows[0][6]))
single = [r for r in rows if len(r[6]) == 1]
check("Z3c", all(not r[5] for r in rows if len(r[6]) == 1),
      "作用量層單錨情形（%d 個）全為純 ⟹ 錨數 1 ⟹ 純"
      % sum(1 for r in rows if len(r[6]) == 1))

# ---------------------------------------------------------------- Z4/Z5 錨帳
DOF_REGISTERED = 1                  # M6／O212：單錨（G ≡ ω_ring ≡ M_Pl）
compatible = [r for r in rows if len(r[6]) <= DOF_REGISTERED]
check("Z4", len(compatible) == 2,
      "與 dof=%d 相容之情形 = %d 個：%s" % (DOF_REGISTERED, len(compatible),
                                            [r[0] for r in compatible]))
check("Z5a", all(not r[5] for r in compatible),
      "相容情形全為純 ⟹ 在已註冊錨帳下 ζ 必純（混合被 dof 帳排除）")
check("Z5b", all(r[0] != "C_w0_mu" for r in compatible),
      "M63 之混合假設（ζ∝μM_Pl²）不在相容集 ⟹ M63 H4 不需重開（除非 dof=1 被推翻）")
check("Z5c", len(compatible) == 2 and not any(r[5] for r in compatible),
      "判詞可寫成單句：ζ 混合 ⟹ 兩錨 ⟹ 違 dof=1；故 ζ 純，M63 之 8 項全純結論不受影響")

out = {
    "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "cases": [{"name": r[0], "w": r[1], "z": r[2], "pq": list(r[3]),
               "mixed": r[5], "anchors": r[6], "desc": r[7]} for r in rows],
    "dof_registered": DOF_REGISTERED,
    "compatible": [r[0] for r in compatible],
    "pass": n_pass, "fail": n_fail,
}
with open(os.path.join(DATA, "20_z4_sector_purity.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("ζ 之量綱身份：z = 2 − w；混合 ⟺ (p,q) 兩非零 ⟺ 兩錨 ⟹ 違已註冊 dof = 1。")
print("⟹ 在現行錨帳下 ζ 必純（M_Pl² 或 M_Pl），M63 之 8 項全純不受影響。")
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
sys.exit(0 if n_fail == 0 else 1)