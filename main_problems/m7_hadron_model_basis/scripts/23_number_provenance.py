"""M7 scripts/23 — 數字溯源閘（docs ↔ data 全 corpus 掃描；半-ulp 判據）
==========================================================================================================
用途：把「文檔引用的數值」逐 token 對 `data/*.json ∪ data/run_*.log` 做溯源；不可溯源者按三類登記檔歸家：
  ① `literature`（外部文獻常數／arXiv 識別碼）　② `retired`（已作廢／已被取代之值）　③ `cross_record`（兄弟記錄之值，唯讀轉錄）
  ④ `derived`（同一腳本內派生但未落 JSON 之值）
判據：
  - 嚴格子串命中 ⟹ PASS
  - 半-ulp：`|doc − data| ≤ 0.5×10^(−doc 小數位)` ⟹ PASS（忠實捨入，非漂移）
  - 其餘 ⟹ 須在登記檔 ⟹ 否則 FAIL
排除：hex 片段誤配（`9f4912eab557…` 之 `9e3368`）以「前一字元為 [0-9a-f] 且無小數點」規則剔除。
輸出 data/34_number_provenance.json
"""
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
M7 = os.path.abspath(os.path.join(HERE, ".."))
OUT = {"module": "M7", "script": "23_number_provenance.py", "checks": []}
NP = [0, 0]

TOK = re.compile(r"-?\d+(?:\.\d+)?[eE][+-]?\d+|-?\d+\.\d{4,}")
NUM = re.compile(r"-?\d+(?:\.\d+)?[eE][+-]?\d+|-?\d+\.\d+")

REG = {
    "literature": {
        "134.9768": "PDG 2024 m(pi0) [MeV]",
        "139.57039": "PDG 2024 m(pi+-) [MeV]",
        "1306.2287": "arXiv id 1306.2287 (Borsanyi et al., BMW)",
        "1807.05556": "arXiv id 1807.05556 (MILC 18)",
        "2411.04268": "arXiv id 2411.04268 (FLAG Review 2024)",
    },
    "retired": {},
    "cross_record": {
        "2.1498": "M4 Q1: m_u spanning readout (M7 does NOT endorse/quote as evidence)",
        "2.559508099": "M4 canonical X = 42667 by 16670",
        "2.4987": "M5 two-body upper bound on |Delta0|",
        "3.16e7": "M10 docs 06 rho_th",
        "4e11": "M10 docs 06 observed rho",
        "229.9426": "O209 MASS table |dm_11| (input to scripts 12)",
        "360.2429": "O209 MASS table |dm_9| (input to scripts 12)",
        "18.2290": "M4 docs/29 舊錨 chi2（⟨O⟩_Σ = 1.4980）；M4 docs/47 已更新為 18.9723，本 M docs/37 逐字轉錄",
        "7.332386364": "M5 docs/60 回執轉錄：g(0) = 2581/352（與本 M 閉式 Fraction 零差）",
        "-3.667613636": "M5 docs/60 回執轉錄：g(44) = −1291/352（與本 M 閉式 Fraction 零差）",
        "3.748112": "M5 docs/60 回執轉錄：其 v2 basis 之 k₀",
        "513.6262": "M5 docs/60 回執轉錄：其 v2 basis 之 ħc/a₀（MeV·fm）",
    },
    "derived": {
        "0.0634": "scripts 14 sensitivity: sigma with statistical+symmetrised syst only",
        "0.43692": "scripts 14: distance of (1-eps) misread from prediction, in sigma",
        "-18.350342": "scripts 07 metrics corr_pct (audit-harness output; quoted in docs 17 and 01)",
        "1.0196": "scripts 07 metrics mc_ratio (audit-harness output; quoted in docs 17 and 01)",
        "9e3368": "NOT a quantity: sha256 hex fragment used as the worked example of the hex-artifact rule in docs 34",
        "0.0072": "docs 37: chi2 difference 18.9723 (M4 docs/47) minus 18.9651 (M7 K3n) = 0.0072 (取位差)",
        "5.2472222222": "docs 37: M2 receipt value = bound 585.609194574 / (4 * M0 27.9009145112) = 5.2472222222",
        "3.748155": "scripts 02b（w = v² 約定）擬合之 |c|，轉錄於 docs/10 §五 與 docs/37 §九.2",
    },
}
REGFLAT = {}
for k, d in REG.items():
    for v, why in d.items():
        REGFLAT[v] = (k, why)


