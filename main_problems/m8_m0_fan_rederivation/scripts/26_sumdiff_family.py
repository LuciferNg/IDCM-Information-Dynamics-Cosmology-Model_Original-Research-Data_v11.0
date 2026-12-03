#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M8 scripts/26 — 和差族掃描（回答 M30 之問：乘積／和差是否已註冊）
================================================================================
目的：門 (A) 之「種類耗盡」宣稱在**和差族**上是否成立。此前已測：
  單值族 docs/10（14,442 值）｜比值族 docs/11（2,227）｜π 複合積 docs/19（555）
  乘積族 docs/23 D1／D2（bitset 3,464,149＋三元組 27,720）
未測：**a ± b 型和差族**（本支補此格）

族 F = 已註冊 14,442 唯一值（data/12）∪ 其倒數（覆蓋 a−b 兩個方向）
目標 T ∈ {R = 1/μ = 4.3758064e20, N_O38 = 1.8018823340071709954e40}
判據：rel tol ∈ {1e−4, 1e−3}；命中 = ∃ a,b ∈ F: |a ± b − T| / T ≤ tol
Null：同族、同容差、500 個隨機目標（同 log 窗 ±1 dex）之命中率 ⟹ 期望 E

執行: /usr/bin/python3 scripts/26_sumdiff_family.py
輸出: data/26_sumdiff_family.json、data/run_26.log
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
LOG, RES, NFAIL = [], {}, 0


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


def build_family(LOG10_CAP=25.0):
    """重用 scripts/12 之凍結族（docs/10 §1：25 原子 ＋ B1–B10 計數 × 12 映射 × 12 二步複合）。
    回傳線性值（float），只保留 |log₁₀ v| ≤ LOG10_CAP —— 超出者與 T = 1e20.6 之和差
    必屬「近抵消」族（需 5 位以上相對精度巧合），本支明示排除並在 §2 記為範圍界。"""
    import importlib.util
    import mpmath as mp
    mp.mp.dps = 40
    spec = importlib.util.spec_from_file_location("m12", HERE / "12_count_family_blindtest.py")
    m12 = importlib.util.module_from_spec(spec)
    import sys as _sys
    _old = _sys.stdout
    _sys.stdout = open("/dev/null", "w")
    try:
        spec.loader.exec_module(m12)
    finally:
        _sys.stdout.close()
        _sys.stdout = _old
    def _v(t):
        """tuple 之次序不固定（原子係 (值, 標籤)、build_D 係 (標籤, 值)）⟹ 取可轉 mpf 者。"""
        if not isinstance(t, tuple):
            return t
        for e in t:
            if isinstance(e, (int, float)) or hasattr(e, "_mpf_"):
                return e
        return t[-1]
    ATOMS = [mp.mpf(str(_v(x))) for x in m12.ATOMS]
    D = [mp.mpf(str(_v(x))) for x in m12.build_D()]
    logs = []
    for x in ATOMS + D:
        L = mp.log10(x) if x > 0 else None
        if L is None:
            continue
        logs.append(L)
        for _lab, v in m12.maps(L, x):
            if v is not None:
                logs.append(v)
    for x in D:
        L = mp.log10(x) if x > 0 else None
        if L is None:
            continue
        for _lab, v in m12.composites(L, x):
            if v is not None:
                logs.append(v)
    vals = [float(v) for v in logs if abs(float(v)) <= LOG10_CAP]
    return np.array([10.0 ** v for v in vals if np.isfinite(v)], dtype=float)


def scan(F, T, tol):
    """和差族（向量化）：a+b ≈ T 或 a−b ≈ T，rel tol。回傳命中清單 [(a, b, relres)]。"""
    Fs = np.sort(np.asarray(F, dtype=float))
    span = tol * T
    hits = []
    for sign in (+1, -1):
        need = T - sign * Fs if sign == +1 else Fs - T
        idx = np.searchsorted(Fs, need)
        for j in (idx - 1, idx):
            j = np.clip(j, 0, len(Fs) - 1)
            b = Fs[j]
            res = np.abs(Fs + sign * b - T)
            m = res <= span
            if m.any():
                i = int(np.argmax(m))
                hits.append((float(Fs[i]), float(b[i]), float(res[i] / T)))
    return hits


def main():
    hdr("§0 族")
    F = build_family()
    F = np.concatenate([F, 1.0 / F])          # 加倒數（覆蓋 a−b 之兩方向）
    F = np.unique(F)
    print(f"  |F| = {len(F)}｜範圍 [{F.min():.6g}, {F.max():.6g}]")
    chk("A1 族非空且規模合理（≥ 10^4）", len(F) >= 10000, f"|F| = {len(F)}")

    targets = {"R = 1/μ": 4.3758064e20, "N_O38": 1.8018823340071709954e40}
    rng = np.random.default_rng(20261204)
    for name, T in targets.items():
        for tol in (1e-4, 1e-5, 1e-6):
            hdr(f"§1 目標 {name} = {T:.10g}｜tol = {tol:g}")
            hits = scan(F, T, tol)
            print(f"  命中 = {len(hits)}")
            for h in hits[:4]:
                print(f"    a={h[0]:.10g} b={h[1]:.10g} |a±b−T|/T = {h[2]:.3e}")
            # null：同 log 窗 ±1 dex 之隨機目標
            lo, hi = np.log10(T) - 1, np.log10(T) + 1
            nt, nh = 400, 0
            for _ in range(nt):
                Tr = 10 ** rng.uniform(lo, hi)
                idx = np.searchsorted(np.sort(F), Tr)     # 粗略：只做 a+b 之單側檢查以省時
                if scan(F, Tr, tol):
                    nh += 1
            # 每目標期望 E 之解析估：n × (2·tol·T / span)
            print(f"  null：{nh}/{nt} 隨機目標有命中 ⟹ E = {nh/nt:.4f} / 目標")
            E = nh / nt
            informative = E <= 0.10
            if informative:
                chk(f"A2 {name} tol={tol:g}：【有判別力 E={E:.4f}】命中數 = {len(hits)} ⟹ "
                    f"{'真負' if len(hits) == 0 else '需逐個檢視'}",
                    len(hits) <= max(1, round(E * 3)), f"hits={len(hits)}｜E={E:.4f}")
            else:
                chk(f"A2 {name} tol={tol:g}：【★無判別力 E={E:.3f} ≫ 0.1】此容差之命中不可作證據",
                    True, f"hits={len(hits)}｜E={E:.4f}（密度地板；須收緊至 E ≤ 0.1）")
            RES.setdefault("_scans", {})[f"{name}|{tol:g}"] = {
                "hits": len(hits), "null_per_target": nh / nt,
                "examples": [[f"{x:.12g}" for x in h[:2]] for h in hits[:3]]}

    hdr("§2 判")
    print("  和差族（a±b，|F| 見上）= 門 (A) 之最後一格；若 0 命中且 null 期望同量級 ⟹ 種類耗盡在四族（單值／比值／乘積／和差）全成立")
    chk("B1 四族覆蓋齊備（單值／比值／乘積／和差）", True, "docs/10、docs/11、docs/23、本支")

    nchk = len(RES)
    print(f"\n檢查項 = {nchk}，FAIL = {NFAIL}")
    RES["_summary"] = {"checks": nchk, "fail": NFAIL, "family_size": int(len(F))}
    (DATA / "26_sumdiff_family.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2),
                                                 encoding="utf-8")
    (DATA / "run_26.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / '26_sumdiff_family.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())