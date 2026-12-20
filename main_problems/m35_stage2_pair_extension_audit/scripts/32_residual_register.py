#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/32 — 殘留問題權威清單（定義處；docs/28 為鏡像）
產物: data/32_residual_register.json

編碼：雙字母＋數字（RA 本 M 可動／RB 外部已移交／RC 已結不再攻）
每項必備：內容／判詞現狀／下一刀（或 0 可動）／kill 條件／產權
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RA = []

RB = []

RC = [
    {"id": "RC1", "item": "味值層不可由 𝒯 導出", "state": "closed",
     "detail": "容量 9.8856964 bit < 需求 14.0768156 bit；三閘無交集；耦合二分夾死",
     "verdict": "結案（不可識別邊界條件）"},
    {"id": "RC2", "item": "T3 域壁通道", "state": "closed",
     "detail": "架構內空集（無暴脹、無 SSB 紀元）",
     "verdict": "結案（通道無對象）"},
    {"id": "RC3", "item": "律 A 三形態（質量預言／量級律／排序律）", "state": "closed",
     "detail": "M4 附註二全埋葬；本 M 6! 族獨立重現 min 4.3822 dex",
     "verdict": "結案（外部）"},
    {"id": "RC4", "item": "bit 帳圓整差（12.0069281 vs 12.0064264）", "state": "closed",
     "detail": "差 5.0e−4，屬 M19 圓整；精確值落 scripts/26",
     "verdict": "結案"},
    {"id": "RC5", "item": "4m_22² − m_h² 標籤（float64 vs 精確）", "state": "closed",
     "detail": "dps=60 得 0.0；−1.8e−12 = machine epsilon；「gap」「發散」措辭作廢",
     "verdict": "結案（M28 指正）"},
    {"id": "RC6", "item": "壁張力公約 A／B 之 σ 分歧", "state": "closed",
     "detail": "兩錨（μ²=2、g₄=24λ）唯一解 = 公約 B ＋ v²=61.5 ⟹ σ = 115.9655 M₀³",
     "verdict": "結案"},
    {"id": "RC7", "item": "v10 α = φ² 律在 v11 未審", "state": "closed",
     "detail": "由 M4 附註二隨律 A 一併埋葬（α 不可分：z(φ²) = +0.17）",
     "verdict": "結案"},
    {"id": "RC8", "item": "docs/09 系列「1 未判（目標錯配）」", "state": "closed",
     "detail": "docs/09 §七 已更正為全死（N4 → DEAD）",
     "verdict": "結案"},
    {"id": "RC9", "item": "c–τ 之 C_f 近似相等（Δ/σ = 2.07）", "state": "closed",
     "detail": ("scripts/34 決定性：z = 2.066858083763371（Δ = 0.014363 dex、σ = 0.006949）；"
                "36 對中 rank 4/36、LEE p = 1.3949；恆等式 Δln C = Δln m − Δln γ 精確成立（無結構 dof）；"
                "S2 配對下同對 z = 56.76 ⟹ 現象係配對依賴；達 5σ 需 c 質量精度優於 0.66%"),
     "verdict": "結案（巧合 ＋ 量度限制；非理論缺口）"},
    {"id": "RC10", "item": "canonical registry 覆蓋率", "state": "closed",
     "detail": "scripts/35 擴至 43 值（全綁來源；A13 閘門），trace 孤兒 62 → 58",
     "verdict": "結案（≥30 且零斷鏈）"},
    {"id": "RC11", "item": "數字 trace 孤兒", "state": "closed",
     "detail": ("scripts/37 分類 26 個：21 圓整顯示（與池中值在顯示精度內相等）、"
                "5 跨記錄自報（M4/M17/v10 O123/v10 O238）、0 未溯源；scripts/38 另重算 6 個內文比值"),
     "verdict": "結案（0 未溯源）"},
    {"id": "RC12", "item": "「容量不足」論證之測度依賴", "state": "closed",
     "detail": ("scripts/36：13 個純結構容量候選中 3 個 ≥ 需求 14.0768156 bits"
                "（C(88,3) = 16.7437、176² = 14.9189、C(44,4) = 17.0506）"
                "⟹ bit 論證降為輔助；RC1 支柱改列三閘 no-go ＋ 盲測 0/8 ＋ 六出口 ＋ M20/M33"),
     "verdict": "結案（結論不變，支撐結構更正）"},
    {"id": "RC13", "item": "n = 22 閾值共振（4m_22² = m_h²）", "state": "closed",
     "detail": ("M28 docs/13 閉環：μ² ≡ γ_{N_d/2} = 2 ⟹ m_h = 2m_22 為結構身份；21 通道全開、n = 22 恰在閾值（β = 0）；"
                "Γ_total = 1.2578976 MeV、Γ/m_h = 1.594%、τ = 5.23264e−22 s ⟹ 窄共振，無真發散"),
     "verdict": "結案（外部 M28 已裁；本 M 零下游重算）"},
    {"id": "RC14", "item": "三體算子（|dm|₃）作味載體", "state": "closed",
     "detail": ("scripts/40 兩變體（A：X³ 三點矩；B：V 三迴路）—— D3 可算成立，但預言側零內容："
                "A S3 = 1.393368、9! p = 1.000000、LEE p = 0.271490；B S3 = 1.940277、9! p = 1.000000、LEE p = 0.834040；"
                "二體對照 S2 = 0.587228（已埋葬）。機制：|dm|₃ 對 n 單調遞減、質量單調遞增 ⟹ 反向"),
     "verdict": "結案（內容層 no-go；非結構層不可能）"},
    {"id": "RC15", "item": "176 環（分形雙覆蓋）之殼層地位", "state": "closed",
     "detail": ("scripts/41：譜層 max|E_176(2k) − E_88(k)| = 0.0（精確重合）；但 |dm| 算子層 dev 中位 1.373351、"
                "max 2.761313；Spearman = +1.000000、冪律 b = 1.073899（rms 0.244）⟹ 純單調重參數化；"
                "logscore 0.587228 → 0.690091（更差）"),
     "verdict": "結案（無新信息之新譜；不增味 bit、不救質量律）"},
    {"id": "RC16", "item": "兩套指派不相容（fermion→mode vs mode→fermion）", "state": "closed",
     "detail": ("M4 docs/56 附註三裁：兩者皆非正典，問題本身 ill-posed ——（a）O238 之 mode→fermion 係單調配對，"
                "由 |dm| 與質量同向遞減之構造決定；（b）M14/O233 之 fermion→mode 依賴未註冊之味指數（docs/48 H3、"
                "M14、O140 皆判該映射不存在）⟹ 立正典＝把後驗配對升格"),
     "verdict": "結案（外部裁定；N59 理由改為『正典未立、問題 ill-posed』）"},
    {"id": "RC17", "item": "|dm| 構造之產權與可移植性", "state": "closed",
     "detail": ("本 M 已獨立重建（std_A5 = 1.536211 命中，ddof=1）；律 A 全埋葬但構造可移植，"
                "惟不得附任何質量對應陳述；方法層改為先驗指派族枚舉（M4 建議，本 M 已採用）"),
     "verdict": "結案（構造可移植、無質量語義）"},
    {"id": "RC18", "item": "M29 E₈ 枚舉發還（RB4）", "state": "closed",
     "detail": ("M29 2026-12-20T06:24 回執：E₈ 分塊全枚舉係其 12-03 交付本身，已 closed —— runA 220/220（56.8 h）、"
                "runA2 220/220（58.5 h）、未剪枝 3,679,075,400 態、雙跑 digest 逐字節相同、Q3 尾鏈相對差 1.456e−16；"
                "對本 M『② 不需』"),
     "verdict": "結案（發還撤回；RB 清零）"},
]

reg = {"RA_local": RA, "RB_external": RB, "RC_closed": RC,
       "RD_new_open": [],
       "counts": {"RA": len(RA), "RB": len(RB), "RC": len(RC), "RD": 0,
                  "total": len(RA) + len(RB) + len(RC)},
       "local_actionable": len([x for x in RA if x["state"] == "open"])}

with open(os.path.join(ROOT, "data", "32_residual_register.json"), "w", encoding="utf-8") as f:
    json.dump(reg, f, ensure_ascii=False, indent=2)

print("=== scripts/32 — 殘留問題權威清單 ===")
for cls, rows in (("RA 本 M 可動", RA), ("RB 外部移交", RB), ("RC 已結", RC)):
    print(f"[{cls}] {len(rows)} 項")
    for r in rows:
        print(f"  {r['id']}  {r['item']}  [{r['state']}]")
for r in reg["RD_new_open"]:
    print(f"  {r['id']}  {r['item']}  [{r['state']}]")
print(f"counts = {reg['counts']}｜本 M 可動 open = {reg['local_actionable']}")
print(f"data -> {os.path.join(ROOT,'data','32_residual_register.json')}")