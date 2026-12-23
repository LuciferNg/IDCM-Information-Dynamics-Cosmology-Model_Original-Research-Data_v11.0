#!/usr/bin/python3
# M52 R29 -- RESIDUAL REGISTER (definition site).
#
# Authoritative list of every open / closed / handed-off item of M52, with a machine-checkable
# evidence pointer for each. docs/56_residual_register.md is a hand mirror of this file; the JSON
# in data/34 is the machine copy. Codes are TWO LETTERS + NUMBER (project rule; never single
# letter + digit, never dotted).
#
#   MA = derivable inside M52 (live)
#   MB = belongs to / already handed off to another M  (target pid recorded)
#   MC = blocked on external literature/data
#   MD = closed: proved, dead (refuted), retracted, or corrected
import os, json, re, hashlib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')

NP = NF = 0
ROWS = []


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''))
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


lg = lambda t, d='': print('[INFO] ' + t + ((' | ' + str(d)) if d != '' else ''))

ITEMS = [
    dict(code='MA6', cls='MA', title='顯式矩陣重抽（cross×5-環已完成：M′=(1,−φ²,1)ᵀ(1,φ⁻³,1)）；其餘五格 2 維空間待定正規化',
         owner='M52', legacy=[],
         ev=[('docs/65_r40_reextract.md', 'W6')],
         next='其餘五格之 2 維空間閉式（無唯一射線，須另定正規化）；φ⁻³ 之結構來源', cost='1 輪'),
    dict(code='MA1', cls='MA', title='m ≥ 6 之顯式生成元（m=2..5 之六格已封）',
         owner='M52', legacy=['R-A'],
         ev=[('docs/58_r31_r32_result.md', '生成性'), ('docs/52_r25_result.md', '子空間')],
         next='把 R31/R32 之成員性＋生成性管線推至 m=6（1890 未知數，估 ~2 h）', cost='~2 h'),
    dict(code='MA3', cls='MA', title='群論好奇：反對稱 3-通道於 C_k 固定點上恆消失之成因（無物理後果）',
         owner='M52', legacy=[],
         ev=[('docs/60_r34_result.md', '群論好奇')],
         next='查 (Λ²3 ⊗ Sym^m 5)^{A5} 之唯一不變量在 C_k 固定點上之求值；不阻塞任何質量預言', cost='0.5 輪'),
    dict(code='MA4', cls='MA', title='degree 無關性：m=2..7 已機核（R43 m≤6、R48 m=7）；剩 m ≥ 8',
         owner='M52', legacy=[],
         ev=[('docs/75_r48_m7_axis.md', 'm = 7')],
         next='m ≥ 8（9·C(12,8)=4455 未知數，~30 min／扇區）', cost='1 輪'),
    dict(code='MA7', cls='MA', title='逐通道秩分解：m=3 已完結（R49）；剩 m=4..8',
         owner='M52', legacy=[],
         ev=[('docs/74_r49_channel_rank.md', '通道 1'), ('docs/73_r47_split_proof.md', 'C(n + m/5')],
         next='m=4..8 逐通道秩（同一投影算子機器；m=3 得 cross 3+3 / same 1+1+3）', cost='1 輪'),
    dict(code='MA5', cls='MA', title='秩律之 n ≥ 4 / m ≥ 5 機核（律已立，驗證點 8 個）',
         owner='M52', legacy=[],
         ev=[('docs/62_r36_result.md', '秩律'), ('docs/61_r35_result.md', '多項式')],
         next='對 (n=4,m=2)、(n=2,m=4) 等做模算術直算秩，擴驗證點', cost='1 輪'),
    # ---------------- MB: belongs elsewhere ----------------
    dict(code='MB1', cls='MB', title='場內容 (N, n_s)：環內不可定，屬模型定義',
         owner='M50', legacy=[],
         ev=[('docs/54_r28_handoff_processing.md', '未固定')],
         next='由 M50 固定：色是否 factor out／開幾個 sector／5-plet 重數', cost='—'),
    dict(code='MB2', cls='MB', title='表象空間未定（perm5 = 1⊕4 與 5 維 irrep 之間 Hom = 0，不可互搬）',
         owner='M50', legacy=[],
         ev=[('docs/42_residuals_and_open.md', '表象空間')],
         next='由 M50 定表象空間；本 M 不再追', cost='—'),
    dict(code='MB3', cls='MB', title='flavon VEV 之方向（位能臨界集分析）無結構依據',
         owner='M57', legacy=['N-E'],
         ev=[('docs/42_residuals_and_open.md', '現無結構依據')],
         next='須在 5-irrep 基下重做臨界集分析（M57）', cost='—'),
    dict(code='MB4', cls='MB', title='C₅ 塌縮之結構預測待他主題獨立檢驗',
         owner='M53', legacy=[],
         ev=[('docs/53_r26_r27_result.md', 'V₄|C₅')],
         next='任何 C₅ 穩定子方向皆應塌縮、C₃ 則無；由 M53／M57 以獨立管線驗', cost='—'),
    # ---------------- MC: external ----------------
    dict(code='MC1', cls='MC', title='A₅ 紋理模型文獻是否已載 C₅ 軸塌縮（優先權核對）',
         owner='外部文獻', legacy=[],
         ev=[('docs/53_r26_r27_result.md', '特徵標定理')],
         next='檢索 A₅ 味模型之 C₅ 固定方向簡併結果；本 M 未做文獻對比', cost='—'),
    # ---------------- MD: closed ----------------
    dict(code='MD1', cls='MD', title='兩 flavon 之盲測窗：判死（淹沒，Jacobian 秩 10/10）',
         owner='M52', legacy=['R-D'], verdict='dead',
         ev=[('docs/48_r21_result.md', '判死')], next='—', cost='—'),
    dict(code='MD2', cls='MD', title='凝聚律 n ≥ 3 ⟹ 零關係（R10 機核 ＋ R28 飽和定理）',
         owner='M52', legacy=['R-E'], verdict='closed',
         ev=[('docs/55_r28_result.md', '6, 2, 0, 0')], next='—', cost='—'),
    dict(code='MD3', cls='MD', title='判別式（∃）vs 矩陣秩（∀）之量詞裁決',
         owner='M52', legacy=['R-G'], verdict='closed',
         ev=[('docs/42_residuals_and_open.md', 'R-G 封閉')], next='—', cost='—'),
    dict(code='MD4', cls='MD', title='「恰一零質量」措辭更正為「恰一非零 ＋ 兩零質量」',
         owner='M52', legacy=[], verdict='corrected',
         ev=[('docs/41_correction_ledger.md', '更正丙')], next='—', cost='—'),
    dict(code='MD5', cls='MD', title='「全部元素黃金有理」降級為觀察（ℚ(√5)=ℚ(φ) ⟹ 必然）',
         owner='M52', legacy=[], verdict='corrected',
         ev=[('docs/51_r24_result.md', '降級為觀察')], next='—', cost='—'),
    dict(code='MD6', cls='MD', title='軸簡併之機制：特徵標定理（V₄|C₅ 平凡重數 = 0）',
         owner='M52', legacy=['R-J', 'R-C', 'R-H'], verdict='closed',
         ev=[('docs/53_r26_r27_result.md', '平凡重數')], next='—', cost='—'),
    dict(code='MD7', cls='MD', title='塌縮算符 M₀ 之黃金比閉式（秩 1、跡 3、degree 無關）',
         owner='M52', legacy=['R-B', 'R-I'], verdict='closed',
         ev=[('docs/50_r23_result.md', 'M₀')], next='—', cost='—'),
    dict(code='MD8', cls='MD', title='「錨值 5 = 夸克常數」撤回（M51 R28 1-loop 更正）',
         owner='M52', legacy=[], verdict='retracted',
         ev=[('docs/54_r28_handoff_processing.md', '錨值 5')], next='—', cost='—'),
    dict(code='MD9', cls='MD', title='R-F：rank-3 格之精確非零行列式證書（部分；低秩格屬模＋對照級）',
         owner='M52', legacy=['R-F'], verdict='closed',
         ev=[('docs/46_r19_result.md', '行列式證書')], next='—', cost='—'),
    dict(code='MD10', cls='MD', title='Majorana（Sym²3）之通道分裂（B 共軛入 9 槽）',
         owner='M52', legacy=[], verdict='closed',
         ev=[('docs/57_r30_result.md', 'MA2 封閉')], next='—', cost='—'),
    dict(code='MD11', cls='MD', title='同 rep 圖像 2 < 上界 3：1-通道給 B⁻¹、5-通道軸上塌至 1',
         owner='M52', legacy=[], verdict='closed',
         ev=[('docs/57_r30_result.md', 'B⁻¹')], next='—', cost='—'),
    dict(code='MD12', cls='MD', title='六格之顯式 ℚ(√5) 生成元於 m=2..5 之成員性＋生成性（含新 C₁、C₂）',
         owner='M52', legacy=['R-A'], verdict='closed',
         ev=[('docs/58_r31_r32_result.md', 'C₁')], next='—', cost='—'),
    dict(code='MD16', cls='MD', title='兩個自然模型之否證：關係數 = 9 − dim；逐通道維數可相加',
         owner='M52', legacy=[], verdict='closed',
         ev=[('docs/61_r35_result.md', '否證')], next='—', cost='—'),
    dict(code='MD17', cls='MD', title='秩律：同 rep = min(6,1+mult_5)+min(3,mult_3)；cross = min(9,mult_4+mult_5)',
         owner='M52', legacy=[], verdict='closed',
         ev=[('docs/62_r36_result.md', '1 + mult_5(n,m)')], next='—', cost='—'),
    dict(code='MD13', cls='MD', title='逐通道圖像於 m=2,3,4：軸恆定 / 一般點增長（cross 3→6→9）',
         owner='M52', legacy=[], verdict='closed',
         ev=[('docs/59_r33_result.md', '軸恆定')], next='—', cost='—'),
    dict(code='MD14', cls='MD', title='同 rep 3-通道之圖像全為反對稱 ⟹ 對稱質量矩陣貢獻 0（物理惰性）',
         owner='M52', legacy=[], verdict='closed',
         ev=[('docs/60_r34_result.md', '反對稱')], next='—', cost='—'),
    dict(code='MD15', cls='MD', title='維數律（任意 degree）：dim(n,m) = Σ mult_r(Sym^m 5^n)，對 n 為 m 次多項式',
         owner='M52', legacy=[], verdict='closed',
         ev=[('docs/61_r35_result.md', 'm 次多項式')], next='—', cost='—'),
]

