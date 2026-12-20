# M51 — Yukawa 反常維度第一性導出與 quasi-IRFP 判準（F7 解封）

<!-- registry
pid:     M51
title:   Yukawa 1-loop 反常維度第一性導出與 quasi-IRFP 判準（F7 解封；判層三可否由輸入翻為預言）
state:   closed
verdict: negative
flags:   f7-unlock; rg-route; layer3-gate; first-of-kind-both-versions
owner:   M51
created: 2026-12-12
updated: 2026-12-14
prereq:  M50（條件性推導之 Y 紋理）
source:  調律者 2026-12-12「F7解封做質量譜數值…」＋「開M51，另開新session推」
-->

## 狀態

```
🔴 closed｜verdict = negative｜scripts 9（＋收尾 4）｜docs 20｜data 6（＋5 frozen）｜logs 6（＋5 frozen）
★ 更正一覽：R28 — b = 2N·n_s（非 2/3）｜c = 0（非 −1）｜β_1 = N + 2N·n_s｜錨值 5 ⟺ N·n_s = 2｜R19 撤回
★ 更正一覽：R31 — I(1,2,1) 常數 = −9/2 − γ² + π²/12 + 3γ（舊值錯）；禁則 M5
★ 情境：n_s = 5（M52：5-plet 為實 5 維）⟹ 夸克式 N·n_s ≥ 5 ⟹ β₁ ≥ 11（N 待 M50）

機核 351/351 PASS（R1 18、R2 19、R3 15、R5 14、R6 14、R7 13、R8 7、R9 4、R10 12、R12 15、R13 20、R14 13、R15 12、R16 9、R17 6、R18 16、R19 11、R20 8、R21 8、R22 9、R23 7、R24 5、R26 7、R27 10、R28 7、R30 4、R31 5、R32 6、R33 9、R34 11、R35 6、R36 10、R37 8、R38 7、R39 6），全部 EXIT=0；全 ℚ(√5)／Fraction／sympy 精確；八步收尾審計 13/13（零漂移，9 支重跑 md5 逐支不變）
F7 殘留：三支極點【大小】全部驗實（Ward ＋ 獨立數值）；裝配仍未過，故障指向錨值記憶（docs/14、16、18）
```

## 一句

**質量譜數值嘅最後一條未試路線（唔再由「固定譜取比值」，而係由「跑動至紅外固定點」定比值）—— 判 🔴 死。**

## 判詞（三支柱 ＋ 紋理兩難，皆不依賴係數值）

```
① 精確紅外固定點【不存在】：SU(3) 於 N_gen=3 之 b₀=7、b₁=26 同號 ⟹ β ∝ x(b₀+b₁x) 非零根 x* = −7/26 < 0
   （約定無關）。SU(2) 之形式零點 α*/π = 76/35 ⟹ α* ≈ 6.8 非微擾（與 M50 data/04 逐字相符）
② 固定點之兩條獨立後果皆被 PDG 以 10⁴ 級否證：
   上/下平方質量譜相差【單一常數】（6 配對全敗，最佳離散 ≈1.85×10⁴，容差已放寬 10 倍）
   V_CKM = 1（|V_us| = 0.225 ≠ 0）
③ 解集正維（紋理 1 維、全空間 7 維）⟹ K5：無擇解原則
⟹ K4 三條件全不成立 ⟹ 層三（數值預言）仍為輸入
```

## 副產物

```
T-M51（可移植）  1-loop Yukawa 固定點 ⟹ 上/下譜近簡併 ＋ V_CKM = 1
                 ⟹ 封死「以紅外固定點生味結構」之整類機制（不限 A₅、不涉係數值）
T-M51b           M50 之 Yukawa 紋理唔係輻射不變量：Y²、Y_uY_d²、Y_d²Y_u、Y_uY_dY_u 四種
                 1-loop 項結構全部出界；連對角子族都唔封閉 ⟹「每扇區 3 參數」只在 matching scale 有效
★ T-M51c（R5）   紋理若不變 ⟹ 交換族 ⟹ V_CKM = 1（被排除）；有混合 ⟹ 非輻射穩定
                 ⟹ 紋理路線兩頭封死（與 T-M51 互補）
```

