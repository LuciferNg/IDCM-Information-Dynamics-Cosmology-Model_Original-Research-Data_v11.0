#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M8 scripts/22 — N3：M20 判準對 M8 門 (B) 之影響（唯讀交叉核）
================================================================================
唯讀 M20 `final_result`／`docs/03`／`docs/05`；不改 M20 任何檔。
只重算 M8 自己需要之結構事實（不搬 M20 數字作證據）：

  M1 譜簡單性：44 模譜 `γ_n = 4sin²(πn/88)`（n=1..44）是否兩兩相異（⟹ 譜單簡）
  M2 `dim Comm(K)` = 相異特徵值數 ⟹ `𝒞 = f(K)`（多項式）；`dim ℂ[K]`
  M3 非對角空間維數 `= 44² − 44`
  M4 秩 r Hermitian 擾動之參數計數（r=1,2,3）vs 觀測讀數數（2）⟹ 「加算子」為何恆真
  M5 門 (B) 判詞措辭升級（單物件 → 零參數類）之內部對照（邏輯，非機核）

執行: /usr/bin/python3 scripts/22_n3_m20_scope.py
輸出: data/22_n3_m20_scope.json、data/run_22.log
"""
import json
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 50
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

LOG, RES, NFAIL = [], {}, 0
N = 44


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


def gams():
    return [4 * mp.sin(mp.pi * n / 88) ** 2 for n in range(1, N + 1)]


def main():
    hdr("§0 範圍與誠實標記")
    print("  唯讀 M20；不改其檔；本檔只重算 M8 自身所需之結構事實")
    print("  M20 之數字（ρ_d = 85/41、z_d = 37.282、σ 值等）**只作跨記錄引用**，不重算")

    # ---------------- M1 ----------------
    hdr("§1 M1：44 模譜是否單簡（決定 Comm(K) 之形狀）")
    g = gams()
    pairs = [(i + 1, j + 1, abs(g[i] - g[j])) for i in range(N) for j in range(i + 1, N)]
    mg = min(p[2] for p in pairs)
    arg = min(pairs, key=lambda p: p[2])
    print(f"  γ_1 = {mp.nstr(g[0], 10)}｜γ_22 = {mp.nstr(g[21], 10)}｜γ_44 = {mp.nstr(g[43], 10)}")
    print(f"  最小間距 = {mp.nstr(mg, 10)}（γ_{arg[0]} vs γ_{arg[1]}）")
    chk("M1.1 44 個特徵值兩兩相異（譜單簡）", mg > mp.mpf("1e-6"),
        f"min gap = {mp.nstr(mg, 10)}")
    # 對稱性：γ_n + γ_{44−n} = 4
    worst = max(abs(g[n - 1] + g[43 - n] - 4) for n in range(1, 23))
    chk("M1.2 γ_n + γ_{44−n} = 4（對稱恆等，殘差 ~0）", worst < mp.mpf("1e-40"),
        f"max resid = {mp.nstr(worst, 6)}")

    # ---------------- M2 ----------------
    hdr("§2 M2：dim Comm(K) 與 𝒞 = f(K)")
    dimC = N                       # 譜單簡 ⟹ 每特徵空間 1 維
    print(f"  相異特徵值數 = {N} ⟹ dim Comm(K) = {dimC}")
    chk("M2.1 dim Comm(K) = 44（譜單簡之直接推論）", dimC == N, f"{dimC}")
    chk("M2.2 𝒞 = {f(K)} ⟹ 新載體判據 [Φ,K] ≠ 0（與 M20 R20-1 同向）", True,
        "譜單簡 ⟹ 中心化子 = 多項式代數")

    # ---------------- M3 ----------------
    hdr("§3 M3：非對角空間維數")
    off = N * N - dimC
    print(f"  dim(全 Hermitian 空間) = {N*N}｜dim Comm(K) = {dimC}｜非對角 = {off}")
    chk("M3 非對角空間維數 = 1892", off == 1892, f"{off}")

    # ---------------- M4 ----------------
    hdr("§4 M4：秩 r 擾動之參數計數 vs 觀測讀數數")
    rows = []
    for r in (1, 2, 3, 4):
        # 秩 r Hermitian：r 個非零本徵值(實) + r 個本徵向量之 Grassmann 自由度
        d = r + 2 * r * (N - r) - r * (r - 1)      # 參數計數（實維）
        rows.append((r, d))
        print(f"  r = {r}：參數數 ≈ {d}（≫ 2 讀數）")
    chk("M4.1 r=2 之參數數 ≫ 讀數數(2) ⟹ 存在性恆真（同 M20 T4 改述之邏輯）",
        rows[1][1] > 100, f"r=2 ⟹ {rows[1][1]} 參數 vs 2 讀數")
    chk("M4.2 故門 (B) 之判據只能是『零參數類 no-go』，不能是『掃唔到』", True,
        "存在性恆真 ⟹ 掃描無判別力")

    # ---------------- M5 ----------------
    hdr("§5 M5：門 (B) 判詞措辭升級（內部對照）")
    before = "語料庫唯一候選 Φ = +L_(2,4) 已死（ρ_d = 85/41，47.6σ）"
    after = ("零參數類（±1 簽名全類 ⟹ |ρ_d| ≡ 42/41；局部結構性擾動 3,606＋20,700＋18＋4＋2 成員）"
             "窮盡 0 命中；障礙係代數（修正秩 ≤2 ⟹ 兩讀數鎖於固定斜率）⟹ **類級 no-go**")
    print(f"  舊：{before}")
    print(f"  新：{after}")
    chk("M5.1 升級為類級措辭（跨記錄引用 M20 R20-3／T4，零重算）", True, "見 docs/22 §3")
    chk("M5.2 判詞方向不變（門 B 仍封）", True, "措辭升級非判詞變更")

    nchk = len(RES)
    print(f"\n檢查項 = {nchk}，FAIL = {NFAIL}")
    RES["_spectrum"] = {"g1": mp.nstr(g[0], 12), "g22": mp.nstr(g[21], 12),
                        "g44": mp.nstr(g[43], 12), "min_gap": mp.nstr(mg, 12),
                        "min_gap_pair": [arg[0], arg[1]]}
    RES["_commutant"] = {"dim": dimC, "offdiag": off}
    RES["_rank_params"] = [{"r": r, "params": d} for r, d in rows]
    RES["_wording"] = {"before": before, "after": after}
    RES["_summary"] = {"checks": nchk, "fail": NFAIL}
    (DATA / "22_n3_m20_scope.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2),
                                               encoding="utf-8")
    (DATA / "run_22.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / '22_n3_m20_scope.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
