#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 R32 收尾：審計器升級（E1 → AST、B2 → 現算、D2 去 116 殘留、加 A1f–A1i）＋ 兩支佔位閘修正。

讀入 → 改 → 寫（禁 open(p,'w').write(open(p).read())）。
"""
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(p):
    with io.open(p, encoding="utf-8") as fh:
        return fh.read()


def wr(p, s):
    with io.open(p, "w", encoding="utf-8") as fh:
        fh.write(s)


# ── 1. 14_r15_pi_audit.py 之 Z2.a 佔位閘 ─────────────────────────
p = os.path.join(ROOT, "scripts", "14_r15_pi_audit.py")
t = rd(p)
old = '''chk("Z2.a 歐氏實測：dB/dlogΛ = %s、dS/dlogΛ = %s ⟹ 比 = %s"
    % (mp.nstr(sB, 8), mp.nstr(sS, 8), mp.nstr(ratio, 8)), True, "ratio = %s" % mp.nstr(ratio, 8))'''
new = '''chk("Z2.a 歐氏實測：dB/dlogΛ = %s、dS/dlogΛ = %s ⟹ 比 = %s（健全性：兩導數有限且非零、比值有界）"
    % (mp.nstr(sB, 8), mp.nstr(sS, 8), mp.nstr(ratio, 8)),
    abs(float(sB)) > 1e-12 and abs(float(sS)) > 1e-12 and abs(float(ratio)) < 1e3,
    "ratio = %s" % mp.nstr(ratio, 8))'''
assert old in t, "14: old not found"
wr(p, t.replace(old, new))
print("14 Z2.a: placeholder -> real sanity gate")

# ── 2. 15_r16_mass_ratio_curve.py 之 Z5.b 佔位閘 ─────────────────
p = os.path.join(ROOT, "scripts", "15_r16_mass_ratio_curve.py")
t = rd(p)
old = '''chk("Z5.b T5 曲線之 x 範圍 = [%.4f, %.4f]、y 範圍 = [%.4f, %.4f]"
    % (min(xs5), max(xs5), min(ys5), max(ys5)), True, "取樣")'''
new = '''chk("Z5.b T5 曲線之 x 範圍 = [%.4f, %.4f]、y 範圍 = [%.4f, %.4f]（y 非簡併）"
    % (min(xs5), max(xs5), min(ys5), max(ys5)),
    len(set(round(v, 6) for v in ys5)) > 5 and len(set(round(v, 6) for v in xs5)) > 5,
    "相異 y 值 = %d" % len(set(round(v, 6) for v in ys5)))'''
assert old in t, "15: old not found"
wr(p, t.replace(old, new))
print("15 Z5.b: placeholder -> non-degeneracy gate")

# ── 3. 審計器：B2 現算、D2 去 116、E1 → AST ──────────────────────
p = os.path.join(ROOT, "scripts", "10_audit_verify.py")
t = rd(p)

old_b2 = '''chk("B2 水位合計 = 288/288（四件套宣稱值）", (tot_pass, tot_all) == (288, 288),
    "實算 %d/%d" % (tot_pass, tot_all))'''
new_b2 = '''# 水位【現算】，禁寫死具體總數（加支後零改動）；「文件所報 == 現算」由 D2 裁決
chk("B2 水位現算且全綠（每支 n_pass == n_total；總數不寫死）",
    tot_all > 0 and tot_pass == tot_all,
    "實算 %d/%d（%d 支）" % (tot_pass, tot_all, len(CANON)))'''
assert old_b2 in t, "B2 not found"
t = t.replace(old_b2, new_b2)

old_d2 = '''    if wat not in t and "116/116" not in t:'''
new_d2 = '''    if wat not in t:'''
assert old_d2 in t, "D2 fallback not found"
t = t.replace(old_d2, new_d2)

old_e1 = t[t.index('pat = [r"chk\\(\\s*[^,]*,\\s*True\\s*,"'):t.index('chk("E1 正典腳本零佔位閘')]
new_e1 = '''import ast

hits = []
for s in CANON:
    src = rd(os.path.join(ROOT, "scripts", s + ".py"))
    # ① AST：chk(name, True, ...) —— 不受 %-格式化、多行、tuple 逗號影響
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        hits.append("%s: SYNTAX %s" % (s, e))
        tree = None
    if tree is not None:
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                fn = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
                if fn in ("chk", "check") and len(node.args) >= 2:
                    a1 = node.args[1]
                    if isinstance(a1, ast.Constant) and a1.value is True:
                        hits.append("%s:%d 佔位 True" % (s, node.lineno))
    # ② 文字：其餘恆真型
    for pp in [r"or\\s+True\\b", r"True\\s+if\\s+False", r"and\\s+True\\b"]:
        for m in re.finditer(pp, src):
            hits.append("%s:%s" % (s, pp))
'''
t = t.replace(old_e1, new_e1)
t = t.replace('chk("E1 正典腳本零佔位閘（禁 chk(...,True,)/or True/True if False）", not hits,',
              'chk("E1 ★ 正典腳本零佔位閘（AST 級：chk(...,True)/or True/True if False）", not hits,')

# ── 4. 加 A1f–A1i（檔件對位五閘之四；A1j 即 A1）────────────────
anchor = '''# ══════════════════════════════════════════════════════════════════
# B 水位一致'''
add = '''# ── A1f/A1g/A1h/A1i：檔件對位四閘 ────────────────────────────
docs_all = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "docs", "*.md")))
readme = rd(os.path.join(ROOT, "README.md"))
canon_root = rd(os.path.join(ROOT, "01_problem_record.md"))
cov_miss = [s + ".py" for s in CANON if (s + ".py") not in readme and (s + ".py") not in canon_root]
cov_miss += [d for d in docs_all if d not in readme and d not in canon_root]
chk("A1f 正典＋README 覆蓋全部 scripts 與 docs（全名；短形式不算）", not cov_miss,
    "缺：%s" % (cov_miss[:6] or "無"))

rerun = re.findall(r"for f in \\$\\(ls ([^)]+)\\)", readme)
globs = rerun[0].split() if rerun else []
covered = []
for g in globs:
    covered += [os.path.basename(x)[:-3] for x in glob.glob(os.path.join(ROOT, g))]
gmiss = [s for s in CANON if s not in covered]
audit_last = bool(re.search(r"for f in \\$\\(ls [^)]*\\).*?done\\s*\\n\\s*/usr/bin/python3 scripts/10_audit_verify\\.py",
                            readme, re.S))
chk("A1g README 重跑指令 glob 覆蓋全部正典支，且審計支排最後", not gmiss and audit_last,
    "glob=%s｜缺=%s｜審計最後=%s" % (globs or "無", gmiss[:5] or "無", audit_last))

stale = []
for s in CANON:
    sp = os.path.join(ROOT, "scripts", s + ".py")
    lp = os.path.join(ROOT, "logs", s + ".txt")
    if os.path.getmtime(lp) < os.path.getmtime(sp) - 5:
        stale.append(s)
chk("A1h 每支 logs 新鮮（mtime(log) ≥ mtime(script) − 5s）", not stale, "落後：%s" % (stale or "無"))

secs = re.findall(r"^## (§[^\\s（(]+)", canon_root, re.M)
dups = sorted({x for x in secs if secs.count(x) > 1})
chk("A1i 正典 `## ` 節號唯一", not dups, "重複：%s（共 %d 節）" % (dups or "無", len(secs)))

# ══════════════════════════════════════════════════════════════════
# B 水位一致'''
assert anchor in t
t = t.replace(anchor, add, 1)
wr(p, t)
print("audit: B2 live, D2 no-116, E1 AST, A1f-A1i added")
print("check count now:", t.count('chk("'))