## 交付索引

```
docs/01_r1_q0_prereg.md      docs/02_r1_q0_result.md      Q0 計數閘（18/18）
docs/03_r2_q1_prereg.md      docs/04_r2_q1_result.md      Q1 結構導出＋係數帳（19/19）
docs/05_r3_q2q3_prereg.md    docs/06_r3_q2q3_result.md    Q2/Q3 存在性＋預言力（15/15）
docs/07_synthesis_ledger.md  總帳（＋§八 R5/R6 增補）
docs/08_q4_division.md       Q4 判死＋與 M33/36/38/40/41 之分界＋F7 殘留處置
docs/09_r5_mt3_prereg.md     docs/10_r5_mt3_result.md     ★ T-M51c 兩難定理（14/14）
docs/11_r6_mt1_prereg.md     docs/12_r6_mt1_result.md     MT1 收窄：hypercharge 17:5（14/14）
docs/13_r7_f7_prereg.md      docs/14_r7_f7_poles_result.md MT1：三支極點 σ/π/F＋裝配檢定不通過（13/13）
docs/15_r8_ward_prereg.md    docs/16_r8_ward_result.md    QED Ward 自校＋故障定位至魚圖（7/7）
docs/17_r9_prereg.md         docs/18_r9_fish_numeric_result.md 魚圖獨立數值驗 |F|=1（4/4）
docs/19_r10_routeA_prereg.md docs/20_r10_routeA_consequence.md 路線 A 後果帳（scoping，12/12）
docs/21_audit_verify.md      全鏈 audit-verify（八步②③⑥，13/13）
docs/22_r12_prereg_frozen.md R12 判據（Z1–Z7；★後驗補寫，三 run 凍結留痕）
docs/23_r12_result.md        R12 結果：M52 回執 → 受影響重算（old→new 對照）
docs/24_residual_open_problems.md  殘留與新開放問題清單（§五 為 R13 更新）
docs/25_r13_prereg.md        R13 判據（Z1–Z9；★後驗補寫，三 run 凍結留痕）
docs/26_r13_result.md        R13 結果：A3／A7 收口（四射線清單、民主型、秩一型、黃金方向）
docs/27_r14_prereg.md        R14 判據（★後驗；v1 4/17 凍結留痕）
docs/28_r14_result.md        R14 結果：R7 裝配檢定判【無效】（§更正：理由已由 R15 收窄）
docs/29_r15_prereg.md        R15 判據（★後驗；值級審計取代字串級）
docs/30_r15_result.md        R15 結果：R14 誤報撤回；錨值界限（§七 已由 R18 更正）
docs/31_r16_prereg.md        R16 判據（★後驗；run1/run2 凍結）
docs/32_r16_result.md        R16 結果：★紋理二分法死（2 參數證偽／3 參數空）
docs/33_r17_prereg.md        R17 判據（★後驗；三 run 凍結）
docs/34_r17_result.md        R17 結果：★質量比關係式一條方程（代數版判準）
docs/35_r18_prereg.md        R18 判據（★後驗）
docs/36_r18_result.md        R18 結果：F7 收口（β(N_f) = 3 + 2N_f/3）—— §更正 R28：b、c 有偏，改 β_1 = N + 2N·n_s
docs/55_r28_result.md        R28 結果：★1-loop 重算 —— b = 2N·n_s、c = 0；錨值 5 ⟺ N·n_s = 2；R19 撤回
docs/37_r19_prereg.md        R19 判據（★後驗）
docs/38_r19_result.md        R19 結果：N_f = N_c（§更正 R28：撤回 —— 3 色實純量 ⟹ β_1 = 9）
docs/39_r20_prereg.md        R20 判據（★後驗；run1 門檻錯凍結）
docs/40_r20_result.md        R20 結果：F2／F3 收口（§更正 R28：多味式係數須按 b = 2 重寫）
docs/41_r21_prereg.md        R21 判據（★後驗）
docs/42_r21_result.md        R21 結果：A4 消解（κ-無關性）
docs/43_r22_prereg.md        R22 判據（★後驗；run1/run2 凍結）
docs/44_r22_result.md        R22 結果：★B6 收口 —— 射影自同構群平凡，四射線係譜論點
docs/45_r23_prereg.md        R23 判據（★後驗；run1 凍結）
docs/46_r23_result.md        R23 結果：A6 第一階段 —— 64 張 2-loop 圖列舉、3 族 master 殘留
docs/47_r24_prereg.md        R24 判據（★後驗；run1–run3 凍結）
docs/48_r24_result.md        R24 結果：A6 第二階段 —— master 解析式（§更正 R26：已獨立核）
docs/49_r25_register_return.md  R25：Register 發還處置（M53 XC3）
docs/50_r26_prereg.md        R26 判據（★後驗）
docs/51_r26_result.md        R26 結果：★master 封閉式已獨立核（MC＋GL 兩路）
docs/52_r27_prereg.md        R27 判據（★後驗）
docs/53_r27_result.md        R27 結果：組裝規則 β_n = 2nC_{n,1}；預言 75/8、121/24
docs/54_r28_prereg.md        R28 判據（★後驗；run1–run3 凍結）
docs/55_r28_result.md        R28 結果：★1-loop 重算 —— b、c 有偏；R19 撤回
docs/56_r29_handoff.md       R29 三條出向 handoff（(N,n_s) 發問）
docs/57_r30_prereg.md        R30 判據（★後驗；run1–run3 凍結）
docs/58_r30_result.md        R30 結果：更正傳播審計（11 檔全覆蓋、0 未標）
docs/59_r31_prereg.md        R31 判據（★後驗；run1–run3 凍結）
docs/60_r31_result.md        R31 結果：三條入向；M53 抓到真錯（I(1,2,1) 常數）
docs/61_scripts_manifest.md  ① 腳本清冊（50 支＋探針 8 支；探針→正典支對照）
docs/62_r32_closeout.md      R32 八步收尾報告（①–⑧ 逐項；A7 新開放問題）
docs/63_r33_prereg.md        R33 判據（★後驗；run1 凍結）
docs/64_r33_result.md        R33 結果：★c = 0 係錯（頂點三角圖對數發散）⟹ c = 2；文獻錨 5
docs/65_r34_prereg.md        R34 判據（★後驗；色帳與 SM 雙錨）
docs/66_r34_result.md        R34 結果：★色帳 b∝N_c／a∝n_f／c∝1；SM 雙錨 5/2、9/2 通過；錨值 5 = no-go
docs/67_r35_prereg.md        R35 判據（★後驗；傳播審計與 M53 係數核）
docs/68_r35_result.md        R35 結果：★傳播完備（39 處／未覆蓋 0）；M53 零影響；A6 仍開
docs/69_r36_prereg.md        R36 判據（★後驗；2-loop 錨定與全 N 核）
docs/70_r36_result.md        R36 結果：★β₂ = −(9/4+12N)、C_{2,1} = −(9/16+3N)；全 N 核過；R27 值重排
docs/71_r37_prereg.md        R37 判據（★後驗；引擎校準條件）
docs/72_r37_result.md        R37 結果：★2-loop 引擎 first light（8/8）；抓到 R23 陳舊係數 a·b 1/3→1
docs/73_r38_prereg.md        R38 判據（★後驗；參數鏈與殘數法）
docs/74_r38_result.md        R38 結果：Feynman 參數鏈全通（1/ε² = −2 已由 R39 撤回）
docs/75_r39_prereg.md        R39 判據（★後驗；撤回 R38 之判據）
docs/76_r39_result.md        R39 結果：★撤回 R38 之 1/ε² = −2（三個角點＋κ² clamp）
final_result.md              結論頁（死路清單、殘餘 MT1–MT4）
scripts/oneoff/probes_m51/  探針（R26／R31 探索；不入 L1 glob）
scripts/01..29               二十八輪主腳本（…R30 傳播審計、R31 Laurent 更正）｜10 審計器｜93/94 收尾修正｜95–99 收尾與自檢工具
data/01..09 ＋ 10（審計）＋ *.run{1,2}_FROZEN.*（FAIL 原始產物，未改寫）
logs/01..09 ＋ 10（審計）＋ 98（自檢）＋ *.run{1,2}_FROZEN.*
```

