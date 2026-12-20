# M60 全鏈審計（audit-verify）— 2026-12-16

> 觸發：調律者 8 項指令（第 2／3／6／7 項）——審計本主題全部未審腳本與未檢文檔，確保全鏈無漂移、無斷鏈，
> 受影響之下游全部重算。
> 方法：**重跑逐字比對（drift）** ＋ **文檔層機械閘**（scripts/07）＋ **產物互核**（log ↔ data ↔ doc）。
> 結論：**漂移 0、斷鏈 0、FAIL 0**。腳本檢查 120 PASS；文檔層審計 12 PASS。

---

## §一 審計範圍（水位）

```text
腳本 7 支：00_a5lib｜01_r1_cp_heavy｜02_r1_operator_space｜03_r1_audit（既有獨立審計）
          04_r2_composite｜05_receipt_verify｜07_doc_check（本輪新增，文檔層）
文檔 8 篇：01_r1_prereg（凍結）｜02_r1_result｜03_r1_audit｜04_r2_composite
          05_handoff_m58｜06_receipt_m58｜07_residuals（本輪新增）｜08_final_audit（本檔）
四件套  ：README｜SESSION_START｜01_problem_record｜final_result（本輪全部同步）
數據/log：data 00–05、07；logs 00–05、07（每支腳本一份，皆帶 SUMMARY 行）
```

## §二 重跑逐字比對（drift = 0）

```text
方法：本次以 fresh log 重跑，與 stored log 逐字 diff（不信任自報）。
00_a5lib.py            EXIT=0   29/29    新增自檢入口後首次落 log
01_r1_cp_heavy.py      EXIT=0   IDENTICAL
02_r1_operator_space.py EXIT=0  IDENTICAL
03_r1_audit.py         EXIT=0   IDENTICAL   （40/40；重跑 200s+）
04_r2_composite.py     EXIT=0   IDENTICAL   （5/5；sympy）
05_receipt_verify.py   EXIT=0   IDENTICAL   （9/9；mpmath）
⟹ 六支結果腳本之 stored log 皆可由現行腳本【逐字復現】；無時間戳／隨機性殘留（種子固定 60060／6066）。
```

## §三 文檔層機械閘（`scripts/07_doc_check.py`，12/12 PASS）

```text
A1  每支腳本皆有 stored log（7/7）                                        PASS
A2  結果腳本 01–05 皆有 data JSON                                       PASS
B1  每個 log 皆有可機讀 SUMMARY 行（自身 log 除外，見 §五①）              PASS
C1  SUMMARY 計數 == 機械 recount [PASS]/[FAIL]（防自報造假）              PASS
D1  每個 data JSON 之 summary == 其 log 之 summary                      PASS
E1  docs 內 scripts/logs/data 引用【全部】解析到真實檔案（dangling = 0）   PASS
F1  無孤兒腳本（每支皆被文檔／README 引用）                               PASS
G1  19 條「文檔數字 ← 產物」claim 雙向核對（見 §四）                       PASS
H1  final_result 宣稱之檢查總數 == logs 實算（120 == 120）                PASS
I1  四件套齊備                                                         PASS
I2  final_result 記齊 R1／R2／R3                                       PASS
I3  README 記齊 verdict 與 R3 範圍更新                                  PASS
```

## §四 數字漂移核（G1 之 claim 表，節錄）

```text
docs/02 ⊢ 23 PASS ⟵ logs/01；14 PASS ⟵ logs/02；40 PASS ⟵ logs/03
docs/04 ⊢ 5 PASS  ⟵ logs/04；denoms ['1','deg=6'] ⟵ logs/04
docs/06 ⊢ 9 PASS  ⟵ logs/05；2.9387757／3.8815e40／35.15211／1.49693e-10／2.49e-35／34 ⟵ logs/05
docs/02 ⊢ 錨 1,1,3,6,12 / 0,1,3,6,12 ⟵ logs/00（完整行為 1,1,3,6,12,21 與 0,1,3,6,12,20）
docs/02 ⊢ Majorana 1,1,3,5,10,16 ⟵ logs/01；帳 −2／−6 ⟵ logs/02（E2 陣列）
```

本輪**發現並修正**之三處文檔層缺陷：

```text
W1  final_result 檢查總數 stale（82 → 實算 120，00 與 05 未入帳）          已改
W2  README 缺 R3 範圍更新（I3 首跑 FAIL）                                 已補
W3  docs/05 §二「合計 82」為送出時實況；以 §六 附註聲明現時 120（原文不動）  已附註
```

## §五 審計工具自身之兩處必要修正（記錄，非隱藏）

```text
① 07_doc_check 讀自身 log 恆空（shell 重定向先截斷）⟹ 由 log-body 檢查中排除自身 stem，
   存在性交由 A1；此為工具正確性修正，非放寬標準。
② 07 首版三条 claim 對錯位（00 之錨行為 6 元素列表、02 之 E2 為陣列）⟹ 修正 claim 字串後
   全綠；屬 claim 表筆誤，非產物漂移。
```

## §六 受影響下游之重算（第 6 項）

```text
H-1 M58 回執（docs/07）經 R3 獨立重建 9/9 ⟹ 影響面：【只】M60 之判詞範圍（單凝聚 → 多凝聚）
    ⟹ 已改：final_result（範圍更新段）、README（R3 段）、docs/02 §九、docs/05 §六、
      01_problem_record §八、SESSION_START §五。**M60 內部無任何數值依賴該回執** ⟹ 無需重算數字。
H-2 我方回執（→ M58，含 F1 更正建議）⟹ 影響面在 M58 側（其 docs/07 之一行判準措辭）。
    本主題不代改；已以 register 交件。
H-3 M50 R59 之判準更正（B₂>0 ∧ |B₁|<2B₂）⟹ 已納入 ① 判準核（34 例假報實測）；不影響 M60 判詞。
H-4 M52 R12-B/R13 之錨數 ⟹ 由 00_a5lib 獨立重算，逐位相符 ⟹ 無漂移，無需下游重算。
```

## §七 交付狀態（第 4／5 項）

```text
register 入向：1 條（M58 回執 01:50:13）→ 已核（docs/06）→ 已回執（handoff → M58，docs/06 為 ref）
現狀：待承接 0、[已回應]；M60 state = closed、verdict = negative（不撤回）
出向：3 條（00:57、01:48 兩件交 M58；回執 1 件）
```

## §八 一句話

```text
六支結果腳本逐字可復現、120 檢查 0 FAIL、文檔層 12 閘全綠、斷鏈 0、待承接 0；
四件套已同步；殘留 7 項全屬可選深化或他主題，無一改變 closed/negative。
```

---

## §九 ★ 本法之【界限】（R4 追加 —— 本輪審計自身之教訓）

```text
本輪 §二 之「逐字 IDENTICAL」證明了【可復現性】，但【不證明判詞正確】。
實例：scripts/04（R2）之輸出逐字可復現，而它對「det(M_N) 是否整除分子」之判斷係【錯】的
      —— 錯因係 sp.cancel 未加 extension=True（係數含 √5 時留假分母）。
      ⟹ 漂移審計（drift）與 正確性審計（correctness）係兩件事；
        後者要【獨立方法互核】（R4 用：多變數除法餘式／有理點精確代入／cancel(extension=True) 三方）。
本檔 §三 之 12 閘屬【結構與一致性】，同樣抓不到「方法用錯」之錯誤 —— 已在 docs/09 補上
「同一命題至少兩種獨立算法」之要求。
```
