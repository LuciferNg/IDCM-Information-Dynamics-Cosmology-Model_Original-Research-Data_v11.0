#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M27 scripts/02 — T1 協變性 no-go：Δ 標籤係 22 物理軌之 Z₂ 雙覆蓋

核心（零參數、純組合、無觀測量）：
  946 對在 ℤ_44 旋轉下分解為 22 軌，不變量 δ = min(Δ, 44−Δ) ∈ 1..22。
  Δ（43 個標籤）= 22 軌之雙覆蓋：δ<22 每軌兩標籤 {δ, 44−δ}；δ=22 每軌一標籤。
  ⟹ 任何由 ℤ_44-協變資料（spectral datum）誘導之扇區分割，必為 δ 之函數。
  ⟹ 依 Δ mod 3 之三分把同一物理軌之兩標籤分派到不同世代 ⟹ 非協變 ⟹ 非結構扇區。
判準跑前寫死（S1 協變性、S2 計數、S3 覆蓋數）。輸出 data/02_covariance_no_go.json。
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

LINES = []
PASS = 0
FAIL = 0


def say(s=""):
    LINES.append(s)
    print(s)


def chk(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        say("  ✅ %-60s %s" % (name, detail))
    else:
        FAIL += 1
        say("  🔴 %-60s %s" % (name, detail))
    return bool(cond)


N = 44
DELTAS = list(range(1, N))     # 43 標籤
S42 = list(range(1, 43))       # 42 = 43 ∖ {43}


def delta_of(p):
    a, b = p
    return b - a


def cyc(p):
    a, b = p
    d = b - a
    return min(d, N - d)


pairs = [(a, b) for a in range(1, N + 1) for b in range(a + 1, N + 1)]
CLS = {d: [(a, a + d) for a in range(1, N - d + 1)] for d in DELTAS}

say("=" * 78)
say("M27 scripts/02 — 協變性 no-go（Z₂ 雙覆蓋 / mod-3 三分非協變）")
say("=" * 78)

# ---------------------------------------------------------------- §A 雙覆蓋
say("\n§A Δ 標籤 → 物理軌（δ）之雙覆蓋結構")
byc = {}
for d in DELTAS:
    byc.setdefault(cyc((1, 1 + d)), []).append(d)
sizes = {k: len(v) for k, v in byc.items()}
chk("δ 類數 = 22", len(byc) == 22, "22 個 δ ∈ 1..22")
chk("δ<22 每類 2 標籤、δ=22 每類 1 標籤（21×2+1=43）",
    sum(1 for k in byc if sizes[k] == 2) == 21 and sizes[22] == 1,
    "2 標籤類 %d、1 標籤類 %d" % (sum(1 for k in byc if sizes[k] == 2),
                                  sum(1 for k in byc if sizes[k] == 1)))
chk("43 = 2·21 + 1", 2 * 21 + 1 == 43, "%d" % (2 * 21 + 1))
# 軌大小：δ<22 → 44；δ=22 → 22
osz = {k: (N - byc[k][0]) + (N - byc[k][1]) if sizes[k] == 2 else N - 22 for k in byc}
chk("物理軌大小：δ<22 ⟹ 44、δ=22 ⟹ 22；Σ = 946",
    all(osz[k] == 44 for k in byc if k < 22) and osz[22] == 22 and sum(osz.values()) == 946,
    "21×44 + 1×22 = %d" % sum(osz.values()))

say("  δ : " + " ".join("%3d" % k for k in range(1, 23)))
say("  %-24s %s" % ("δ→標籤集", " ".join("%d:{%s}" % (k, ",".join(map(str, byc[k])))
                                          for k in range(1, 23))))

# ---------------------------------------------------------------- §B 協變性定理
say("\n§B 協變性定理：ℤ_44-協變量必為 δ 之函數 ⟹ mod-3 三分非協變")
cov_ok = []
for d in DELTAS:
    cov_ok.append((d, cyc((1, 1 + d))))
bad = [(d, 44 - d) for d in range(1, 22) if d % 3 != (44 - d) % 3]
chk("mod-3 類與 δ 類不相容：同一 δ 類之兩標籤落在不同 mod-3 類",
    len(bad) == 14, "14/21 雙標籤軌被切開")
chk("同軌兩標籤同 mod-3 類者 = 7（Δ≡1 之 7 個 δ<22）",
    21 - len(bad) == 7, "%d" % (21 - len(bad)))
split_table = {str(d): {"partner": 44 - d, "same_mod3": d % 3 == (44 - d) % 3}
               for d in range(1, 22)}
say("  σ-對（Δ,44−Δ）之 mod-3 分派：")
for d in range(1, 22):
    say("    Δ=%2d ≡ %d  ↔  %2d ≡ %d   %s"
        % (d, d % 3, 44 - d, (44 - d) % 3, "同類" if d % 3 == (44 - d) % 3 else "🔴 跨類"))

# 在 42 集上（Δ=43 被排除後）
bad42 = [(d, 44 - d) for d in range(1, 22) if 44 - d <= 42 and d % 3 != (44 - d) % 3]
chk("42 集上完整 σ-對 = 20；其中跨 mod-3 類 = 14",
    len([1 for d in range(1, 22) if 44 - d <= 42]) == 20 and len(bad42) == 14,
    "20 對中 14 對被切開（70%）")

# ---------------------------------------------------------------- §C 協變三分之計數
say("\n§C 協變 14/14/14 三分之精確計數（42 集）")
n_pairs_full = len([1 for d in range(1, 22) if 44 - d <= 42])   # 20
singles = [d for d in S42 if 44 - d not in S42 and d != 44 - d]  # {1}
fixed = [d for d in S42 if d == 44 - d]                          # {22}
chk("42 集結構：20 完整 σ-對 + 2 孤點 {1, 22}",
    n_pairs_full == 20 and singles == [1] and fixed == [22],
    "20×2 + 1 + 1 = %d" % (20 * 2 + 2))
# 協變三分：以 δ 類為單位分配（不可切開）；sector 大小 14 = 7 對 或 6 對+2 孤點
n_cov_labelled = math.comb(20, 7) * math.comb(13, 7)
chk("協變 14/14/14 三分之計數（世代有序）= C(20,7)·C(13,7)",
    n_cov_labelled == 77520 * 1716,
    "%d" % n_cov_labelled)
chk("mod-3 三分不在協變族內", len(bad42) > 0,
    "⟹ 結構（協變）層無法選出 mod-3 三分：%d 個協變三分與之無關" % n_cov_labelled)

# ---------------------------------------------------------------- §D δ 版 mod-3
say("\n§D 若把 mod-3 意圖『協變地』施加於 22 軌（δ mod 3）")
cnt = {r: [k for k in range(1, 23) if k % 3 == r] for r in (0, 1, 2)}
chk("δ mod 3 之三分大小 = 8/7/7（非 14/14/14）",
    len(cnt[1]) == 8 and len(cnt[2]) == 7 and len(cnt[0]) == 7,
    "δ≡1:%d｜δ≡2:%d｜δ≡0:%d" % (len(cnt[1]), len(cnt[2]), len(cnt[0])))
chk("22 無 3-分解（3 ∤ 22）", 22 % 3 != 0, "22 = 2·11")
say("  ⟹ 協變版本之三分只能給 8/7/7（22 軌），不可能給三代等量 14/14/14")

# ---------------------------------------------------------------- §E T1 判詞
say("\n§E T1 判詞（非平凡三分存在性）")
say("""
T1 要求：存在非平凡三分（非 Δ mod 3），由結構量誘導，且類內恆定。
本輪：L1 清單（scripts/01）之 level-set 基數 ∈ {1,2,3,22,43}；
  - 22 = δ（物理軌數）；43/1 = 退化；2 = 奇偶/on-shell；3 = 僅 Δ mod 3（殘差）
⟹ 結構量誘導之三分【不存在】（除殘差映射）；mod-3 三分由協變性定理排除。
⟹ T1 = 🔴（與 NA1 同源：三分零信息）
""")

say("=" * 78)
say("PASS = %d｜FAIL = %d" % (PASS, FAIL))
say("=" * 78)

out = {
    "delta_classes": {str(k): byc[k] for k in byc},
    "orbit_sizes": {str(k): osz[k] for k in byc},
    "double_cover": "43 = 2·21 + 1",
    "sigma_split_43": {"split": len(bad), "same": 21 - len(bad)},
    "sigma_split_42": {"pairs": n_pairs_full, "split": len(bad42)},
    "split_table": split_table,
    "covariant_trisection_count_labelled": n_cov_labelled,
    "delta_mod3_sizes": {str(r): len(cnt[r]) for r in (0, 1, 2)},
    "T1": "🔴 非平凡三分不存在（L1 level ∈ {1,2,3,22,43}；mod-3 由協變性排除）",
    "pass": PASS,
    "fail": FAIL,
}
out["own_checks"] = {"script": "02_covariance_no_go", "n_pass": PASS,
                     "n_total": PASS + FAIL, "n_fail": FAIL}

with open(os.path.join(DATA, "02_covariance_no_go.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_02_covariance_no_go.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

sys.exit(0 if FAIL == 0 else 1)
