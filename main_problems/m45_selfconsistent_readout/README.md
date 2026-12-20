# M45 — 自洽讀出層（Self-Consistent Readout）

**問題（一句）**：零自由係數嘅隱式方程 `F(m)=0` 可否喺 `[m_e, m_t]` **恰**給出 9 個解並命中質量譜？

| 項 | 內容 |
|:--|:--|
| 版次 | v11.0 |
| 狀態 | 🔴 closed（negative／否證） |
| verdict | `falsified` |
| 來源 | M40 §十七（R10 值域—指數對偶）之未封形態 |
| 判別關鍵 | 解**數**恰 = 9（⟹ 排序唯一 ⟹ 零逐味選擇） |
| 判詞 | H1 生（5 族零擬合常數，N=9）｜H2 死（0/9，7 味 > 10%）｜T1–T3 三支封死｜R2 主瓶頸=值域 430.52×｜R3 殘項=重加權 20–24 bit｜R4 缺口形狀=天花板 14.033＋展寬 9.290｜**R5 撤回「輕扇區結構性」（零超額）**｜R6 缺口**證明為外部**（不可約 15.3754 bit）｜R7 帳本 15 條（證據 11／簿記 2／撤回 2） |
| 圍欄 | **零 handoff**（本題帶公設前題 A1–A4；外派即成他 M 之前提 ⟹ 推導污染） |

## 一句結論

解數恰 9 確實存在（F2 族 5 例，`x = A cos²(πx/Λ)`，A、Λ 全在已註冊集內），
但 **「N=9（零選擇）」與「1% 命中」互斥**：最佳 9 解族之 maxdev = 20.72，
而 1% 精度需 `N ≥ 1.69e7`（成本 ≥ 187.2 bit ≫ D = 8.9773）。
根位置係係數之函數（T3）⟹ 零係數即零資訊 ⟹ 隱式形態只是顯式形態閉合問題之重述。

## 與他 M 之關係

```
M40（關係格層 closed/negative）── 封「顯式族＋指數」（R2／R5／R9／R10／R11／R12／R13）
M26（乘積譜 closed）──────────── 封「固定算子之特徵值」型載體
M45（本 M）───────────────────── 封「隱式方程之解」型：解由方程定，但仍由係數定
M36／M38／M41 ──────────────── 本 M 之 T3 所引前件（成本守恆／𝔽-閉合／容量）
```

## 檔案

| 檔 | 用途 |
|:--|:--|
| `01_problem_record.md` | 圍欄／來歷／H1–H3／候選形態 E1–E4／陷阱 |
| `SESSION_START.md` | 接手起點：三個必讀數、六條陷阱、建議首步 |
| `docs/01_prereg.md` | 跑前凍結：判準、振幅階梯、533 族枚舉、對照族、null、bit 成本 |
| `docs/02_result.md` | 執行結果：H1 生／H2 死／調參支／密度前沿／null／bit 會計 |
| `docs/03_theorems.md` | T1 振幅天花板｜T2 解數—精度對偶｜T3 根數據｜T4 對照族無鑑別 |
| `docs/04_conditional_closure.md` | 後驗：條件式閉合（假定 k bit 再回推）＋ T6 bit 下界定理＋五個 bit 量分離 |
| `docs/05_prereg_r2.md` | R2 凍結：容量—值域分解之判準（C1–C6）與預言 P1–P6 |
| `docs/06_r2_result.md` | R2 結果：精確最優指派、容量曲線、T6′ 條件式閉合、瓶頸判定（R 型） |
| `docs/07_prereg_r3.md` | R3 凍結：讀出有效 bit 之分解判準（C1–C7、P1–P6）＋零 handoff 圍欄 |
| `docs/08_r3_result.md` | R3 結果：輕扇區盈餘 +168.7 bit（區間 [69.4,168.7]）／重扇區赤字 −20.4 bit ⟹ 殘項 = 重加權算子 |
| `docs/09_prereg_r4.md` | R4 凍結：詞彙律（arcsine）／運輸分解／湊數檔案之判準 |
| `docs/10_r4_result.md` | R4 結果：n(γ_k)=k、配對 4−γ=γ、T_rel 134.42、分解 14.033+9.290、開關 x=B=4 |
| `docs/11_prereg_r5.md` | R5 凍結：輕扇區對齊之 look-elsewhere 判準（三先驗＋免先驗統計量） |
| `docs/12_r5_result.md` | R5 結果：**撤回**輕扇區「結構性」（39.382 vs null 41.323，零超額） |
| `docs/13_prereg_r6.md` | R6 凍結：環貢獻分拆之判準（C1–C7）與預言 P1–P6 |
| `docs/14_r6_result.md` | R6 結果：𝒦=−0.102、𝒦_heavy 7.974、相對份額 0.2767%、Δ=15.3754 ⟹ **證明為外部** |
| `docs/15_prereg_r7.md` | R7 凍結：主張帳分類（6 類）＋ 𝒦 之 null 判準 |
| `docs/16_r7_result.md` | R7 結果：帳本 15 條（證據 11／簿記 2／撤回 2）＋ z=−0.432 ⟹ 𝒦 屬典型 |
| `final_result.md` | 正典判詞（RESULT_TEMPLATE：四態 emoji、無歷史敘事） |
| `scripts/01–12` | 可重跑腳本（15/15、12/13、9/9、11/11、4/4、9/9、9/9、9/9、9/9、6/6、7/7、6/6 PASS） |
| `data/`、`logs/` | JSON 數據 ＋ 逐支 stdout（append-only） |

## 重跑

```bash
for s in 01_amplitude_ceiling 02_candidate_scan 03_tuned_period 04_dof_null 05_coincidence_budget; do
  PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/$s.py
done
```

> 02 之唯一 FAIL = `K1`（prereg §4 原判未觸發：對照族 0.9717 差過候選 0.8493），已由後驗 `K1b` 覆蓋，不作死判。