def ok(name, cond, got, want, note=""):
    NP[0] += 1
    NP[1] += 1 if cond else 0
    print(f"  {'✅' if cond else '🔴'} {name:<50} {got}" + (f" | want {want}" if want else "") + (f"  {note}" if note else ""))
    OUT["checks"].append(dict(item=name, pass_=bool(cond), got=str(got), want=str(want), note=note))


def hdr(s):
    print("\n" + "=" * 96 + f"\n{s}\n" + "=" * 96)


SELF_JSON = {"07_audit_full_chain.json", "04_doc_consistency.json", "08_handoff_matrix.json"}

hdr("§1 建池（data／json ∪ logs／run_*.log；自身審計產物排除）")
pool_str, pool_f = set(), []
for f in glob.glob(os.path.join(M7, "data", "*.json")):
    if os.path.basename(f) in SELF_JSON:
        continue
    for m in NUM.finditer(open(f, encoding="utf-8", errors="ignore").read()):
        pool_str.add(m.group(0))
        try:
            pool_f.append(float(m.group(0)))
        except ValueError:
            pass
for f in glob.glob(os.path.join(M7, "data", "run_*.log")):
    b = os.path.basename(f)
    if b.startswith(("run_07_", "run_04_", "run_08_", "run_23_")):
        continue
    for m in NUM.finditer(open(f, encoding="utf-8", errors="ignore").read()):
        pool_str.add(m.group(0))
        try:
            pool_f.append(float(m.group(0)))
        except ValueError:
            pass
print(f"    池：字串 {len(pool_str)}、浮點 {len(pool_f)}")
ok("池非空（≥500 字串）", len(pool_str) >= 500, len(pool_str), ">=500")


def hexart(tok, txt, pos):
    """hex 片段誤配：前一字符屬 [0-9a-f] 且該 token 無小數點"""
    if "." in tok:
        return False
    return pos > 0 and txt[pos - 1].lower() in "0123456789abcdef"


def traced(tok):
    if tok in pool_str or tok.lstrip("-") in pool_str:
        return "substr"
    try:
        x = float(tok)
    except ValueError:
        return None
    mant = re.split(r"[eE]", tok)[0]
    dec = len(mant.split(".")[1]) if "." in mant else 0
    tol = 0.5 * 10 ** (-dec)
    for p in pool_f:
        if abs(p - x) <= tol:
            return "half-ulp"
    return None


hdr("§2 逐文檔掃描（docs ∪ 四件套）")
files = sorted(glob.glob(os.path.join(M7, "docs", "*.md")))
files += [os.path.join(M7, f) for f in ("README.md", "final_result.md", "SESSION_START.md", "01_problem_record.md")]
orphans, arts = {}, {}
for f in files:
    raw = open(f, encoding="utf-8", errors="ignore").read()
    txt = raw.replace("\u2212", "-").replace(",", "")
    for m in TOK.finditer(txt):
        t = m.group(0)
        if hexart(t, txt, m.start()):
            arts.setdefault(os.path.basename(f), []).append(t)
            continue
        if traced(t) or t in REGFLAT:
            continue
        orphans.setdefault(os.path.basename(f), []).append(t)
n_orph = sum(len(v) for v in orphans.values())
print(f"    hex 誤配剔除 {sum(len(v) for v in arts.values())} 個；未溯源 {n_orph} 個")
for k, v in sorted(orphans.items(), key=lambda kv: -len(kv[1])):
    print(f"      {k}: {len(v)} → {sorted(v)[:6]}")
ok("全 corpus 數值可溯源（嚴格子串 ∨ 半-ulp ∨ 登記檔）", n_orph == 0, n_orph, 0)

hdr("§3 登記檔完整性（每條須有來源說明）")
bad = [v for v, (k, why) in REGFLAT.items() if not str(why).strip()]
ok("登記檔每條皆有來源說明", not bad, len(bad), 0)

print("\n" + "=" * 96)
print(f"結果：{NP[1]}/{NP[0]} PASS")
OUT.update(npass=NP[1], ntotal=NP[0],
           metrics=dict(pool_str=len(pool_str), pool_f=len(pool_f), orphans=n_orph,
                        hex_artifacts=sum(len(v) for v in arts.values())),
           registries={k: list(v.keys()) for k, v in REG.items()},
           orphan_detail=orphans)
json.dump(OUT, open(os.path.join(M7, "data", "34_number_provenance.json"), "w"), ensure_ascii=False, indent=1)
print("JSON → data/34_number_provenance.json")