# M40 — 關係格層

問：結構可否供質量之**乘性關係**（sum rule），而唔係數值比？

**狀態**：🔴 `closed` / **negative**（四輪，2026-12-05；T5 形式無關 no-go）｜R1 ✅（M38-R3 封）｜R2 ✅（三族彩票，E ≫ 0.01 ＋ 判準層地板 `E_single = 0.975`）｜**T4 ✅ 關係層 no-go**：`C_f` 無結構 ∨ `C_f` 全等 兩支皆假（dev O(1)；44P9 = 47.87 bit）⟹ 關係命中 = 1 bit 輸入，非結構預言

## 首輪一句

```
R1 整數算子（≤88 維）之有理特徵值 ∈ ℤ、|λ| ≤ 88 ⟹ 精確有理比 span ≤ 88 < 79949.5
   ⟹ M38-R3「非𝒜 族系統枚舉」由譜半徑＋整性兩行封死（免枚舉）
R2 504 ordered triples，m_i m_j = M₀ m_k：3σ 命中 4 個、E = 0.843（彩票）、
   最佳 u·c/s 仍差 5.3%（0.857×3σ）⟹ 關係族無結構性命中
```

## 檔案

| 類 | 檔 | 內容 |
|:--|:--|:--|
| 腳本 | `scripts/01_relation_scan.py` | R1 譜半徑界 ＋ R2 乘性關係掃描（8/8 PASS） |
| 腳本 | `scripts/02_relation_scan_r2.py` | R2 輪：F1 φ^n／F2 γ_a/γ_b／F3 整數三族全掃 ＋ 判準層 E 地板 ＋ 10⁷ null（17/17 PASS） |
| 數據 | `data/01_relation_scan.json` | 504 triples、命中、E、best |
| 數據 | `data/02_relation_scan_r2.json` | 三族 combos／命中／E／best、E_single、E_ind、null MC |
| 日誌 | `logs/01.txt`、`logs/02.txt` | canonical stdout |
| 腳本 | `scripts/03_dof_nogo.py` | T4 二分 no-go：rank/dof、吸收性、(B) γ-格全搜、成本閘（9/9 PASS） |
| 數據 | `data/03_dof_nogo.json` | (B) 最佳擬合、44P9 bit、吸收 300/300 |
| 腳本 | `scripts/04_t5_invariant_nogo.py` | T5：(ℝ₊)⁹ 作用自由、不變量環平凡、三類形式吸收、γ 空間恆等（8/8 PASS） |
| 數據 | `data/04_t5_invariant_nogo.json` | 不變量檢定、加性 21 條對偶族、乘性重合 0 |
| 腳本 | `scripts/05_closeout_audit.py` | 收官審計：無歷史殘留、數字對 data、42/42 總計（8/8 PASS） |
| 文檔 | `docs/07_r5_prereg.md`／`docs/08_r5_result.md` | R5 預註冊（P1 三支／P2 兩下界）＋ 結果：奇支三支全死、bit 下界 8.9773 |
| 腳本 | `scripts/06_r5_bit_bound.py` | 7/7 PASS：γ 扇區前件、尺度算術、P1(i)(ii)(iii)、P2 下界、容量對比 |
| 摘要 | `final_result.md` | 結論摘要（RESULT_TEMPLATE 格式；🔴 否證 ＋ 9 條不得重推） |
| 文檔 | `docs/01_r2_prereg.md`、`docs/02_r2_result.md`、`docs/03`–`docs/06` | 兩輪凍結判準；R2 結果；T4 收案；T5 形式無關 no-go ＋ 反駁條件 |

## 為何值得立此 M

M36 定理 C（數值成本 ≈111 bit，與載體無關）＋ M38 定理 F（𝔽 內精確有理比只有 7 個值）封死「數值」路線；
**關係**係 codimension-1 約束，成本 ~0 bit，係唯一未測之預言類型。

## 相關

M36 `docs/08 §四`｜M38 `final_result §⚪ R3`、`docs/05`（定理 F/D/N）｜M33 Z4｜M1 §八 T1（M₀ 錨值）
## 關係（2026-12-10 更新）

| M | 關係 |
|:--|:--|
| **M14** | §五十四 首算 MERA／K_tree 容量 = 0 bit ⟹ 樹側亦封（本 M `docs/08 §9`） |
| M37 | 用 176 奇模作 parity 定向 ⟹ 本 M 之 R-5 由使用行為關閉 |
| M6 | 離散容量 1 bit ⇔ 離散錨 1 類 `{44 ≡ 88}`（4/4） |
| M15 | 跨載體供給上限 log₂3 = 1.5849625 bit ⟹ 不能供 8.9773 |
| M36 | 成本泛函 C 與本 M 三下界屬不同泛函，不可相加 |
| M41 | 三本帳互不相加；容量由其繼承未再花 |
| M44 / M45 | 本 M 缺口之後續（樹側 → 已 merge M14；自洽讀出 → 他 session） |
