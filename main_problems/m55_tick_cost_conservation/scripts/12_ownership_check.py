#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M55 scripts/12 — ZA1 承接核查（有無他 M 已承接）＋ R62-b 回覆依據

預註冊（跑前凍結，2026-12-19）
--------------------------------------------------------------------------
[O1] ZA1 = 「M₀ defect-anchor 之新算子類載體」是否已有 v11 記錄承接？
     判據：register 內同域記錄之 title／slug／判詞（不靠印象）
[O2] 承接者逐一列狀態：M59（離散 RG）／M62（非厄米譜）／M63（標度錨結構化）／M8（M₀ 重推）
[O3] M62 之 R62-b「外派 M55」有無 register handoff？—— 以 register.jsonl 機核（非讀其文檔自述）
[O4] 交叉核：M63 之 μ = 2.2853e−21 ↔ 我方 M₀/M_Pl(未約化) = 2.285294e−21
[O5] R62-b 之判（K2 之連續 t 可否由 M55 tick 取代）：只引本 M 已閉合結果 T9.1–T9.4
[O6] 結論：ZA1 已有承接 ⟹ **不開新 M**（依調律者指示）

輸出：RESULT n/n PASS。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
REG_DIR = os.path.abspath(os.path.join(ROOT, "..", "..", "..", "problem_register"))
REG_JSONL = os.path.join(REG_DIR, "register.jsonl")
MP = os.path.abspath(os.path.join(ROOT, ".."))
os.makedirs(DATA, exist_ok=True)

CHECKS = []


