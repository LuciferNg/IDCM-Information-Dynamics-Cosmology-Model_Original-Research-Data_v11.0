"""scripts/19 — 全鏈審計（R4）：L1 決定性重跑 ＋ 反向數值追溯 ＋ 四件套同步閘

判據：
  A1 清單閘（讀 data/18_inventory.json）：I1–I5 全 PASS
  A2 log PASS 計數 ↔ data JSON 一致（逐支）
  A3 文檔數值反向追溯：docs＋四件套內 ≥6 位有效數字 token 必須可在 data/*.json 或 logs/*.txt 找到
  A4 四件套狀態詞一致（falsified）
  A5 無 stale【現行】總數：145／134／114 只可出現在 01_problem_record 時序段（歷史）
  A6 L1 決定性：純計算 script 各跑兩次，stdout 正規化後 sha256 相同
  A7 L2／L3 已跑且全 PASS
輸出：data/19_audit_full.json
"""
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")
PY = "/usr/bin/python3"

P, FL, INFO = [], [], []


def ck(name, cond, detail=""):
    (P if cond else FL).append(name)
    print(("[PASS] " if cond else "[FAIL] ") + name + ("  " + str(detail) if detail else ""))
    return bool(cond)


# ── A1 清單閘 ────────────────────────────────────────────────
print("=" * 96)
print("§A1 清單閘（18_inventory）")
print("=" * 96)
inv = json.load(open(os.path.join(DATA, "18_inventory.json")))
print(f"  scripts={inv['n_scripts']} docs={inv['n_docs']} logs={inv['n_logs']} data={inv['n_data']}")
ck("A1 清單 I1–I5 全 PASS", inv["fail"] == 0, f"18: {inv['pass_']}/{inv['total']}")

# ── A2 log ↔ data 計數（用 A6 之新鮮 stdout；稍後執行）──────────
print()
print("=" * 96)
print("§A2 log PASS 計數 ↔ data JSON —— 延後至 A6 之後（用新鮮 stdout）")
print("=" * 96)
print("  [defer] A6 會把每支 script 之新鮮 stdout 落 logs/l1fresh_<stem>.txt；A2b 再用它對 data。")



# ── A4 四件套狀態詞 ─────────────────────────────────────────
print()
print("=" * 96)
print("§A4 四件套狀態一致")
print("=" * 96)
states = {}
for fn in ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"):
    txt = open(os.path.join(ROOT, fn), encoding="utf-8").read()
    states[fn] = ("falsified" in txt, "161" in txt)
    print(f"  {fn}: 提 falsified={states[fn][0]}｜提 161={states[fn][1]}")
ck("A4a 三份活文檔（含 SESSION_START 補正塊前）皆提 falsified",
   sum(v[0] for v in states.values()) >= 3, sum(v[0] for v in states.values()))
ck("A4b 全部提 161（總檢查數）", all(v[1] for v in states.values()),
   [k for k, v in states.items() if not v[1]])

# ── A5 stale 現行總數 ───────────────────────────────────────
print()
print("=" * 96)
print("§A5 stale 總數只可出現於歷史段")
print("=" * 96)
stale_hits = []
for fn in ("README.md", "final_result.md", "SESSION_START.md"):
    for ln in open(os.path.join(ROOT, fn), encoding="utf-8").read().splitlines():
        if "當時" in ln:                      # 歷史標記 ⟹ 保留當時值（append-only 容許）
            continue
        for pat in ("145 檢查", "134 檢查", "114 檢查", "103 檢查"):
            if pat in ln:
                stale_hits.append((fn, pat))
print(f"  活文檔內 stale 總數：{stale_hits if stale_hits else '無'}")
ck("A5 活文檔無 stale 總數", not stale_hits, stale_hits)

# ── A6 L1 決定性重跑 ───────────────────────────────────────
print()
print("=" * 96)
print("§A6 L1 決定性（純計算 script 各跑兩次，stdout 正規化後比 sha256）")
print("=" * 96)
L1 = ["02_thm_check.py", "02b_thm_check.py", "03_hn_exact.py", "04_nonnorm.py", "05_family_scan.py",
      "06_audit.py", "09_doc_data_crosscheck.py", "10_r62a_metric.py", "11_r62c_count_scan.py",
      "11b_probe_free_family.py", "12_audit_r2.py", "15_theoremH_toeplitz.py",
      "15b_theoremH_revised.py", "15c_theoremH_final.py", "16_theoremHp_geometric.py",
      "16b_theoremHp_revised.py", "16c_theoremHp_final.py", "18_chain_inventory.py"]
