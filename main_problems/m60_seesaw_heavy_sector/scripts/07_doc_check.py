#!/usr/bin/python3
# M60 AUDIT (doc layer) -- mechanical drift / dangling-link check across scripts, logs, data, docs.
# No numbers are re-derived here: this only checks that every number quoted in a doc is present in the
# artefact that produced it, that every script/log/data reference resolves, and that no script is orphaned.
# Deterministic, no floats, exit 1 on any violation.
import os
import re
import json

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = {k: os.path.join(HERE, k) for k in ('scripts', 'docs', 'data', 'logs')}
NP = 0
NF = 0
ROWS = []


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''))
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


def norm(s):
    return (s.replace('\u2212', '-').replace('\u2013', '-').replace('\u00d7', 'x')
             .replace('\uff0b', '+').replace('\u3000', ' '))


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


SCRIPTS = sorted(f for f in os.listdir(D['scripts']) if f.endswith('.py'))
DOCS = sorted(f for f in os.listdir(D['docs']) if f.endswith('.md'))
LOGS = sorted(f for f in os.listdir(D['logs']) if f.endswith('.txt'))
DATA = sorted(f for f in os.listdir(D['data']) if f.endswith('.json'))
print('[INFO] scripts = %d %s' % (len(SCRIPTS), SCRIPTS))
print('[INFO] docs = %d %s' % (len(DOCS), DOCS))
print('[INFO] logs = %d %s' % (len(LOGS), LOGS))
print('[INFO] data = %d %s' % (len(DATA), DATA))
print('')

# ---------------------------------------------------------------- A. scripts <-> logs <-> data
missing_log = []
missing_data = []
for s in SCRIPTS:
    stem = s[:-3]
    if not os.path.exists(os.path.join(D['logs'], stem + '.txt')):
        missing_log.append(s)
    if stem[:2] in ('01', '02', '03', '04', '05') and not os.path.exists(os.path.join(D['data'], stem + '.json')):
        missing_data.append(s)
ck('A1 every script has a stored log in logs/ (%d scripts)' % len(SCRIPTS), not missing_log, missing_log)
ck('A2 every result script (01-05) has a stored JSON in data/', not missing_data, missing_data)

SELF = '07_doc_check'
# ---------------------------------------------------------------- B. every log ends with a SUMMARY line
# (this script's OWN log is the file the shell is currently redirecting, so it is empty while we run:
#  exclude it from the log-body checks and rely on gate A1 for its existence)
bad_sum = []
for l in LOGS:
    if l.startswith(SELF):
        continue
    t = read(os.path.join(D['logs'], l))
    m = re.search(r'SUMMARY: PASS=(\d+) FAIL=(\d+)', t)
    if not m:
        bad_sum.append(l)
ck('B1 every log carries a machine-readable SUMMARY line', not bad_sum, bad_sum)

# ---------------------------------------------------------------- C. summary counts agree with the log body
bad_cnt = []
for l in LOGS:
    if l.startswith(SELF):
        continue
    t = read(os.path.join(D['logs'], l))
    m = re.search(r'SUMMARY: PASS=(\d+) FAIL=(\d+)', t)
    if not m:
        continue
    np_, nf_ = int(m.group(1)), int(m.group(2))
    if t.count('[PASS]') != np_ or t.count('[FAIL]') != nf_:
        bad_cnt.append((l, np_, nf_, t.count('[PASS]'), t.count('[FAIL]')))
ck('C1 SUMMARY counts == mechanical [PASS]/[FAIL] recount, for every log', not bad_cnt, bad_cnt)

# ---------------------------------------------------------------- D. data JSON summary agrees with log
bad_json = []
for s in SCRIPTS:
    stem = s[:-3]
    if stem.startswith(SELF):
        continue
    jp = os.path.join(D['data'], stem + '.json')
    lp = os.path.join(D['logs'], stem + '.txt')
    if not (os.path.exists(jp) and os.path.exists(lp)):
        continue
    blob = json.load(open(jp))
    m = re.search(r'SUMMARY: PASS=(\d+) FAIL=(\d+)', read(lp))
    if not m or 'summary' not in blob:
        bad_json.append((stem, 'no summary'))
        continue
    if blob['summary']['pass'] != int(m.group(1)) or blob['summary']['fail'] != int(m.group(2)):
        bad_json.append((stem, blob['summary'], m.groups()))
ck('D1 each data JSON summary equals its log summary', not bad_json, bad_json)

# ---------------------------------------------------------------- E. doc -> artifact references resolve
ref_pat = re.compile(r'(scripts|logs|data)/[0-9]{2}_[A-Za-z0-9_]+\.(py|txt|json)')
dangling = []
for d in DOCS:
    txt = read(os.path.join(D['docs'], d))
    for m in ref_pat.finditer(txt):
        rel = m.group(0)
        if not os.path.exists(os.path.join(HERE, rel)):
            dangling.append((d, rel))
ck('E1 every scripts/logs/data reference inside docs resolves to a real file', not dangling, dangling[:6])

# ---------------------------------------------------------------- F. no orphan script / no orphan doc
doc_text = '\n'.join(read(os.path.join(D['docs'], d)) for d in DOCS)
doc_text += '\n' + read(os.path.join(HERE, 'final_result.md')) + '\n' + read(os.path.join(HERE, 'README.md'))
orphan_s = [s for s in SCRIPTS if s[:-3] not in doc_text and s not in doc_text]
ck('F1 every script is cited by at least one doc (or the README/final_result)', not orphan_s, orphan_s)

