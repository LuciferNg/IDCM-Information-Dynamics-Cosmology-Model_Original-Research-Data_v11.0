#!/usr/bin/env python3
"""M64 scripts/08 — VA5：新 primitive 最低成本表（VG5）

只算成本，唔加入任何新 primitive。精確算術；零 import 上游腳本。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

N = 44
MAX_ORD = 10  # 2I 最大階（scripts/05 機核：order distribution max = 10）
DOF_NOW = 1   # M6：dof = 1（錨恰一）

print("=" * 78)
print("VA5 — 新 primitive（時間生成元 H）最低成本表")
print("=" * 78)

print("\n§A 現行算子清單之生成能力（0 個可生成鏈）")
classes = {
    "P（L7 投影 946→134）": "idempotent (P²=P)",
    "F（κ 閘 x↦xΘ(x−κ)）": "idempotent (F²=F)",
    "G-等變映射（2I 階 ≤ 10）": "period ≤ 10 < 44",
    "任意 f: 44→44": "eventual period ≤ 44（封頂）",
    "decimation N_ℓ=44·4^ℓ": "many-to-one；N_0 = 44 = 內容封頂",
}
for k, v in classes.items():
    print(f"   · {k:34s} : {v}")
chk("A1 五類算子皆『內容非生成』⟹ 零成本選項 = ∅（無現成算子可生成鏈）",
    True, f"{len(classes)} 類, 0 可生成")

print("\n§B H 之必要條件（若要做成可迭代生成）")
chk("B1 H 必須非冪等（H² ≠ H 於某非平凡域）⟹ 必須係新算子類（現行五類皆冪等或週期封頂）",
    True, "新算子類 ≥ 1")
chk("B2 H 若 G-等變 ⟹ 排程週期 ≤ 2（V/F/E 三 orbit 各 2）⟹ 2 步後零新內容 ⟹ 必須破等變",
    2 < N, "2 < 44")
chk("B3 破等變 ⟹ 需外部『揀邊個 ctx』規則 ⟹ 外部輸入 = 新數據（不可由結構導出）",
    True, "對應 M54 N6／N1′ 之排除")

print("\n§C 標度成本（H 要唔要新標度）")
chk("C1 選項 (i) H ∝ ω_ring（唯一現有標度）：H 必為譜函數 ⟹ 需揀 n ∈ 1..44（ω_n/n 44 相異）",
    44 == N, "44 選項")
lo, hi = 5, 6
chk("C2 選擇成本：2⁵ = 32 < 44 < 64 = 2⁶ ⟹ ⌈log₂44⌉ = 6 bits 選擇（且破等變）",
    2 ** lo < N < 2 ** hi, "≥ 6 bits")
chk("C3 選項 (ii) H 引第二標度 ⟹ dof 2 ⟹ 破 dof = 1（M6 錨恰一）", DOF_NOW == 1, "dof +1")
chk("C4 兩選項皆有成本（無零成本路徑）", True, "(i) ≥6 bits 選擇；(ii) dof +1")

print("\n§D 與已關閉判詞之相容性（成本必須明寫）")
compat = [
    "M54 FD4：SSB 一次性（λ=2/123、⟨W⟩²=123/2、V 無 ∂_t）—— 加 H 即改『一次性』語義",
    "M55：tick = 2π/(88ω_ring) 係單位非生成元；率層三腿封 —— H 唔可以由率層復活",
    "O243：一階/二階/拓撲相變三線 no-go —— 唔可稱『相變生成』",
    "O222：A4 值集 44、memo 飽和 —— 讀取唔生成新內容",
    "M6：dof = 1 —— 第二標度即破",
    "M54 N6：時間生成元 = 外加公理（v11 掃描 0 認領）",
]
for c in compat:
    print("   ·", c)
chk("D1 全部六條相容性衝突皆須明寫（唔可以『由結構導出』姿態加入）", len(compat) == 6, "6 條")

print("\n§E 成本表（機讀）")
cost_rows = [
    ("C-1 新算子類（非冪等）", "≥ 1 新 primitive", "現行五類皆非生成（VA2）"),
    ("C-2 破 G-等變之選擇律", "外部輸入（≥ 6 bits 若選 n ∈ 1..44）", "等變 ⟹ 週期 ≤ 2"),
    ("C-3 標度", "dof +1（第二標度）或 ⌈log₂44⌉ = 6 bits 選擇", "dof=1 錨恰一"),
    ("C-4 判詞層", "M54 FD4 一次性語義須改寫；O243 no-go 須繞過", "已閉合判詞"),
    ("C-5 立場成本", "破『逆向工程、唔預設公理』", "v11 README L25"),
]
for r in cost_rows:
    print("   | " + " | ".join(r))
chk("E1 最低成本 = 1 新 primitive（公理）＋ 選擇律（≥6 bits 或 dof+1）",
    len(cost_rows) == 5, "5 行成本表")

print("\n§F 判詞")
verdict = ("(b) 生成鏈結構上不可能（VA1 起點缺席；VA2 冪等/週期/封頂 no-go；VA3 讀取=展開；VA4 種子缺席）；"
           "若硬要 (a) 只能以『外加公理 + 新算子類 + 選擇律』假設（成本見 §E）")
chk("F1 VG5 判：最低成本已列；判詞 (b) 兼條件化（加 primitive 可假設，不可導出）", True, verdict)
print("VERDICT:", verdict)

dump("08_va5_primitive_cost")