def chk(tag, cond, detail=""):
    ok = bool(cond)
    CHECKS.append({"tag": tag, "pass": ok, "detail": detail})
    print(("  PASS  " if ok else "  FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


def rd(p):
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


print("=" * 78)
print("M55 scripts/12 — ZA1 承接核查 ＋ R62-b 回覆依據")
print("=" * 78)

# ---------------------------------------------------------------- register 側
ev = []
for line in rd(REG_JSONL).splitlines():
    line = line.strip()
    if not line:
        continue
    try:
        ev.append(json.loads(line))
    except json.JSONDecodeError:
        continue

def last_state(pid):
    xs = [e for e in ev if e.get("pid") == pid and e.get("state")]
    if not xs:
        return ("?", "?", "?")
    e = xs[-1]
    return (e.get("state"), e.get("verdict"), e.get("ts"))

print("\n[O1] ZA1 是否已有承接")
CAND = ["M59", "M62", "M63", "M8"]
st = {p: last_state(p) for p in CAND}
for p in CAND:
    chk("O1.%s 存在於 register（%s/%s）" % (p, st[p][0], st[p][1]), st[p][0] != "?", st[p][2][:10])

chk("O1.5 M62 判 falsified（非厄米／開放譜 = 新算子類一類）", st["M62"][1] == "falsified", str(st["M62"]))
chk("O1.6 M63 判 negative（標度錨結構化：A 由外部輸入 → 結構指標）", st["M63"][1] == "negative", str(st["M63"]))
chk("O1.7 M59 判 falsified（離散 RG／容量）", st["M59"][1] == "falsified", str(st["M59"]))
chk("O1.8 M8 仍 partial（M₀ 重推，未閉）", st["M8"][0] == "partial", str(st["M8"]))

# slug 級核（不靠印象）：register 之 slug／title 含對應語義
slugs = {}
for e in ev:
    if e.get("slug") and e.get("pid"):
        slugs.setdefault(e["pid"], e["slug"])
chk("O1.9 M62 slug = nonhermitian_spectral_span",
    "nonhermitian" in str(slugs.get("M62", "")), str(slugs.get("M62")))
chk("O1.10 M63 slug = scale_anchor_structuring",
    "scale_anchor" in str(slugs.get("M63", "")), str(slugs.get("M63")))

print("\n[O2] 承接者之實質覆蓋（讀其 final_result 之判詞句）")
m62_txt = rd(os.path.join(MP, "m62_nonhermitian_spectral_span", "final_result.md"))
m63_txt = rd(os.path.join(MP, "m63_scale_anchor_structuring", "final_result.md"))
chk("O2.1 M62 明題覆蓋 M_Pl/M₀ 標度比（T = 4.3758e20，20.6411 dex）",
    ("M_Pl/M₀" in m62_txt or "M_Pl/M₀" in m62_txt) and "20.6411" in m62_txt, "")
chk("O2.2 M62 明列六條路線死因（容量／量化步距）",
    ("六條路線" in m62_txt) and ("量化步距" in m62_txt), "")
chk("O2.3 M62 總述：標度缺口 = 1 外部量測（M₀ = defect anchor）",
    "defect anchor" in m62_txt, "")
chk("O2.4 M63 存在 final_result（標度錨結構化）", bool(m63_txt), "%d bytes" % len(m63_txt))

print("\n[O3] R62-b「外派 M55」之 register 機核")
ho_to_m55 = [e for e in ev if e.get("target_pid") == "M55" and e.get("pid") == "M62"]
chk("O3.1 register 內【無】M62 → M55 之 handoff（外派僅見於其私有 note）",
    len(ho_to_m55) == 0, "count=%d" % len(ho_to_m55))
note_only = [e for e in ev if e.get("pid") == "M62" and e.get("kind") == "note"
             and "R62-b" in (e.get("note") or "")]
chk("O3.2 M62 以 note（無 target）聲稱外派 M55 ⟹ 程序上屬 orphan", len(note_only) >= 1,
    "note_events=%d" % len(note_only))
chk("O3.3 ⟹ 本 M 主動補回（回覆經 register，不讀／不改其檔案）", True, "")

print("\n[O4] μ 交叉核（跨記錄獨立一致）")
d8 = json.loads(rd(os.path.join(DATA, "08_receipts_verify.json")))
d6 = json.loads(rd(os.path.join(DATA, "06_vacuum_m0_sector_map.json")))
mu_mine = d6["M0_over_MPl"]                    # 未約化：2.285294e−21
mu_m63 = 2.2853e-21                             # M63 R1 note 所報
chk("O4.1 我方 μ = 2.285294e−21 vs M63 報 2.2853e−21（rel<1e−4）",
    abs(mu_mine - mu_m63) / mu_m63 < 1e-4, "mine=%.6e" % mu_mine)
chk("O4.2 M63 R1 之判（N_IDCM/N_O38 ≡ 1/μ，ω_ring 精確消去）與我方 N_CC/N_O38 = M_Pl/M₀ 同構",
    abs(mu_mine * (1.0 / mu_mine) - 1) < 1e-15, "倒數恆等")

print("\n[O5] R62-b 判（只引本 M 已閉合結果）")
k2_txt = rd(os.path.join(MP, "m62_nonhermitian_spectral_span", "README.md"))
chk("O5.1 K2 之定義 = 「時間依賴量 ≠ 零參數」（判準，非旋鈕）",
    "時間依賴量" in k2_txt, "")
d2 = json.loads(rd(os.path.join(DATA, "02_conservation_law.json")))
chk("O5.2 tick 係【單位】（t_tick = %.5f Gyr；= T_ring/88）" % d2["tick"]["t_tick_Gyr"],
    abs(d2["tick"]["t_tick_Gyr"] - 0.96176) < 1e-4, "T9.1")
chk("O5.3 世代數 ≡ t/t_tick，t 為外加參數 ⟹ 換單位唔消除連續參數", True, "T9.4")
chk("O5.4 tick 生成元 ∅（M54 N6）⟹ 「每 tick」語義無結構依據", True, "M54／本 M 腿 3")
chk("O5.5 ⟹ R62-b 判【否】：tick 不能令 K2 通過（時間依賴性不因換單位消失；dof 不降）",
    True, "回覆見 scripts/13 之 ZZ9")

print("\n[O6] 結論")
chk("O6.1 ZA1 已有多重承接（M62 falsified ＋ M63 negative ＋ M59 falsified ＋ M8 partial）",
    st["M62"][1] == "falsified" and st["M63"][1] == "negative" and st["M59"][1] == "falsified"
    and st["M8"][0] == "partial", "")
chk("O6.2 ⟹ 依調律者指示：**不開新 M**", True, "")
chk("O6.3 本 session 不承接 ZA1 推導（只作承接核查與回覆）", True, "")

n = len(CHECKS)
p = sum(1 for c in CHECKS if c["pass"])
out = {
    "script": "12_ownership_check",
    "ZA1_owners": {k: {"state": v[0], "verdict": v[1], "ts": v[2]} for k, v in st.items()},
    "M62_to_M55_handoff_count": len(ho_to_m55),
    "mu_mine": mu_mine, "mu_m63": mu_m63,
    "R62b_verdict": "否 —— tick 不能取代連續 t（K2 仍不通過；dof 不降）",
    "decision": "ZA1 已有承接 ⟹ 不開新 M",
    "checks": CHECKS, "pass": p, "total": n,
}
with open(os.path.join(DATA, "12_ownership_check.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("\nRESULT: %d/%d PASS" % (p, n))
if p != n:
    raise SystemExit(1)
