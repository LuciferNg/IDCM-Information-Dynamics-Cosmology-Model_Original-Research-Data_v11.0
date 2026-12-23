#!/usr/bin/python3
# M52 20_audit_verify -- 全鏈審計：檔件對位、重跑一致、數字無漂移、append-only、四件套一致。
# 唯讀：只寫 data/20_audit_verify.json、logs/20_audit_verify.txt、logs/rerun/*（不覆寫任何存檔日誌）。
import os, re, json, glob, subprocess, hashlib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCR = os.path.join(HERE, 'scripts')
LOG = os.path.join(HERE, 'logs')
DAT = os.path.join(HERE, 'data')
DOC = os.path.join(HERE, 'docs')
RERUN = os.path.join(LOG, 'rerun')
os.makedirs(RERUN, exist_ok=True)

NP = NF = 0
ROWS = []
OUT = {}


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''))
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


lg = lambda t, d='': print('[INFO] ' + t + ((' | ' + str(d)) if d != '' else ''))

# ---------------------------------------------------------------- 檔件對位（含歷史別名）
# 歷史偏移：腳本 08..12 之存檔日誌／數據用上一號（07..11）。以別名表顯式記錄，不改名、不改史。
ALIAS = {
    '08_r7_equivalence_audit': '07_r7_equivalence_audit',
    '09_r8_twoflavon': '08_r8_twoflavon',
    '10_r9_genericity': '09_r9_genericity',
    '11_r10_threecondensate': '10_r10_threecondensate',
    '12_r11_relation_max': '11_r11_relation_max',
}
NO_DATA = {'07_r6b_normaliser', 'probe_inv', 'probe_m50_conv', 'probe_m50_conv2', 'probe_m50_v3',
           'probe_r8_channels', 'probe_sym2_rep', 'probe_1channel_image', 'probe_image_ratio',
           'probe_a1a2_rank', 'probe_gen_pair', 'probe_invariance_check', 'probe_foundation_control', 'probe_p3_antisym', 'probe_v4_axis'}

scripts = sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(SCR, '*.py')))
logs = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(LOG, '*.txt')))
datas = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(DAT, '*.json')))
FROZEN_RE = re.compile(r'\.run\d+_FROZEN$')
frozen = set(x for x in logs if FROZEN_RE.search(x))
logs_main = [x for x in logs if x not in frozen and not x.startswith('20_audit_verify')]
lg('scripts / logs(main) / data', (len(scripts), len(logs_main), len(datas)))

# 期望：每個腳本一支日誌（本名或別名）
missing_log, missing_data = [], []
for s in scripts:
    if s == '20_audit_verify':
        continue
    stem = ALIAS.get(s, s)
    if stem not in logs_main:
        missing_log.append(s)
    if s not in NO_DATA and stem not in datas:
        missing_data.append(s)
ck('A1 每支腳本都有對應日誌（本名或已記錄之歷史別名）', not missing_log, missing_log)
ck('A2 每支非 probe 腳本都有 data json（或已聲明無 data）', not missing_data, missing_data)

known = set(scripts) | set(ALIAS.values())
datas_main = [x for x in datas if not FROZEN_RE.search(x) and not x.startswith('20_audit_verify')]
orphan_log = [x for x in logs_main if x not in known]
orphan_data = [x for x in datas_main if x not in known and x not in NO_DATA]
ck('A3 無孤兒日誌／數據（每支都溯源到腳本；凍結檔另計）', not orphan_log and not orphan_data,
   {'orphan_log': orphan_log, 'orphan_data': orphan_data})

# 凍結檔必須被文檔提及
fro = sorted(set(FROZEN_RE.sub('', x) for x in frozen))
docall = ''.join(open(p).read() for p in glob.glob(os.path.join(DOC, '*.md')))
rootall = ''.join(open(p).read() for p in [os.path.join(HERE, x) for x in
                  ('01_problem_record.md', 'README.md', 'SESSION_START.md', 'final_result.md')])
whole = docall + rootall
ck('A4 每個凍結檔（run1/run2_FROZEN）都在文檔中有記錄', all(f in whole for f in fro), fro)

# ---------------------------------------------------------------- 文檔覆蓋：R1..R18 每輪有 doc
rounds = ['R%d' % i for i in range(1, 19)] + ['R6b']
miss_doc = [r for r in rounds if not re.search(r'(?<![A-Za-z0-9])%s(?![0-9])' % re.escape(r), docall)]
ck('A5 R1–R18（含 R6b）每輪都有 docs 條目', not miss_doc, miss_doc)

# ---------------------------------------------------------------- 重跑一致（本輪核心）
def parse_counts(txt):
    return txt.count('[PASS]'), txt.count('[FAIL]')


RERUN_RES = {}
SKIP = {'20_audit_verify'}


def _run_one(s):
    path = os.path.join(SCR, s + '.py')
    try:
        pr = subprocess.run(['/usr/bin/python3', path], capture_output=True, text=True, timeout=5400,
                            env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
        out = pr.stdout + pr.stderr
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b'').decode() if isinstance(e.stdout, bytes) else (e.stdout or '')
        out = out + '\n[TIMEOUT]\n'
    with open(os.path.join(RERUN, s + '.txt'), 'w') as f:
        f.write(out)
    return s, out