## 死路清單（下一輪禁重推）

```
① 1-loop Yukawa 固定點生味結構（T-M51 兩後果已被數據排除）
② quasi-IRFP 之「比值與初值無關」（固定點面若有效，數據已否證；解集正維 ⟹ K5）
③ 以 M50 之 3 參數紋理作 IR 計數（T-M51b：紋理非輻射不變量）
④ 以 2-loop 救（K2 凍結禁）
⑤ 靠「穩定紋理」生混合（T-M51c：穩定 ⟹ V_CKM = 1 ⟹ 已排除）
```

## 殘餘（本記錄持有，不開新 pid）

```
MT1  F7 絕對歸一化 —— 🟡 未閉合（已定位）。R6：κ ∝ g₁² 精確、hypercharge 17:5 已導出；
     R7：三支極點 σ=1/2、π=−2/3、F=−1；裝配 −5/3 ≠ 錨 5 ⟹ 不通過；
     R8：Ward（Z₁=Z₂）驗證機器；R9：魚圖極點獨立數值驗（rel 6.3e-6）
     ⟹ 三支大小全驗；權重掃描 0 命中 ⟹ 故障指向【錨值記憶】而非計算
     ⟹ 不得引用係數；R10 工作單 = 兩條自足錨值路線（docs/18 §四）
MT2  2-loop 判 artifact —— 凍結；MT1 完成後另立
MT3  紋理之輻射穩定化 —— ✅ 關閉（T-M51c 兩難定理；適用域見 docs/10 §三）
MT4  A₅ 之地位 —— 條件性（M50 R43 永久）
```


