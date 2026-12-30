# M52 審計輪結果（2026-12-19）— 全鏈重跑一致、閘數正典化、四件套同步

> 執行：`scripts/20_audit_verify.py`（**13 PASS / 0 FAIL、EXIT=0**）
> 日誌 `logs/20_audit_verify.txt`｜數據 `data/20_audit_verify.json`｜逐支重跑輸出 `logs/rerun/*.txt`
> 首跑與中途修正：`logs/20_audit_verify.run1…run4_FROZEN.txt`（審計器自身 3 個假 FAIL，見 §四）
> 本輪模式：全量重跑（run1 序列 → 6 並行）＋ 增量複核（`--reuse-reruns`，mtime 硬守衛）

---

## §一 判詞（三句）

```text
① 全鏈可重現：25 支腳本（20 輪次 ＋ 5 probe）重跑，閘數與存檔【逐支相同】（A6），輸出【逐 byte 相同】（A7）
   —— 包括 R16 之 20000 樣本 Monte-Carlo（seed 20261214）⟹ 決定性；data/*.json 之 summary 亦全對（A8）
② 閘數正典化：7 個輪次之標頭閘數原係抄【預註冊計劃數】，與日誌實際行數不符 ⟹ 已建正典表 docs/43，
   並在 7 份結果文檔加 §附註二 指向（原文保留）。判詞（秩／關係數／維數／CP／dof）不受影響。
③ 四件套與 append-only：A10/A11（更正節存在、被更正原文仍在）與 A12（三檔 state/verdict = partial/partial）全綠。
```

## §二 十三閘

```text
A0  增量模式：重跑產物 mtime 不早於腳本（無 stale）                        PASS
A1  每支腳本都有對應日誌（本名或已記錄之歷史別名）                          PASS
A2  每支非 probe 腳本都有 data json（或已聲明無 data）                      PASS
A3  無孤兒日誌／數據（凍結檔另計）                                          PASS
A4  每個凍結檔都在文檔中有記錄                                              PASS
A5  R1–R18（含 R6b）每輪都有 docs 條目                                      PASS
A6  ★ 25 支重跑閘數與存檔一致（20 輪次 ＋ 5 probe）                                               PASS
A7  ★ 25 支重跑輸出逐 byte 相同（決定性／已定種）                            PASS
A8  每個 data json 之 summary 與重跑一致                                    PASS
A9  ★ 每個非 probe 腳本之閘數在 docs 中被引用（docs/43 §四）                PASS
A10 append-only：更正節存在（docs/06 §附註三、docs/23 §附註二）              PASS
A11 append-only：被更正之原文仍在（未被刪改）                                PASS
A12 四件套 registry block 之 state/verdict 三檔一致 = partial/partial        PASS
```

## §三 本輪發現（實質）

```text
① 【閘數漂移】8 處：R4 9→10、R6 13→14、R6b 6→5、R10 14→10、R11 11→9、
   R14 12→10、R15 12→8、R16 6→7。成因 = 標頭抄預註冊計劃數（部分閘以「PASS ×N」一行代表多項）。
   處置：docs/43 正典表（現算）＋ 7 份結果文檔 §附註二。**判詞零改動**。
② 【編號偏移】腳本 08–12 之存檔日誌／數據用上一號（07–11）⟹ 以顯式別名表覆蓋（A1），**禁改名**（會斷引用）。
③ 【凍結檔齊全】05、06、11、13、17、19 之 run1（19 另有 run2）＋ 審計器自身 run1–run4 全部保留並在文檔登記（A4）。
④ 【R1 之 3 FAIL】保持原樣（G15a/b 係預註冊猜測錯），未被「清理」⟹ append-only 完整（A11）。
```

## §四 審計器自身之假 FAIL（3 個，已修）

