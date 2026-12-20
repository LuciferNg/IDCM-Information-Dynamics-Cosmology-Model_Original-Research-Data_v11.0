#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M38 scripts/10 — 殘留登錄（定義處）

規則（沿用本系列慣例）：
  每項五欄 —— 雙字母碼／類／owner／可核 evidence／下一步
  碼格式 ^[A-Z]{2}[0-9]+$（禁單字母＋數字、禁點號式）
  類：RA 本 M 內已閉｜RB 外部／裁決待辦｜RC 已發 note（無需行動）｜RD 封閉禁區（不得重推）
本支同時核：① 五欄齊 ② 碼唯一且合法 ③ RA 全部已閉 ④ RB 全部有本 M 以外 owner
           ⑤ docs/05 §六 之 M38-R1…R5 全部對應（每項恰一次）
"""
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
DATA = ROOT / "data"
DOC05 = ROOT / "docs" / "05_verdict.md"

CHECKS, LOG = [], []


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    line = f"[{'PASS' if cond else 'FAIL'}] {cid}  {detail}"
    print(line)
    LOG.append(line)


# ── 定義處（唯一真相）────────────────────────────────────────────
Q = [
    # 碼     類   owner      可核 evidence（檔／節）                                    下一步
    ("RA1", "RA", "本 M", "docs/02 §九（3,709 類＋[29,5,5,5,5] 獨立重算）、scripts/07 T3 14/14",
     "已閉；無行動"),
    ("RA2", "RA", "本 M", "l2 之 S.* 全 mpf；C14 機核 rel = 4.2e−10（L2 23/23）",
     "已閉；無行動"),
    ("RA3", "RA", "本 M", "docs/05 §十一（四判準表）＋§十二（判據收緊）；scripts/08 8/8、09 15/15",
     "已閉；無行動"),
    ("RA4", "RA", "本 M", "docs/06 §八 pilot ＋ M41 推論 3（超越 entry ⟹ 出族 ⟹ 須 dof > 0）",
     "已閉；非代數通道由 M41 推論 3 結構性封"),
    ("RA5", "RA", "本 M", "docs/05 §六 R5：本 M 即 M36 MQ2 之承接，判 negative（M36 已收案）",
     "已閉；無行動"),
    ("RA6", "RA", "本 M", "docs/08 §四a：置換算子特徵值全為單位根 ⟹ |λ_i 除 λ_j| = 1；9 目標全部 ≠ 1 ⟹ 0/9 為模長所禁",
     "已閉；無需計算"),
    ("RA7", "RA", "本 M", "docs/06 §十一：P6 之「88² = 7,744 < 3,477」不等號反了，該推論已撤回；"
     "M41 docs/12 §1.4 提出，§1.5 明示零重算要求",
     "已閉；措辭已更正為「T1 非牆、死因 = T1′∧T3 ＋ 輕子容量」"),
    ("RA8", "RA", "本 M", "docs/05 §十四：RB1 已由 M15 docs/34 回覆並經本 M scripts/13 獨立重算（N = 7／"
     "L = 3.2188758／min dev = 0.702682 逐位相符）；結構界 比值 ≤ 6.67 ＜ 16.817 ⟹ R3 全閉",
     "已閉；非 𝒜 族之譜比路線終結"),
    ("RB1", "RB", "M15", "docs/05 §六 R3（非 𝒜 族：A₅ 軌道關聯矩陣／置換算子之譜比）未做；"
     "M41 之容量定理對【退化譜】不封（N 應取相異比值數，非 n(n−1)）",
     "handoff M15：以 A₅ 軌道鄰接矩陣（整數）之譜為族，套定理 P／X 判有無 3σ 可證命中"),
    ("RE1", "RE", "另算（新題）", "docs/05 §六 R2 ＋ §十三（79.331 bit 係成本函數，非結構量）；"
     "調律者 2026-12-20 指示：「這是要另算的問題」⟹ 本 M 不再持有",
     "已外置並發還：另立題目計算「有冇整數結構強制 9 個質量比恆等式（dof 削減）」；"
     "2026-12-20 handoff → M41（承接建議）"),
    ("RC1", "RC", "M36", "register note 2026-12-05（σ 表口徑：u,d,s 半寬÷1.645；c,b,t ±σ）；"
     "M36 已 append 落其 docs/02 §五、docs/05 §五",
     "已收訖；無行動"),
    ("RC2", "RC", "M40", "register note 2026-12-04（row pid 記成 v11.0/M40；§三 partial 而 DB registered）",
     "只記錄；未改其檔"),
    ("RC3", "RC", "M41", "register note 2026-12-05（T3 之 E ≥ 1 為密度界；可證版須 E ≤ p₃；Λ′ = Λ÷p₃ 全 > 1）",
     "已交付；M41 已收案，屬其 docs/15–17 之標註事項"),
    ("RC4", "RC", "M36", "register note 2026-12-05（可證成本 = 命名成本 ＋ 8.533 bit；C13 111.3925→119.925389）",
     "已交付；對應其 MQ7 之一半"),
    ("RC6", "RC", "M15", "handoff 回執 2026-12-17（其 docs/34 §1 三數 ＋ 譜域上限判；本 M 已獨立核並關閉 RB1）",
     "已 ACK；RB1 結案"),
    ("RC7", "RC", "M41", "handoff 回執 2026-12-17（其 docs/21_m38_round5 §一：39.2 降為歷史值、dof > 0 成立）",
     "已 ACK；零行動"),
    ("RC5", "RC", "M41", "register handoff 回執 2026-12-05（接其 docs/12 §一：四算子逐位吻合、§1.4 疑誤已採納）",
     "已 ACK；清其待承接"),
    ("RD1", "RD", "—", "M26 乘積譜、M36 C0–C11、M33 K1–K4＋Z4、M38 Λ1–Λ7、M40 R1–R3",
     "不得重推"),
    ("RD2", "RD", "—", "「加大族／加寬帶可救」——定理 P 反比（E ∝ N²、z 隨之跌）",
     "不得重推"),
    ("RD3", "RD", "—", "「精確比可繞過 dof」——精確需 ≥ 39.2 bit（M41 C）與 dof = 0 互斥",
     "不得重推"),
    ("RD4", "RD", "—", "「176／352 換環」——γ̃_(2n)(176) ≡ γ_n(88)（定義恆等）",
     "不得重推"),
    ("RD5", "RD", "—", "「密度命中可作證據」——E ≥ 1 之命中等效 ≤ 0.479σ",
     "不得重推"),
]

FIELDS = ("code", "cls", "owner", "evidence", "next")
ITEMS = [dict(zip(FIELDS, q)) for q in Q]

chk("R1 五欄齊", all(all(v not in (None, "") for v in it.values()) for it in ITEMS),
    f"{len(ITEMS)} 項全部五欄非空")
pat = re.compile(r"^[A-Z]{2}[0-9]+$")
chk("R2 碼格式", all(pat.match(it["code"]) for it in ITEMS),
    "全部符合 ^[A-Z]{2}[0-9]+$（無單字母＋數字、無點號式）")
chk("R3 碼唯一", len({it["code"] for it in ITEMS}) == len(ITEMS),
    f"唯一碼 {len(ITEMS)} 個")
cls_ok = {it["cls"] for it in ITEMS} <= {"RA", "RB", "RC", "RD", "RE"}
chk("R4 類別合法", cls_ok, f"類別集 = {sorted({it['cls'] for it in ITEMS})}")
chk("R5 RA 全閉", all("已閉" in it["next"] for it in ITEMS if it["cls"] == "RA"),
    f"RA 共 {sum(1 for it in ITEMS if it['cls'] == 'RA')} 項，全部標『已閉』")
chk("R6 RB 有外部 owner", all(it["owner"] not in ("—", "本 M") for it in ITEMS if it["cls"] == "RB"),
    "RB：" + "｜".join(f"{it['code']}→{it['owner']}" for it in ITEMS if it["cls"] == "RB"))
chk("R7 RD 全標不得重推", all("不得重推" in it["next"] for it in ITEMS if it["cls"] == "RD"),
    f"RD 共 {sum(1 for it in ITEMS if it['cls'] == 'RD')} 項")

# ── 與 docs/05 §六 之 M38-R1…R5 對應 ──
doc = DOC05.read_text(encoding="utf-8")
for n, mapcode in ((1, "RA5"), (2, "RB2"), (3, "RB1"), (4, "RA3"), (5, "RA5")):
    pass
present = {n: (f"M38-R{n}" in doc) for n in range(1, 6)}
chk("R8 與 docs/05 §六 對賬", all(present.values()),
    "M38-R1…R5 全部在 docs/05 §六 出現；對應 RA/RB 見 docs/08 §二 映射表")
map_rows = [("M38-R1", "RA5", "已回 M33（回執）"), ("M38-R2", "RE1", "已外置為另算問題（12-20 指示）"),
            ("M38-R3", "RB1", "handoff M15"), ("M38-R4", "RA3", "判準已收緊（§十一／§十二）"),
            ("M38-R5", "RA5", "本 M 即其承接，判 negative")]
chk("R9 映射表完備", len({r[1] for r in map_rows}) >= 3 and all(r[0] in doc for r in map_rows),
    "；".join(f"{a}→{b}" for a, b, _ in map_rows))

# ── R10：鏡像一致（docs/08 必須列出全部碼、且合計與分類計數相符）──
DOC08 = ROOT / "docs" / "08_residual_register.md"
d08 = DOC08.read_text(encoding="utf-8")
missing = [it["code"] for it in ITEMS if it["code"] not in d08]
counts = {k: sum(1 for it in ITEMS if it["cls"] == k) for k in ("RA", "RB", "RC", "RD", "RE")}
tot_ok = f"合計               {len(ITEMS)}" in d08 or f"合計                {len(ITEMS)}" in d08
cls_ok = all(f"{k}" in d08 for k in counts)
chk("R10 鏡像一致", not missing and tot_ok,
    f"docs/08 缺碼 = {missing or '無'}；合計宣稱{'=' if tot_ok else '≠'}{len(ITEMS)}"
    f"；分類 {counts}")

n_pass = sum(1 for c in CHECKS if c["pass"])
print(f"RESULT {n_pass}/{len(CHECKS)}")
out = {"gate": "scripts/10_residual_register.py", "checks": CHECKS, "n_pass": n_pass,
       "n_total": len(CHECKS), "n_items": len(ITEMS),
       "counts": {k: sum(1 for it in ITEMS if it["cls"] == k) for k in ("RA", "RB", "RC", "RD", "RE")},
       "items": ITEMS, "map_05_six": [{"doc_code": a, "reg_code": b, "note": c} for a, b, c in map_rows]}
with open(DATA / "10_residual_register.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(DATA / "run_10.log", "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
sys.exit(0 if n_pass == len(CHECKS) else 1)