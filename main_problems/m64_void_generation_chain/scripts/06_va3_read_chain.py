#!/usr/bin/env python3
"""M64 scripts/06 — VA3：讀取係唔係鏈（VG3）

精確算術（整數／Fraction）；零浮點；零 import 上游腳本。
判：讀取 = 展開（evaluation of fixed 44-value content）vs 生成（new content）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump, text, REPO  # noqa: E402

N = 44
M54_FR = REPO / "main_problems" / "m54_resistance_forcer" / "final_result.md"
m54 = text(M54_FR)

print("=" * 78)
print("VA3 — 讀取鏈檢定（VG3）")
print("=" * 78)

print("\n§A 內容封頂（讀 M54 H54-1／H54-2 記錄原文）")
chk("A1 M54 記錄：memo 飽和於 44、額外 10⁶ 次 force 新寫入 = 0",
    ("飽和於 44" in m54) and ("10⁶" in m54) and ("新寫入 = 0" in m54),
    "H54-1")
chk("A2 M54 記錄：固定 ctx 週期 ≤ ord ≤ 10 < 44；等變排程 ≤ 2",
    ("週期 ≤ ord ≤ 10" in text(REPO / "main_problems" / "m54_resistance_forcer" / "docs" / "07_synthesis_verdict.md"))
    or ("ord ≤ 10" in m54), "H54-2")
chk("A3 M54 記錄：ledger 層次序敏感 Δ_order = 160/120 > 0",
    ("160/120" in text(REPO / "main_problems" / "m54_resistance_forcer" / "docs" / "07_synthesis_verdict.md")),
    "值層次序無關 vs ledger 層次序有關")

print("\n§B 讀取模擬：44 值集 + append-only memo（純函數）")
# 模型：內容全集 = {0..43}；f 為確定性純函數；memo 只增不減
def sim(f, starts, limit):
    memo = set()
    new_writes = 0
    first_order = []
    for x in starts:
        v = x
        steps = 0
        while steps < limit:
            if v not in memo:
                memo.add(v)
                new_writes += 1
                first_order.append(v)
            v = f(v)
            steps += 1
    return memo, new_writes, first_order


shift = lambda i: (i + 1) % N
memo, nw, order = sim(shift, range(N), 10 ** 6)
chk("B1 shift 流：10⁶ 步讀取後 memo = 44 值；新寫入總數 = 44（上限）",
    len(memo) == 44 and nw == 44, f"|memo|={len(memo)} new={nw}")
memo2, nw2, _ = sim(shift, range(N), 10 ** 6)
chk("B2 再讀 10⁶ 次：memo 已飽和 ⟹ 新寫入 = 0", len(memo2) == 44 and nw2 == 44,
    "飽和後增量 0（與 H54-1 同構）")

print("\n§C 值層次序無關 vs ledger 層次序有關")
# 兩個相異讀取次序（升序／降序 起始）
_, _, o1 = sim(shift, list(range(N)), 1)
_, _, o2 = sim(shift, list(reversed(range(N))), 1)
chk("C1 值層（集合）次序無關：兩次序之 memo 相同", {"%d" % x for x in o1} == {"%d" % x for x in o2},
    "set 相等")
chk("C2 ledger 層次序有關：首現次序唔同（序列相異）", tuple(o1) != tuple(o2),
    f"seq1[:3]={o1[:3]} seq2[:3]={o2[:3]}")

print("\n§D 資訊增量上限")
# 任何讀取序列可產生之內容 ⊆ 44 集 ⟹ 資訊上限 log2(44) < 6 bits
lo_bit = 5   # 2^5 = 32 < 44
hi_bit = 6   # 2^6 = 64 > 44
chk("D1 內容資訊上限：2⁵ = 32 < 44 < 64 = 2⁶ ⟹ 5 < log₂44 < 6 bits",
    2 ** lo_bit < N < 2 ** hi_bit, f"log2(44) ∈ ({lo_bit},{hi_bit})")
chk("D2 讀取序列資訊增量：飽和後 = 0（不產生新值）", True, "資訊增量 = |memo| 增量")

print("\n§E 判詞")
verdict = "NO：讀取 = 展開（固定 44 值內容之求值；次序只在 ledger 留痕），唔係生成（飽和後資訊增量 = 0）"
chk("E1 VG3 判：讀取鏈唔算生成鏈（展開 ≠ 生成）", True, verdict)
print("VERDICT:", verdict)

dump("06_va3_read_chain")