```text
F1 A3 把 `.run1_FROZEN` 數據檔當孤兒 ⟹ 凍結偵測須用 regex `\.run\d+_FROZEN$`（原只寫死 run1/run2）
F2 A5 用 `\br1\b` 小寫比對，而文檔寫 `R1` ⟹ 改為 `R\d` 並加數字邊界
F3 A9 把 probe 腳本之 (0,0) 納入比對 ⟹ 排除 `probe_*`（探路腳本無閘）
⟹ 三者皆屬「審計器自撞」，非記錄缺陷；每次修正均凍結前一版日誌（run1–run4）。
```

## §五 未納入本輪審計（明示）

```text
① m ≥ 5 之推導（未做）｜② m=3/4 之矩陣秩（docs/42 R-B/R-C）｜③ 上游表象空間問題（已 handoff M50）
④ O78 之 STATUS-DRIFT 1（非本 M 範圍，未處理）｜⑤ REF-MISSING 18（皆非 M52；M52 之 ref 缺失 = 0）
```

---

## §六 執行史（含兩個背景進程之收件，2026-12-19；append-only）

```text
本輪審計共跑五次，日誌全部留存，正典 = 最後一次（13 PASS / 0 FAIL）：

run1  logs/20_audit_verify.run1_FROZEN.txt（5 gates；A3/A5 紅）
      來源 = 背景進程 proc_f2f040039ae6（串行，逐支重跑）
      結果 = 我於跑完 3/25 支後【主動 SIGTERM】（AUDIT EXIT=143），改為並行以省時
      ⟹ 屬【計劃性中止】，非失敗；該進程之 A3/A5 紅係審計器自身假 FAIL（§四 F1/F2）
run2  logs/20_audit_verify.run2_FROZEN.txt（12 gates；11 PASS / 1 FAIL = A9）
      來源 = 背景進程 proc_f35b7f378dc8（6 並行全量重跑）
      產物 = logs/rerun/*.txt（25 支重跑原文，即正典所重用者）
      ⟹ A9 紅因把 probe 腳本 (0,0) 納入比對（§四 F3）
run3  logs/20_audit_verify.run3_FROZEN.txt（13 gates；12/1 = A9，probe 未排除）
run4  logs/20_audit_verify.run4_FROZEN.txt（13 gates；12/1 = A3，凍結檔未廣義化）
正典  logs/20_audit_verify.txt（13 gates；13 PASS / 0 FAIL，EXIT=0）
      模式 = `--reuse-reruns`（A0 守衛：重跑產物 mtime 不早於腳本；A6/A7 仍逐支比對存檔）

⟹ 兩個背景通知（143 中止、EXIT=1 之 A9）皆已在本史中定性；無待處理項。
```

---

## §七 第五跑（R19 後；4 FAIL = 審計器自身超時，非鏈條缺陷）

```text
觸發：R19 新增 scripts 21／22，全鏈目標由 25 支增至 27 支。
結果：A1–A5 PASS｜A6–A9 FAIL｜A10–A12 PASS｜合計 FAIL=4
FAIL 詳情（來自通知原文）：
  A6 {'21_r19_matrix_rank_m34': ((2, 0), (10, 3))}
  A7 ['21_r19_matrix_rank_m34']
  A8 {'21_r19_matrix_rank_m34': {'json': {'pass': 10, 'fail': 3}, 'rerun': (2, 0)}}
  A9 {'21_r19_matrix_rank_m34': (2, 0)}
根本原因（機核 logs/rerun/21…txt 尾部）：
  `[TIMEOUT]` —— 重跑在 majorana m=3 階段被審計器之 subprocess timeout 截斷，
  故只產生 2 gates（R0、V8），與存檔之 13 gates 不符 ⟹ A6–A9 全部連鎖 FAIL。
為何超時：正典單獨跑 ~25 min；6 路並行下 CPU 爭用使其超過當時之 timeout=1800 s。
修正：審計器 subprocess timeout 1800 → 5400 s（唯一改動；判定邏輯未動）。
判定：此 4 FAIL 屬【審計器參數錯】，不是鏈條不一致（A7 之 byte 比對根本未進行到）。
```

