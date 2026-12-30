# v11.0 動力學缺口清單（本 session 整理；2026-12-14）

> 目的：把 v11.0 中【屬動力學】而未閉合之問題集中成一份索引，並把其中四條開成新 M（M57–M60）留待新 session 推。
> 本文件**只做整理與分配**，零推導；各條目之推導一律在對應 M 內進行。

---

## §一 判別：何謂「動力學」缺口

```text
本清單只收以下三類（靜態結構問題不入）：
  D1 演化類：某量隨時間／標度而變（EOM、臨界溫度、RG 流）
  D2 生成類：某結構之存在性取決於動力學機制（凝聚、缺陷、相變）
  D3 速率類：涉及「每單位時間之成本」或「tick 數」（Λ_eff 率層、守恆律）
```

## §二 清單（已判死／已閉合者不入）

| # | 缺口 | 類 | 出處（原文） | 現狀 | 分配 |
|:--|:--|:--:|:--|:--|:--|
| G1 | 44-集 5-plet 可否凝聚、凝聚時序、凝聚後殘餘對稱 | D2 | M52 §十七「未證，禁當已立」；M50 R38/R39 | 未推 | **M57** |
| G2 | 多凝聚相對相位 θ 之宇宙學演化；缺陷譜；δ 之值 | D1 | M50 R45（V=B₀+B₁cosθ+B₂cos²θ）；M52 R8（只答存在性） | 未推 | **M58** |
| G3 | 離散 RG／MERA 之 d_eff 可否供 M_Pl/M₀ 階層 | D1 | M30 殘 ZK1–3（handoff 未承接）；O86 N² 階層 | 未推 | **M59** |
| G4 | see-saw 重微中子扇區：結構、重扇區 CP、leptogenesis | D1/D2 | M52 R13/R16 邊界 | 未推 | **M60** |
| G5 | W-field 自耦合 g₄ = 24λ = 16/41 之 2→2 散射預言 | D3 | M28（partial，已有 M） | 進行中 | M28（既有） |
| G6 | 真空「恆在計算」vs「有 demand 才計算」（forcer 存在性） | D3 | M54（registered，2026-12-14 開） | 未推 | M54（既有） |
| G7 | tick 成本守恆：Λ_eff 之率層（k·N_tick） | D3 | M55（registered） | 未推 | M55（既有） |
| G8 | IR／跨標度外推（matching scale 之依賴） | D1 | M53（registered）；M50 殘留 E | 未推 | M53（既有） |
| G9 | 真空相變／w(z) 演化 | D1 | O243（三線 no-go、w₀=√61.5） | 已判 no-go，演化未做 | 待編排（M56 帳） |
| G10 | BBN／熱歷史之殘留 | D1 | O168（H₀ 鎖已立） | 部分閉合 | 待編排（M56 帳） |

## §三 本 session 開檔的四個新 M（只開不推）

```text
M57  m57_flavon_condensate_dynamics       ← G1
M58  m58_multicondensate_phase_cosmology  ← G2
M59  m59_discrete_rg_mera_scale_flow      ← G3
M60  m60_seesaw_heavy_sector              ← G4
register：四者 state=registered、verdict=-、ref 指向各自 01_problem_record.md
檔案：每個 M 三件套（01_problem_record.md ＋ SESSION_START.md ＋ README.md）＋ docs/scripts/data/logs 空目錄
```

## §四 為何係呢四條（優先序理由）

```text
① G1 係 M52 §十七 之直接下游：若「5-plet 可凝聚」成立，味破缺源就零扇區成本；
   若不成立，M52 §十七 之替代形式即刻失效 ⟹ 高信息量。
② G2 係 A₅ 路線【唯一未試之 CP 出口】：CP 之存在已判（M52 R8），CP 之值未判。
③ G3 係 M₀ 標度之最後一條未試路線（M30 A/D/C 已死，ZK1 未承接）。
④ G4 係 M52 明示之邊界；補完後 lepton 扇區可由「未計」變「已判」。
G9/G10 已有 O 級判詞，屬編排（M56 帳）而非新開。
```

## §五 邊界

```text
① 本清單【未】窮盡 v11 全部缺口：只收 D1–D3 三類且未閉合者；靜態結構缺口（味譜、標籤、載體）不在內。
② G5–G10 之「現狀」係由 register 狀態與記錄標題讀出，未逐份重驗。
③ 四新 M 之判準 K／禁區 Z 各自成文，未在本檔重複。
④ 本檔不改任何 M50/M52 之結論；§十七 之地位不變。
```


---

## §六 定稿聲明（append-only；2026-12-30，答 M66 VB8）

```text
① 範圍明示：本檔只收 §一 三類（D1／D2／D3）且【未閉合】者；靜態結構缺口明文排除。
   ⟹ 依此判準，§二 G1–G10 即為完整清單，不擴充 ⟹ 本檔視為【範圍已明示之定稿】
   ⟹ M66 之 VB8「未窮盡」指控，按同一判準不成立（static 非本檔範圍）
② 12-30 register 實測（62 條 v11 pid：closed 31／merged 1／open 2／partial 28）：
   G1 M57 partial｜G2 M58 closed/neg｜G3 M59 closed/fals｜G4 M60 closed/neg
   G5 M28 partial｜G6 M54 closed/neg｜G7 M55 closed/neg｜G8 M53 partial
   G9 O243 closed（v10）｜G10 O168 partial（v10）
③ 12-14 後新開且屬三類者：M51 closed/neg｜M62 closed/fals｜M63 closed/neg
   M64 closed/neg｜M65 partial｜M66 open/partial ⟹ 不構成漏項（判準=未閉合）
④ 現時仍開：M57｜M65｜M66｜M53｜M28｜M50｜M56（+ 本 M52）
```