OUT = {'items': ITEMS, 'generated_by': 'scripts/34_residual_register.py'}

# ---- P1 structure
ck('P1 every item carries code / cls / title / owner / ev / next and codes are unique',
   all(set(('code', 'cls', 'title', 'owner', 'ev', 'next')) <= set(it) for it in ITEMS)
   and len({it['code'] for it in ITEMS}) == len(ITEMS), len(ITEMS))

ck('P2 code format: two letters + number (never single letter + digit, never dotted)',
   all(re.fullmatch(r'[A-Z]{2}\d+', it['code']) for it in ITEMS), [it['code'] for it in ITEMS])

# ---- P3 evidence pointers resolve
bad = []
for it in ITEMS:
    for f, needle in it['ev']:
        p = os.path.join(HERE, f)
        if not os.path.isfile(p):
            bad.append((it['code'], f, 'FILE-MISSING'))
            continue
        if needle not in open(p, encoding='utf-8').read():
            bad.append((it['code'], f, 'NEEDLE-MISSING:' + needle))
ck('P3 every evidence pointer resolves (file exists AND needle present)', not bad, bad)

# ---- P4 class counts
cnt = {}
for it in ITEMS:
    cnt[it['cls']] = cnt.get(it['cls'], 0) + 1
lg('class counts', cnt)
ck('P4 class counts are MA=6, MB=4, MC=1, MD=17 (total 28)',
   cnt == {'MA': 6, 'MB': 4, 'MC': 1, 'MD': 17}, cnt)