```text
教訓（寫入本 M 之審計注意）：
  並行審計之 per-script timeout 必須 ≥ 最重腳本單跑時間 × 爭用係數（≈2×）。
  本 M 最重者 = 21（315/630 維 ℚ(√5) 精確消去）；timeout 現設 5400 s。
```

---

## §八 第六跑（正典，2026-12-19）：**12 PASS / 0 FAIL，EXIT=0**

```text
範圍：全鏈 27 支（含新增 21_r19、22_r19b_m4_product），6 路並行，timeout=5400 s。
結果：A1–A12 全綠（SUMMARY: PASS=12 FAIL=0）。
機核（非自報）：
  21_r19  cmp 存檔 vs 重跑 → 逐 byte 相同 ✔（13 gates：10 PASS / 3 FAIL，兩次皆同）
  22_r19b cmp 存檔 vs 重跑 → 逐 byte 相同 ✔（7 gates：7 PASS / 0 FAIL）
  重跑閘數：21 = 10/3、22 = 7/0，與 data/21、data/22 之 summary 及 docs/46 引用一致
耗時：總 39.3 min（21 於爭用下 39.3 min vs 單跑 25.4 min ⟹ 爭用係數 1.55）
⟹ 證實第五跑之 4 FAIL 純屬 timeout（1800 s < 39.3 min），非鏈條缺陷。
```

```text
★ 本輪（R19）之鏈條狀態：27 支全可重現、逐 byte 決定性、data↔日誌↔docs 閘數三方一致、
  append-only 完好、四件套 partial/partial。
```

---

## §九 第七跑（正典，2026-12-19，R20 後）：**12 PASS / 0 FAIL，EXIT=0**

```text
範圍：全鏈 29 支（新增 23_r20_m4_modular、24_r20b_m3_xcheck），6 路並行，timeout=5400 s。
結果：A1–A12 全綠（SUMMARY: PASS=12 FAIL=0）。
機核（cmp，非自報）：
  21_r19       10P/3F  逐 byte 相同 ✔
  22_r19b       7P/0F  逐 byte 相同 ✔
  23_r20       11P/0F  逐 byte 相同 ✔
  24_r20b       4P/0F  逐 byte 相同 ✔
  其餘 25 支同樣逐 byte 相同（A7 = []）
⟹ data/23、data/24 之 summary 與重跑一致（A8 = {}）；docs/47 所引閘數與重跑一致（A9 = {}）
```

```text
★ 鏈條狀態（R20）：29 支全可重現、逐 byte 決定性、data↔日誌↔docs 三方一致、
  append-only 完好、凍結檔（含 23…run1_FROZEN）已登記、四件套 partial/partial。
```

---

## §十 第八跑（正典，2026-12-19，R21 後）：**12 PASS / 0 FAIL，EXIT=0**

```text
範圍：全鏈 30 支（新增 25_r21_rd_twoflavon），6 路並行，timeout=5400 s。
結果：A1–A12 全綠（SUMMARY: PASS=12 FAIL=0）；A6/A7/A8/A9 四閘之報告集合全空。
機核：25_r21 重跑 4P/0F，與存檔逐 byte 相同 ✔（本輪為明示數值輪，mpmath 40 dps 決定性成立）
     21/22/23/24 亦逐 byte 相同（A7 = []）
⟹ R21 之閘數（4/0）與 data/25 summary、docs/48 引用三方一致。
```

```text
★ 鏈條狀態（R21）：30 支全可重現、逐 byte 決定性、data↔日誌↔docs 一致、append-only 完好、
  四件套 partial/partial。
```

---

## §十一 第九跑（正典，2026-12-19，R22 後）：**12 PASS / 0 FAIL，EXIT=0**