from concurrent.futures import ThreadPoolExecutor
import sys
TARGETS = [s for s in scripts if s not in SKIP]
REUSE = '--reuse-reruns' in sys.argv
if REUSE:
    # 增量模式：重用本 session 之全量重跑產物；硬守衛 = 重跑檔 mtime 必須不早於腳本 mtime
    FRESH, stale = {}, []
    for s in TARGETS:
        rp = os.path.join(RERUN, s + '.txt')
        sp = os.path.join(SCR, s + '.py')
        if os.path.exists(rp) and os.path.getmtime(rp) >= os.path.getmtime(sp):
            FRESH[s] = open(rp).read()
        else:
            stale.append(s)
    ck('A0 增量模式：所有重跑產物之 mtime 不早於其腳本（無 stale）', not stale, stale)
    if stale:
        with ThreadPoolExecutor(max_workers=6) as ex:
            for k, v in ex.map(_run_one, stale):
                FRESH[k] = v
else:
    with ThreadPoolExecutor(max_workers=6) as ex:
        FRESH = dict(ex.map(_run_one, TARGETS))

for s in TARGETS:
    new = FRESH[s]
    stem = ALIAS.get(s, s)
    old_p = os.path.join(LOG, stem + '.txt')
    old = open(old_p).read() if os.path.exists(old_p) else ''
    same = (new == old)
    RERUN_RES[s] = {'archive': stem, 'byte_identical': same,
                    'rerun_counts': parse_counts(new), 'archive_counts': parse_counts(old),
                    'exit_marker': '[TIMEOUT]' in new}
    lg('rerun %-26s counts=%s identical=%s' % (s, parse_counts(new), same), '')

bad_counts = {k: v for k, v in RERUN_RES.items() if v['rerun_counts'] != v['archive_counts']}
ck('A6 重跑閘數與存檔日誌一致（全 %d 支）' % len(RERUN_RES), not bad_counts,
   {k: (v['rerun_counts'], v['archive_counts']) for k, v in bad_counts.items()})
notid = [k for k, v in RERUN_RES.items() if not v['byte_identical']]
ck('A7 重跑輸出與存檔逐 byte 相同（決定性／已定種；全 %d 支）' % len(RERUN_RES), not notid, notid)
OUT['rerun'] = RERUN_RES

# ---------------------------------------------------------------- data json summary 對位
drift = {}
for s in scripts:
    if s in NO_DATA or s in SKIP:
        continue
    stem = ALIAS.get(s, s)
    p = os.path.join(DAT, stem + '.json')
    if not os.path.exists(p):
        continue
    try:
        blob = json.load(open(p))
    except Exception as e:
        drift[s] = 'unreadable: %s' % e
        continue
    sm = blob.get('summary')
    rc = RERUN_RES.get(s, {}).get('rerun_counts')
    if sm and rc and (sm.get('pass'), sm.get('fail')) != rc:
        drift[s] = {'json': sm, 'rerun': rc}
ck('A8 每個 data json 之 summary 與重跑一致', not drift, drift)

# ---------------------------------------------------------------- 文檔所報閘數 vs 重跑
def doc_counts(path):
    t = open(path).read()
    m = re.findall(r'(\d+)\s*(?:PASS|P)\s*/\s*(\d+)\s*(?:FAIL|F)', t)
    m += [(a, b) for a, b in re.findall(r'PASS\s*=\s*(\d+)\s*FAIL\s*=\s*(\d+)', t)]
    return set((int(a), int(b)) for a, b in m)


doc_mismatch = {}
for s, v in RERUN_RES.items():
    if s in SKIP or s.startswith('probe_'):
        continue
    p, f = v['rerun_counts']
    hits = [os.path.basename(d) for d in glob.glob(os.path.join(DOC, '*.md')) if (p, f) in doc_counts(d)]
    if not hits:
        doc_mismatch[s] = (p, f)
ck('A9 每支非 probe 腳本之重跑閘數（PASS/FAIL）在 docs 中有被引用', not doc_mismatch, doc_mismatch)

# ---------------------------------------------------------------- append-only 更正節存在
a7 = '§附註三' in open(os.path.join(DOC, '06_r3_result.md')).read()
a8 = '§附註二' in open(os.path.join(DOC, '23_r11_result.md')).read()
orig = ('任何 stabilizer' in open(os.path.join(DOC, '06_r3_result.md')).read()
        and 'rank = 非零質量數' in open(os.path.join(DOC, '23_r11_result.md')).read())
ck('A10 append-only：更正節存在（docs/06 §附註三、docs/23 §附註二）', a7 and a8, (a7, a8))
ck('A11 append-only：被更正之原文仍在（未被刪改）', orig, orig)

# ---------------------------------------------------------------- 四件套狀態一致
def state_of(path):
    t = open(path).read()
    m = re.search(r'^state:\s*(\S+)', t, re.M)
    v = re.search(r'^verdict:\s*(\S+)', t, re.M)
    return (m.group(1) if m else None), (v.group(1) if v else None)


piece = {}
for name in ('01_problem_record.md', 'SESSION_START.md', 'README.md'):
    piece[name] = state_of(os.path.join(HERE, name))
OUT['four_piece_state'] = piece
ck('A12 四件套 registry block 內 state/verdict 三檔一致且 = partial/partial',
   all(v == ('partial', 'partial') for v in piece.values()), piece)

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DAT, '20_audit_verify.json'), 'w') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