## 判準（凍結，原文保留）

```
K1  1-loop 係數無法以【已知極限】自校 ⟹ 方法未立 ⟹ 停
K2  固定點要求 |Y| > 1 ⟹ 1-loop 不可信 ⟹ 判「不可判」（禁以 2-loop 救）
K3  固定點存在但比值仍依初始 Y ⟹ 預言力 0 ⟹ 死（與 M36 同判）
K4  ★ 三者同時成立（存在 ∧ 微擾區 ∧ 與初始 Y 無關）才可宣稱層三解封
K5  固定點解數 > 1 而無擇解原則 ⟹ 判「條件性」
```

## 禁區（凍結，原文保留）

```
Z1 禁抄 β／γ 表（F7）｜Z2 禁以觀測質量反解 Y｜Z3 禁把 A₅ 當已證
Z4 ★ 禁宣稱「與 v11 之 A₅ 收斂係獨立證據」（M50 選群非盲選）
Z5 禁跨版本推送｜Z6 禁重推已封路線｜Z7 禁半成品腳本｜Z8 禁浮點判不等式
```

## 四件套

```
01_problem_record.md   問題／圍欄／範圍／判準／禁區／完成定義／參考集 ＋ §十 推導時序索引
SESSION_START.md       第一動作（Q0 閘）＋陷阱＋環境＋交付格式＋邊界 ＋ §八 Session 記錄
final_result.md        結論頁
README.md              本檔
```

## 重跑（正典全支；審計支排最後）

```bash
cd /home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp
export PYTHONDONTWRITEBYTECODE=1
for f in $(ls scripts/0[1-9]_*.py scripts/1[1-9]_*.py scripts/2[0-9]_*.py scripts/3[0-9]_*.py); do
  s=$(basename "$f" .py); timeout 420 /usr/bin/python3 "$f" > "logs/$s.txt" 2>&1 || echo "FAIL $s"
done
/usr/bin/python3 scripts/10_audit_verify.py > logs/10_audit_verify.txt 2>&1
grep -E "^RESULT|^\[FAIL\]" logs/10_audit_verify.txt
```