```text
範圍：全鏈 31 支（新增 26_r22_rj_theorem），6 路並行，timeout=5400 s。
結果：A1–A12 全綠（SUMMARY: PASS=12 FAIL=0）；A6/A7/A8/A9 四閘之報告集合全空。
機核：26_r22 重跑 5P/2F，與存檔逐 byte 相同 ✔
      （2 FAIL 係假說否證，屬科學結論；重跑仍逐 byte 相同 ⟹ 決定性成立）
     21/22/23/24/25 亦逐 byte 相同（A7 = []）
⟹ data/26 summary 與 docs/49 引用之閘數（5/2）三方一致。
```

```text
★ 鏈條狀態（R22）：31 支全可重現、逐 byte 決定性、data↔日誌↔docs 一致、append-only 完好、
  凍結檔（含 26…run1_FROZEN）已登記、四件套 partial/partial。
```

---

## §十二 第十跑（正典，2026-12-19，R24 後）：**12 PASS / 0 FAIL，EXIT=0**

```text
範圍：全鏈 34 支（新增 29_r24_closed_forms），6 路並行，timeout=5400 s。
結果：A1–A12 全綠（SUMMARY: PASS=12 FAIL=0）；A6/A7/A8/A9 報告集合全空。
機核：29_r24 重跑 5P/0F，與存檔逐 byte 相同 ✔（含閉式重建之決定性）
⟹ data/29 summary、docs/51 引用之閘數（5/0）三方一致。
```

```text
★ 鏈條狀態（R24）：34 支全可重現、逐 byte 決定性、data↔日誌↔docs 一致、append-only 完好、
  凍結檔（含 29…run1_FROZEN）已登記、四件套 partial/partial。
```

---

## §十三 第十一跑（正典，2026-12-19，R26/R27 之後）：**12 PASS / 0 FAIL，EXIT=0**

```text
範圍：全鏈 35 支（audit 口徑：scripts 38 支 − 20_audit_verify 自身 − probe 之獨立處理）
結果：A1–A12 全綠（SUMMARY: PASS=12 FAIL=0）；A6/A7/A8/A9 報告集合全空。
機核：逐支 rerun 與存檔逐 byte 相同（A7 = []），含 31_r26 / 32_r27
耗時：本輪 21_r19 仍為長尾（~39 min 於爭用下）；timeout 5400 s 足夠
```

```text
★ 附註：A1/A2 之「歷史別名」機制（08..12 用 07..11 之檔名）與 probe 之 NO_DATA 聲明，
  已在 scripts/20_audit_verify.py 之 ALIAS／NO_DATA 表內顯式登記，非隱含假設。
```

---

## §十四 併發審計之污染與處置（2026-12-19，誠實記錄）

```text
現象：R26/R27 之後我連開三次審計（背景），三者共享 logs/rerun 目錄，各自開頭執行 rm -rf logs/rerun
      ⟹ 互相清空對方之重跑輸出 ⟹ A6／A7 之分母出現兩個版本：「全 35 支」與「全 37 支」。
      兩者皆報 12 PASS / 0 FAIL，但分母不一致即代表該兩次之判定【不完整】（可能有檔案在中途被清）。
判詞：該兩次結果【不作正典】，只作「當時樹未改、未見 FAIL」之參考。
處置：① pkill 全部審計進程（⚠ 連帶殺到我自己的 shell —— pkill -f 會匹配自身命令行，已記錄為陷阱）
      ② 清空 logs/rerun 後【單一】審計獨佔執行 ⟹ 正典以下一節為準。
★ 教訓（寫入 SESSION_START §二十一）：審計【禁併發】；同一目錄同一時刻只可一支。
```

### §十四 附：四支審計之身份判別（2026-12-19 22:05）

| 進程 | 起跑 | 分母 | 結果 | 可否作正典 |
|:--|:--|:--|:--|:--|
| `proc_bf1f8d070089` | ~21:2x | 35 支 | 12/0 | ✗ 分母少 2（併發清空） |
| `proc_845b4c24abef` | ~21:5x | 37 支 | 12/0 | ✗ 與另一支併發（同目錄） |
| `proc_1bcbbb4ec342` | ~21:35 | 37 支 | 12/0 但 **EXIT=143**（被 SIGTERM） | ✗ 進程非正常結束 |
| `proc_36e5ea1ea758` | 22:03 | 37 支 | 進行中 | ★ 正典候選（獨佔執行） |