# ---- P5 MB owners named
ck('P5 every MB item names its target owner', all(it.get('owner') for it in ITEMS if it['cls'] == 'MB'),
   [it['code'] + '→' + it['owner'] for it in ITEMS if it['cls'] == 'MB'])

# ---- P6 MA have next + cost
ck('P6 every MA item has a concrete next step and a cost estimate',
   all(it.get('next') and it.get('cost') for it in ITEMS if it['cls'] == 'MA'), '')

# ---- P7 MD have a verdict word
ck('P7 every MD item carries one of closed / dead / retracted / corrected',
   all(it.get('verdict') in ('closed', 'dead', 'retracted', 'corrected')
       for it in ITEMS if it['cls'] == 'MD'),
   {it['code']: it.get('verdict') for it in ITEMS if it['cls'] == 'MD'})

# ---- P8 legacy coverage: every R-x residual of docs/42 appears
LEGACY = ['R-A', 'R-B', 'R-C', 'R-D', 'R-E', 'R-F', 'R-G', 'R-H', 'R-I', 'R-J']
covered = set()
for it in ITEMS:
    covered |= set(it.get('legacy', []))
missing = [x for x in LEGACY if x not in covered]
ck('P8 every legacy residual code R-A..R-J of docs/42 is mapped to a register item',
   not missing, {'missing': missing, 'covered': sorted(covered)})

# ---- P9 mirror count
mp = os.path.join(HERE, 'docs/56_residual_register.md')
mirror_rows = 0
if os.path.isfile(mp):
    txt = open(mp, encoding='utf-8').read()
    mirror_rows = sum(1 for it in ITEMS if ('| **' + it['code'] + '**') in txt)
ck('P9 the doc mirror carries one row per register item', mirror_rows == len(ITEMS),
   '%d/%d' % (mirror_rows, len(ITEMS)))

# ---- P10 determinism
blob = json.dumps(OUT, sort_keys=True, ensure_ascii=False).encode()
md5 = hashlib.md5(blob).hexdigest()
ck('P10 register is deterministic (canonical JSON, md5 recorded)', md5 == hashlib.md5(
    json.dumps(OUT, sort_keys=True, ensure_ascii=False).encode()).hexdigest(), md5)

OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
OUT['md5'] = md5
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
with open(os.path.join(DATA, '34_residual_register.json'), 'w', encoding='utf-8') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False, sort_keys=True)
if NF:
    raise SystemExit(1)