# ---------------------------------------------------------------- G. CLAIM TABLE: doc number -> artefact
CLAIMS = [
    ('docs/02_r1_result.md', '23 PASS', 'logs/01_r1_cp_heavy.txt', 'SUMMARY: PASS=23 FAIL=0'),
    ('docs/02_r1_result.md', '14 PASS', 'logs/02_r1_operator_space.txt', 'SUMMARY: PASS=14 FAIL=0'),
    ('docs/03_r1_audit.md', '40 PASS', 'logs/03_r1_audit.txt', 'SUMMARY: PASS=40 FAIL=0'),
    ('docs/04_r2_composite.md', '5 PASS', 'logs/04_r2_composite.txt', 'SUMMARY: PASS=5 FAIL=0'),
    ('docs/06_receipt_m58.md', '9 PASS', 'logs/05_receipt_verify.txt', 'SUMMARY: PASS=9 FAIL=0'),
    ('docs/02_r1_result.md', '1,1,3,6,12', 'logs/00_a5lib.txt', '[1, 1, 3, 6, 12, 21]'),
    ('docs/02_r1_result.md', "0,1,3,6,12", 'logs/00_a5lib.txt', "[0, 1, 3, 6, 12, 20]"),
    ('docs/02_r1_result.md', '1,1,3,5,10,16', 'logs/01_r1_cp_heavy.txt', '[1, 1, 3, 5, 10, 16]'),
    ('docs/02_r1_result.md', '-2', 'logs/02_r1_operator_space.txt', '[-2, -2, -2, -2'),
    ('docs/02_r1_result.md', '-6', 'logs/02_r1_operator_space.txt', '-6'),
    ('docs/02_r1_result.md', '2m-k', 'logs/01_r1_cp_heavy.txt', '2m-k'),
    ('docs/04_r2_composite.md', 'deg=6', 'logs/04_r2_composite.txt', "denoms=['1', 'deg=6']"),
    ('docs/06_receipt_m58.md', '2.9387757', 'logs/05_receipt_verify.txt', '2.9387757'),
    ('docs/06_receipt_m58.md', '3.8815e40', 'logs/05_receipt_verify.txt', '3.8815e+40'),
    ('docs/06_receipt_m58.md', '35.15211', 'logs/05_receipt_verify.txt', '35.15211'),
    ('docs/06_receipt_m58.md', '1.49693e-10', 'logs/05_receipt_verify.txt', '1.49693e-10'),
    ('docs/06_receipt_m58.md', '2.5e-35', 'logs/05_receipt_verify.txt', '2.49e-35'),
    ('docs/06_receipt_m58.md', '34', 'logs/05_receipt_verify.txt', '假報數 = 34'),
]
bad_claim = []
for doc, dsub, art, asub in CLAIMS:
    dtxt = norm(read(os.path.join(HERE, doc)))
    if art == 'logs/':
        continue
    atxt = norm(read(os.path.join(HERE, art)))
    if norm(asub) not in atxt:
        bad_claim.append((doc, dsub, art, 'artifact lacks: ' + asub))
    elif norm(dsub) not in dtxt:
        bad_claim.append((doc, dsub, art, 'doc lacks: ' + dsub))
ck('G1 every (doc number <- artefact) claim resolves on BOTH sides', not bad_claim, bad_claim[:6])

# ---------------------------------------------------------------- H. total check count claimed in final_result / README
tot = 0
for l in LOGS:
    if l.startswith(SELF):
        continue
    m = re.search(r'SUMMARY: PASS=(\d+) FAIL=(\d+)', read(os.path.join(D['logs'], l)))
    if m:
        tot += int(m.group(1))
fr = norm(read(os.path.join(HERE, 'final_result.md')))
mm = re.search(r'檢查總數\s*(\d+)\s*PASS', fr)
claimed = int(mm.group(1)) if mm else None
ck('H1 total PASS across logs = %d ; final_result claims 檢查總數 %s PASS (must match exactly)'
   % (tot, claimed), claimed == tot, (tot, claimed))

# ---------------------------------------------------------------- I. four-piece set present & current
FOUR = ['README.md', 'SESSION_START.md', '01_problem_record.md', 'final_result.md']
miss = [f for f in FOUR if not os.path.exists(os.path.join(HERE, f))]
ck('I1 four-piece set present (README / SESSION_START / 01_problem_record / final_result)', not miss, miss)
fr2 = read(os.path.join(HERE, 'final_result.md'))
ck('I2 final_result records all three rounds (R1/R2/R3)',
   all(x in fr2 for x in ('R1', 'R2', 'R3')), '')
rd = read(os.path.join(HERE, 'README.md'))
ck('I3 README records the closeout verdict and the R3 scope update',
   ('negative' in rd) and ('範圍' in rd or 'R3' in rd), '')

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
os.makedirs(D['data'], exist_ok=True)
with open(os.path.join(D['data'], '07_doc_check.json'), 'w') as f:
    json.dump({'rows': ROWS, 'summary': {'pass': NP, 'fail': NF},
               'inventory': {'scripts': SCRIPTS, 'docs': DOCS, 'logs': LOGS, 'data': DATA}},
              f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)