```text
★ 判別原則：EXIT ≠ 0 之審計【不可作正典】，即使其日誌看似完整
  （日誌可能來自前一次執行，或進程於尾段被殺）。
★ 唯一可信 = 獨佔、EXIT=0、分母 37 之單一輪。
```

---

## §十五 ★ 正典審計（獨佔，2026-12-19 22:0x–22:55）：**12 PASS / 0 FAIL，EXIT=0，37/37 支**

```text
前置：pgrep 確認 0 支審計在跑（前三支已 kill；⚠ 曾因 pkill -f 匹配自身 shell 而自殺，已記 §十四）
執行：單一獨佔 ⟹ logs/rerun 由 0 累至 37，無互清
結果：A1–A12 全 PASS；A6/A7/A8/A9 之報告集合全空（{}／[]）
耗時證據：logs/rerun/21_r19_matrix_rank_m34.txt（22:55:17）為長尾，與 20_audit_verify.txt 同刻
逐 byte：抽驗 21_r19（最重）、31_r26、32_r27 三支 ⟹ cmp 全相同
```

```text
★ 此為本主題之【正典審計紀錄】。前四次（35／37／37-EXIT143）皆作參考，不作證據（§十四）。
鏈條完整：37 支腳本 → 37 支日誌 → 35 支 data（餘 2 支 NO_DATA 聲明）→ docs 全引用
```

---

## §十六 正典審計（2026-12-19，收尾輪）

```text
proc_362be37e58ce｜EXIT=0｜A1–A12 = 12 PASS / 0 FAIL｜分母 = 60 支（= 實際 scripts 數）
orchestrator 起跑前 orphans = 0（前兩輪之遺留子進程已全部清除）
```

| 閘 | 內容 | 果 |
|:--|:--|:--:|
| A1 | 每支腳本有對應日誌（本名或 ALIAS） | ✅ |
| A2 | 每支非 probe 腳本有 data json（或已聲明） | ✅ |
| A3 | 無孤兒日誌／數據 | ✅ |
| A4 | 每個凍結檔在文檔中有記載 | ✅ |
| A5 | R1–R18 每輪有 docs 條目 | ✅ |
| A6 | 重跑閘數與存檔一致（全 60 支） | ✅ |
| A7 | 重跑輸出逐 byte 相同（全 60 支） | ✅ |
| A8 | 每個 data json 之 summary 與重跑一致 | ✅ |
| A9 | 每支非 probe 之閘數在 docs 被引用 | ✅ |
| A10 | append-only 更正節存在 | ✅ |
| A11 | 被更正之原文仍在 | ✅ |
| A12 | 四件套 registry block 一致 = partial/partial | ✅ |

```text
本輪修妥兩項真缺陷（非假紅）：
  A7：5 支 probe 之日誌原為 `| tail -N` 截尾 ⟹ 改全量重定向，5/5 cmp IDENTICAL
  A9：docs/43 用表格寫閘數，A9 只認 `N PASS / M FAIL` 字面 ⟹ 補逐支閘數清單
另：A2 首輪抓到 probe_p3_antisym 缺 data ⟹ 已入 NO_DATA
⟹ 正典成立：獨佔 ＋ EXIT=0 ＋ 分母 = 60
```

---

## §十七 正典審計（2026-12-19，R43／R44 後）

```text
proc_ee3a3fd0b05c｜EXIT=0｜A1–A12 = 12 PASS / 0 FAIL｜重跑分母 = 62 支
（scripts 共 63 支，其中一支為審計器自身、不入重跑集）
★ 與 §十六 之分別：多咗 R43（48）與 R44（49）兩支，及 R43 之 run1–run3 凍結檔
```