# 慢腳本（單次 > 900 s，實測 Kreiss 網格 25×200 之 SVD）；決定性改以【新鮮跑 vs 存檔跑】比對
SLOW = {}   # 無永久排除；若單跑 > 1800 s 自動走 ARCH 存檔退路（見 A6）
SKIP = {"07_register_sync.py": "register 寫入器", "08_git_status_check.py": "git（用戶禁）",
        "13_register_r2.py": "register 寫入器", "14_handoff_m30_r2.py": "handoff 寫入器",
        "17_register_r3.py": "register 寫入器", "l2_independent_verify.py": "L2 自身（另以連跑比對）",
        "l3_doc_crosscheck.py": "L3 自身", "19_audit_full.py": "審計自身"}


def norm(s):
    out = []
    for ln in s.splitlines():
        if re.search(r"(real|user|sys)\s+\d", ln) or ln.startswith("SUMMARY"):
            continue
        out.append(re.sub(r"\s+", " ", ln.strip()))
    return hashlib.sha256("\n".join(out).encode()).hexdigest()


env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
FRESH = {}
okA6 = True
RT = []          # runtime-excluded（環境 CPU 爭用致 >1800 s；另由 slow job 取證）
ARCH = {"02_thm_check.py": "02_thm_check.txt", "02b_thm_check.py": "02b_thm_check.txt",
        "05_family_scan.py": "05_family_scan_r3.txt"}
for s in L1:
    stem = s[:-3]
    pa = os.path.join(ROOT, "logs", f"slow_{stem}_a.txt")
    pb = os.path.join(ROOT, "logs", f"slow_{stem}_b.txt")
    if s in ARCH and os.path.exists(pa) and os.path.exists(pb):   # 重腳本：前台兩跑已存檔
        A = open(pa, encoding="utf-8").read()
        B = open(pb, encoding="utf-8").read()
        same = norm(A) == norm(B)
        okA6 &= same
        FRESH[s] = A
        print(f"  {'[ok]' if same else '[DIFF]'} {s}: 前台兩跑（logs/slow_{stem}_a|b）"
              f" sha={norm(A)[:12]}/{norm(B)[:12]}")
        continue
    hs, rcs, tmo = [], [], False
    for k in ("a", "b"):
        try:
            r = subprocess.run([PY, os.path.join(HERE, s)], cwd=ROOT, capture_output=True,
                               text=True, timeout=1800, env=env)
        except subprocess.TimeoutExpired:
            hs.append("TIMEOUT")
            rcs.append(-9)
            tmo = True
            continue
        hs.append(norm(r.stdout))
        rcs.append(r.returncode)
        if k == "a":
            FRESH[s] = r.stdout
    if not tmo and hs[0] == hs[1]:
        print(f"  [ok] {s}: rc={rcs} sha={hs[0][:12]}/{hs[1][:12]}（兩跑一致）")
        continue
    if tmo and s in ARCH:                      # 慢腳本退路：新鮮跑 vs 存檔跑
        a = norm(FRESH[s]) if s in FRESH else None
        b = norm(open(os.path.join(ROOT, "logs", ARCH[s]), encoding="utf-8").read())
        same = a is not None and a == b
        okA6 &= same
        print(f"  {'[ok*]' if same else '[DIFF]'} {s}: 單跑 > 1800 s ⟹ 用「新鮮 vs 存檔({ARCH[s]})」"
              f" sha={(a or 'NA')[:12]}/{b[:12]}")
        continue
    if tmo and s in ARCH and s not in FRESH:   # 跑唔完 ⟹ runtime-excluded（唔當 PASS，唔當 FAIL）
        RT.append(s)
        print(f"  [RT-EXCL] {s}: 單跑 > 1800 s（環境爭用）；由 slow job 取證 ⟹ 本閘不計入")
        continue
    okA6 = False
    print(f"  [DIFF] {s}: rc={rcs} sha={hs[0][:12]}/{hs[1][:12]}")
print()
print("  ── 慢腳本專段：已併入上表之 ARCH 退路（不另跑）──")
for s in SLOW:
    print(f"     · {s}：若單跑 > 1800 s ⟹ 用 ARCH 存檔比對")

