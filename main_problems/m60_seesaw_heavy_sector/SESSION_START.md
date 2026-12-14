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