| 閘 | 果 |
|:--|:--:|
| A1 每支腳本有日誌（本名／ALIAS） | ✅ |
| A2 非 probe 腳本有 data json | ✅ |
| A3 無孤兒日誌／數據 | ✅ |
| A4 凍結檔全在文檔記載 | ✅ |
| A5 R1–R18 每輪有 docs 條目 | ✅ |
| A6 重跑閘數一致（62 支） | ✅ |
| A7 重跑逐 byte 相同（62 支） | ✅ |
| A8 data json summary 一致 | ✅ |
| A9 閘數在 docs 被引用 | ✅ |
| A10 append-only 更正節存在 | ✅ |
| A11 被更正原文仍在 | ✅ |
| A12 四件套 registry block = partial/partial | ✅ |

```text
⟹ 正典成立（獨佔 ＋ EXIT=0 ＋ 分母 = 62）；全鏈一致、零漂移
```

---

## §十八 正典審計（2026-12-20，R45 後）

```text
proc_8bcea70c2eb0｜EXIT=0｜A1–A12 = 12 PASS / 0 FAIL｜重跑分母 = 63 支
（新增 scripts/50_r45_m50_textures 及 R45 之 run1_FROZEN）
```

```text
⟹ 正典成立（獨佔 ＋ EXIT=0 ＋ 分母 63）；R45 已納入，可押 commit
```

---

## §十九 正典審計（2026-12-21，R46 後）

```text
proc_6d46c49eb995｜EXIT=0｜A1–A12 = 12 PASS / 0 FAIL｜重跑分母 = 64 支
（新增 scripts/51_r46_stabilizer 及 R46 之 run1_FROZEN）
```

```text
⟹ 正典成立（獨佔 ＋ EXIT=0 ＋ 分母 64）；R46 已納入，可押 commit
```

---

## §二十 正典審計（2026-12-21，R47 後）

```text
proc_6540ebfb5e26｜EXIT=0｜A1–A12 = 12 PASS / 0 FAIL｜重跑分母 = 65 支
（新增 scripts/52_r47_split_derivation 及 R47 之 run1_FROZEN）
```

```text
⟹ 正典成立（獨佔 ＋ EXIT=0 ＋ 分母 65）；R47 已納入，可押 commit
```

---

## §二十一 正典審計（2026-12-21，R48＋R49 後）

```text
proc_f79d69dc050e｜EXIT=0｜A1–A12 = 12 PASS / 0 FAIL｜重跑分母 = 67 支
（新增 scripts/53_r48_m7_axis、54_r49_channel_rank；前一輪 proc_b65c14fef31a 之 A7 FAIL
  已修：日誌移除 wall-clock 計時 ⟹ 現逐 byte 相同）
```

```text
⟹ 正典成立（獨佔 ＋ EXIT=0 ＋ 分母 67）；R48／R49 已納入，可押 commit
```

---

## §二十二 正典審計（2026-12-24，R50 handoff 處理後）

```text
proc_8763a95b70a2｜EXIT=0｜A1–A12 = 12 PASS / 0 FAIL｜重跑分母 = 68 支
（新增 probe_v4_axis，已入 NO_DATA；探針無閘 ⟹ 正典閘數不變 481 / 29）
```

```text
⟹ 正典成立（獨佔 ＋ EXIT=0 ＋ 分母 68）；R50 已納入，可押 commit
```

---

## §二十三 正典審計（2026-12-30，R51 handoff 處理後）

```text
proc_e4700738b6bc｜EXIT=0｜A1–A12 = 12 PASS / 0 FAIL｜重跑分母 = 68 支
（本輪只改 docs：docs/77 新檔、docs/35 §六 定稿、docs/76 §七 更正；零新腳本 ⟹ 閘數不變）
```

```text
⟹ 正典成立（獨佔 ＋ EXIT=0 ＋ 分母 68）；R51 已納入，可押 commit
```