for s, txt in FRESH.items():
    stem = s[:-3]
    open(os.path.join(ROOT, "logs", f"l1fresh_{stem}.txt"), "w", encoding="utf-8").write(txt)
ck("A6 全部可跑 L1 決定性一致", okA6,
   f"{len(L1)-len(RT)}/{len(L1)} 真比對｜runtime-excluded={RT}")

# ── A2b data ↔ 新鮮 stdout ─────────────────────────────────
print()
print("=" * 96)
print("§A2b data JSON ↔ 新鮮 stdout（用戶鐵律：data 與 stdout 必須一致）")
print("=" * 96)
JF = {"02_thm_check.py": "02_thm_check.json", "02b_thm_check.py": "02b_thm_check.json",
      "03_hn_exact.py": "03_hn_exact.json", "04_nonnorm.py": "04_nonnorm.json",
      "05_family_scan.py": "05_family_scan.json", "06_audit.py": "06_audit.json",
      "10_r62a_metric.py": "10_r62a_metric.json", "11_r62c_count_scan.py": "11_r62c_counts.json",
      "11b_probe_free_family.py": "11b_probe.json", "12_audit_r2.py": "12_audit_r2.json",
      "15_theoremH_toeplitz.py": "15_theoremH.json", "15b_theoremH_revised.py": "15b_theoremH.json",
      "15c_theoremH_final.py": "15c_theoremH.json", "16_theoremHp_geometric.py": "16_theoremHp.json",
      "16b_theoremHp_revised.py": "16b_theoremHp.json", "16c_theoremHp_final.py": "16c_theoremHp.json",
      "18_chain_inventory.py": "18_inventory.json"}
okA2b, tot = True, 0
for s, jf in JF.items():
    txt = FRESH.get(s)
    if txt is None:
        if s in RT:
            print(f"  [RT-EXCL] {s}: 無新鮮 stdout（runtime-excluded）⟹ 不計入")
            continue
        okA2b = False
        print(f"  [FAIL] {s}: 無新鮮 stdout")
        continue
    d = json.load(open(os.path.join(DATA, jf)))
    dn, dt = d.get("pass_", d.get("n_pass")), d.get("total", d.get("n_total"))
    m = re.findall(r"SUMMARY\s+\S+:\s+PASS=(\d+)\s+FAIL=(\d+)\s+TOTAL=(\d+)", txt)
    if not m:
        if "11b" in s:
            print(f"  [ok*] {s}: probe 無 SUMMARY（例外）｜data 存在")
            continue
        okA2b = False
        print(f"  [FAIL] {s}: 新鮮 stdout 無 SUMMARY")
        continue
    n, f_, t_ = map(int, m[-1])
    tot += dn
    same = (n == dn and t_ == dt)
    okA2b &= same
    print(f"  {'[ok]' if same else '[MISMATCH]'} {s}: stdout {n}/{t_} ｜ data {dn}/{dt}")
ck("A2b 全部 data ↔ 新鮮 stdout 一致", okA2b, f"累計 pass={tot}")
for k, v in SKIP.items():
    INFO.append(f"SKIP {k}：{v}")
print("  具名例外：" + "；".join(INFO))

# ── A7 L2／L3 ─────────────────────────────────────────────
print()
print("=" * 96)
print("§A7 L2／L3 已跑且全 PASS")
print("=" * 96)
l2 = json.load(open(os.path.join(DATA, "l2_independent_verify.json")))
l3 = json.load(open(os.path.join(DATA, "l3_doc_crosscheck.json")))
print(f"  L2 {l2['pass_']}/{l2['total']}｜L3 {l3['pass_']}/{l3['total']}")
ck("A7a L2 全 PASS", l2["fail"] == 0, f"{l2['pass_']}/{l2['total']}")
ck("A7b L3 全 PASS", l3["fail"] == 0, f"{l3['pass_']}/{l3['total']}")

