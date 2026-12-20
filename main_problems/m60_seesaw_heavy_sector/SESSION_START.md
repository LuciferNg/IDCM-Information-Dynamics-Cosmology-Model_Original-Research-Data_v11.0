# M60 SESSION_START — see-saw 重微中子扇區

## §一 第一動作

```text
讀三檔後寫 docs/01_r1_prereg.md：
  1. m52_.../docs/26_r12_lepton_result.md（Majorana 通道維數）
  2. m52_.../docs/28_r13_result.md（R13：m=0 三重簡併、CP 判死）
  3. 本目錄 01_problem_record.md §一
第一輪建議 Q2（最便宜）：問「重扇區之 Yukawa 是否亦被迫為實」
  —— 若係，則 leptogenesis 所需 CP 直接不可，本 M 大部分收 negative。
```

## §二 已知陷阱

```text
① 單凝聚 ⟹ 實矩陣 ⟹ 無 CP 係【定理】（M50 R42／M52 R8/R13），唔可以因為「加咗重扇區」就假設失效
② Majorana 之目標空間係 Sym²（6 分量），唔係 9 分量 —— 關係數之基數唔同（M52 R13）
③ N 之表示選擇若係輸入，必須明寫；禁「通常取 5」之慣例
④ 參數帳要分「含 CP」與「CP 鎖死後」兩口徑（M52 R13 之教訓：我曾把 3 個質量當 3 個可觀測）
```

## §三 環境

```text
/usr/bin/python3；PYTHONDONTWRITEBYTECODE=1；精確算術優先；timeout ≤ 600
```

## §四 邊界

```text
只做重扇區之結構與 CP；唔重做 R12/R13 之已判部分；跨 M 更正走 register handoff
```

---

## §五 現狀（2026-12-16 收案後同步；以上原文不動）

```text
狀態：closed / negative（register 已 close；close 不撤回）

已完成三輪：
  R1  Q2＝定理級鎖死（M_ν(zφ)=z^(2m−k)M_ν(φ)，殘餘實）、Q3＝ε=0 精確、
      Q1＝複合非新通道（m_D≡帶電輕子通道、M_N≡Majorana 通道）＋全支 pred<0（最佳 −2）
  R2  複合態本體：k=0 多項式（degree 2m，重參數化）／k≥1 真有理（det 不整除）⟹ 非算子
      ⚠️ 更正（R4）：取消 —— 見 docs/09。正確：一律多項式、degree 恰 p=2m−k（k=2,3,4 皆驗）
      ⚠️ 二次更正（R4 最終）：上述更正【撤回】—— 只在一組係數種子成立（測度零巧合），
      兩組獨立種子皆不整除 ⟹ R2 原判詞（泛型真有理 ⟹ 非算子）成立。詳 docs/09 §一–§三
  R3  M58 回執核：H1 整體死（ℤ₂ 疇壁 σ^(1/3)=35.15 vs CMB 界 0.81，超 43.4×）、H2＝是
      ⟹ 範圍由「單凝聚」擴至「多凝聚（條件式）」；δ 必須為輸入（與 M50 R45 同結論）

檢查總數：00(29)+01(23)+02(14)+03(40)+04(5)+05(9) = 120 PASS、0 FAIL；
          另有 scripts/07 之文檔層漂移／斷鏈審計（docs/08_final_audit.md 記錄結果）。

入口：本輪全鏈審計 docs/08_final_audit.md｜殘留與新開放問題 docs/07_residuals.md
      ｜handoff 與回執 docs/05、docs/06｜closeout final_result.md

操作備註（本對話）：只可寫 m60 目錄 ＋ problem_register ＋ ~/backups；禁 git 命令；
                    其他 M 只在 register 交件，禁寫其目錄。
```
