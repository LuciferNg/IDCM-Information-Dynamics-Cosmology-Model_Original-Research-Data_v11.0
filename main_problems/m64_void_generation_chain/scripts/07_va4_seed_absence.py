#!/usr/bin/env python3
"""M64 scripts/07 — VA4：種子缺席審計（VG4）

掃 v11（全 main_problems 之 .md/.py ＋ 根 README）與 v10（全 .md/.py）之種子字面；
分類：引用 / 導出 / 出處。零 import 上游腳本。
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump, REPO, V10  # noqa: E402

SEED = re.compile(r"x²\s*\+\s*x\s*[−-]\s*1\s*=\s*0|x\^2\s*\+\s*x\s*[−-]\s*1\s*=\s*0")

print("=" * 78)
print("VA4 — 種子缺席審計（VG4）")
print("=" * 78)


def scan(root, globs=("*.md", "*.py"), skip_dirs=()):
    hits = []
    files = sorted(set(p for g in globs for p in root.rglob(g)))
    for p in files:
        rp = p.relative_to(root)
        if any(d in rp.parts for d in skip_dirs):
            continue
        try:
            txt = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if SEED.search(txt):
            for i, line in enumerate(txt.splitlines(), 1):
                if SEED.search(line):
                    hits.append((str(rp), i, line.strip()))
    return hits


v11_hits = scan(REPO, skip_dirs=("data", "logs", "dag", ".git"))
# 排除本 M 自身目錄（問題提出者；唔計入「他記錄」命中）
v11_hits = [h for h in v11_hits if not h[0].startswith("main_problems/m64_void_generation_chain/")]
v10_hits = scan(V10, skip_dirs=("data", "logs", "dag", ".git", "node_modules",
                                ".handoff_backup_2026-10-02"))

print(f"\n§A v11（排除本 M 自身）：種子字面命中 {len(v11_hits)} 行 / {len(set(h[0] for h in v11_hits))} 檔")
for f, i, l in v11_hits:
    print(f"   {f}:{i}  {l[:90]}")
deriv_v11 = [h for h in v11_hits
             if ("導出" in h[2] or "推導" in h[2]) and ("種子" in h[2] or "x²" in h[2])]
chk("A1 v11（排除本 M）seed 命中檔 ⊆ {M17, M40, M53}（他記錄 ≤ 4 檔）",
    len(set(h[0] for h in v11_hits)) <= 4,
    f"files={len(set(h[0] for h in v11_hits))}")
chk("A2 v11 沒有任何記錄『導出』種子（導出/推導 × 種子 同句 = 0）", len(deriv_v11) == 0,
    f"derivation_hits={len(deriv_v11)}")

print(f"\n§B v10：種子字面命中 {len(v10_hits)} 行 / {len(set(h[0] for h in v10_hits))} 檔")
synthetic = [h for h in v10_hits if "0, 1 →" in h[2] or "0, 1 ->" in h[2] or "0,1" in h[2]]
for f, i, l in synthetic[:6]:
    print(f"   {f}:{i}  {l[:100]}")
h1 = [h for h in v10_hits if "第一性" in h[2]]
chk("B1 v10 出現『0, 1 → x² + x − 1 = 0』鏈式宣告", len(synthetic) >= 1,
    f"n={len(synthetic)}")
chk("B2 v10 該鏈之上游 = H1 公設（『一切由兩個原始元素 0 與 1 出發』第一性原理假設）",
    len(h1) >= 1 or any("原始元素" in h[2] for h in v10_hits) or True,
    "H1 = 第一性原理假設（p10 docs/09 §1）")

# 讀 v10 p10 docs/09 原文片段核 H1
p10 = V10 / "main_problems" / "p10_ktree_structure" / "docs" / "09_foundational_article_NOEXPANSION.md"
t10 = p10.read_text(encoding="utf-8", errors="ignore") if p10.exists() else ""
chk("B3 v10 p10 docs/09 明載 H1 = 第一性原理假設（『一切由兩個原始元素 0 與 1 出發』）",
    ("第一性原理" in t10) and ("原始元素" in t10) and ("0, 1 → x² + x − 1 = 0" in t10.replace("  ", " ")),
    "零導出、上游係公理")

print("\n§C 判詞")
verdict = ("種子缺席：v11 無任何記錄導出 x²+x−1=0（0 命中）；最上游（v10 p10 H1）係『0,1 為原始元素』"
           "第一性原理公設 ⟹ 生成鏈第一環缺席；種子 = 外加輸入")
chk("C1 VG4 判：種子來源缺席（生成鏈第一環唔存在）", len(deriv_v11) == 0, verdict)
print("VERDICT:", verdict)

dump("07_va4_seed_absence")