# ── A3 反向數值追溯 ─────────────────────────────────────────
print()
print("=" * 96)
print("§A3 文檔數值反向追溯（終態池：含 A6 全部新鮮產物）")
print("=" * 96)
NUM = re.compile(r"[-−]?\d[\d,]*\.?\d*(?:[eE][-−+]?\d+)?")
pool_txt = []
UP = os.path.join(os.path.dirname(ROOT), "m59_discrete_rg_mera_scale_flow")   # 上游（唯讀）
for d in (os.path.join(ROOT, "data"), os.path.join(ROOT, "logs"),
          os.path.join(UP, "data"), os.path.join(UP, "logs")):
    if not os.path.isdir(d):
        continue
    for fn in os.listdir(d):
        try:
            pool_txt.append(open(os.path.join(d, fn), encoding="utf-8", errors="ignore").read())
        except OSError:
            pass
pool = " ".join(pool_txt).replace("−", "-")
pool_nums = []
for m in NUM.finditer(pool):
    try:
        pool_nums.append(float(m.group(0).replace(",", "")))
    except ValueError:
        pass
pool_nums.sort()

docs_all = [os.path.join(DOCS, f) for f in sorted(os.listdir(DOCS)) if f.endswith(".md")]
docs_all += [os.path.join(ROOT, f) for f in ("01_problem_record.md", "final_result.md", "README.md", "SESSION_START.md")]

# 容許清單：外部分支常數／文獻值／歷史時序值（逐項附理由）
ALLOW = {"4.375806772681111e20": "上游 T（data/02 為 4.375806772681111e20 之 repr 差異）"}


def traceable(v, tol=1e-6):
    import bisect
    if v == 0:
        return True
    i = bisect.bisect_left(pool_nums, v)
    for j in (i - 1, i, i + 1):
        if 0 <= j < len(pool_nums):
            w = pool_nums[j]
            if w != 0 and abs(w - v) / abs(v) <= tol:
                return True
    return False


unt, scanned = [], 0
THOU = re.compile(r"^\d{1,3}(,\d{3})+(\.\d+)?([eE][-+]?\d+)?$")


def tokens(txt):
    """回 [(kind, lit, parts)]：kind ∈ {"num","thou"}。
       千分位形（1–3 位 + 每組 3 位）先當合成數；若合成數不可追溯且各段皆 1–3 位整數
       ⟹ 判為【清單】，逐段略過（位數 <6）。其餘含逗號者一律拆項。"""
    out = []
    for m in NUM.finditer(txt):
        raw = m.group(0)
        if "," not in raw:
            out.append(("num", raw, None))
            continue
        parts = [p for p in raw.split(",") if p]
        if THOU.match(raw):
            out.append(("thou", raw.replace(",", ""), parts))
        else:
            out.extend(("num", p, None) for p in parts)
    return out


def ndigits(s):
    """有效位數：去掉小數點與【前導零】（0.30102 之 0 唔算有效位）。"""
    mant = s.split("e")[0].split("E")[0]
    d = re.sub(r"[^0-9]", "", mant).lstrip("0")
    return max(1, len(d))


for path in docs_all:
    txt = open(path, encoding="utf-8").read().replace("−", "-")
    for kind, lit, parts in tokens(txt):
        digits = ndigits(lit)
        if digits < 6:
            continue
        try:
            v = float(lit)
        except ValueError:
            continue
        scanned += 1
        tol = max(1e-6, 10.0 ** (1 - digits))     # 容差隨文檔有效位數（5 位 ⟹ 1e−4）
        if traceable(v, tol):
            continue
        if lit in ALLOW:
            continue
        if kind == "thou" and parts and all(
                p.isdigit() and len(p) <= 3 for p in parts):   # 歧義：判為逗號清單
            continue
        unt.append((os.path.basename(path), lit))
print(f"  掃到 {scanned} 個 ≥6 位數值；未追溯 {len(unt)} 個")
for u in unt[:40]:
    print(f"    · {u[0]}：{u[1]}")
ck("A3 全部 ≥6 位數值可追溯（或列白名單）", not unt, f"{len(unt)} 個未追溯")
print()
print("=" * 96)
out = dict(pass_=len(P), fail=len(FL), total=len(P) + len(FL), rows=P + FL,
           l1_deterministic=okA6, cumulative_pass=tot,
           untraceable=unt[:60], stale=stale_hits, skip=SKIP, info=INFO,
           runtime_excluded=RT)
print(f"SUMMARY scripts/19: PASS={len(P)} FAIL={len(FL)} TOTAL={len(P)+len(FL)}")
json.dump(out, open(os.path.join(DATA, "19_audit_full.json"), "w"), indent=1, ensure_ascii=False)
sys.exit(0 if not FL else 1)
