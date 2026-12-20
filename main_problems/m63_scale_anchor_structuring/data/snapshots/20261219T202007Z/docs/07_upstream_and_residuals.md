# M63 docs/07 — 上游漂移台帳 ＋ 殘留／新開放問題（八步 ⑧）

> 執行：`scripts/07_upstream_drift.py` → `data/07_upstream_drift.json`｜canonical log：`logs/07_upstream_drift.txt`
> 水位：**12/12 PASS、0 FAIL、EXIT=0**
> 用途：① 每次收尾重跑上游漂移（紅線 15：判詞係上游判詞嘅函數）；② 集中列本記錄殘留與新開放問題。

---

## §一 上游漂移台帳（逐條 assert 現行權威內容；唯讀，不重推）

| 上游 | 本記錄依賴嘅權威內容 | 現況 |
|:--|:--|:--|
| M30 final_result | 「跨扇區比無通道 ⟹ 有量綱輸入總數 = 2」（扇區定理） | **仍在** |
| M30 final_result | 路 A 判死：`0/788` @5e−5 | **仍在** |
| M30 final_result | 路 C 判死：接駁比 `0/3,083` | **仍在** |
| M30 docs/00 | `N_IDCM = 1/(t_Pl·ω_ring)` 結構定義；`1.8018823340071709e40` | **仍在** |
| M59 README | 離散 RG 容量 sup `784.96`（vs 缺口 20.6 dex） | **仍在** |
| M51 README | `verdict = negative`（IRFP 路線死） | **仍在** |
| M6 README | 齊次性定理 ＋ B2 適足性 | **仍在** |
| M53 docs/17 | 唯一 `0-dof` 入口 ＝ 標度族 | **仍在** |
| M53 docs/18 | XC2／XC4 移交語（「絕對標度未物理化」） | **仍在** |
| M8 scripts/04 | `ω_ring = ω_site/44` ⟹ 本記錄 T1「44 = 頻率比」之機制依據 | **仍在** |
| M14 docs/55 | 族級判死（殘差因子 0 命中） | **仍在** |

```text
register 現行狀態（資訊，非判死）：M14 closed｜M30 closed｜M51 closed｜M59 closed｜M63 closed
                              M53 partial｜M6 partial｜M8 partial
⟹ 本記錄判詞所依之上游內容【零漂移】；上游 partial 之三項（M53／M6／M8）其「已立部分」即本記錄所引部分。
★ 若任一條轉紅 ⟹ 本記錄 H1／H4／T-M63-2／T-M63-3 須重算（重跑 scripts/02 與 07 即可判定）。
```

## §二 本輪（收尾輪）實質修正清單

```text
真缺口（3 類，全部已修）：
  ① A1f′：README docs 表漏列 `05_r4_receipt_check.md`（及新建 docs/06、07）⟹ 補列。
  ② A14 斷鏈 3 條：跨記錄引用誤寫成本地路徑
     （M53 之 22 號 R20 回執檔 ⟹ `M53:docs/…`；M30 之 00 號閘檔 ⟹ 「M30 之 `00_…`」）。
  ③ A15：register.jsonl 之 handoff／note 事件 `state`／`verdict` = None，原碼用 `.get(k, 舊值)`
     被 None 覆蓋 ⟹ 改為只取帶值事件。此類令「四件套 vs register」失去自動核對能力。

規則層修正（紅線 14）：
  ④ 03 之 X3 原以 mtime 判「prereg 先於首跑」；今日為修 ② 而編輯 prereg ⟹ mtime 反轉 4884s ⟹ 假 FAIL。
     改以【文檔內容錨】判（凍結簽＋日期；首跑留檔含 4 FAIL／20-24 原始輸出），mtime 降為 NOTE。

新增（本輪）：scripts/00_snapshot.sh（B8 autosave）、06_record_integrity.py（記錄層 14 閘）、
  07_upstream_drift.py（上游 12 閘）、docs/06、docs/07、README 產物對位表（ALIAS）＋重跑指令塊。
```

## §三 殘留（承前 §九，未變）

```text
Z1 t_Pl 之 corpus 值只 7 位（精確 ħ/M_Pl = 5.39124644954770102e−44）：一切「R vs 1/μ」殘差
   （1.02101e−7）全歸此；判據以「殘差 = 輸入舍入」逐位對上（K6b／K14b）。
Z2 L6（κ² = M₀·ω_scale）之 ω_scale 未被任何關係約束：若他日被結構定死，L6 由「單位語句」
   升為「跨錨候選」⟹ 必重跑 scripts/02 判準（重開路徑已預留，docs/02 §七③）。
Z3 M59 R3 之 X₀ = 6.4169538e9 與本輪重算 dev 1.2e−5（其 input 慣例未明）；跨記錄重現以 1e−4 記，
   實質判據由 X₀ ≡ μ√N_IDCM 恆等承擔（K11b）。
```

## §四 新開放問題（本記錄產生，供後續 session／他記錄接手）

```text
N1【結構】μ 之 modulus 地位可否被新算子類打破？
   重開條件（機械式）：新增一條關係同時含 a 與 g、不引入新變量、零新常數、附樣本外預言
   ⟹ 令 v = e_a − e_g ∈ rowspan(A_ℒ)。8 類既有候選全零 bit（T-M63-3）；未試者屬「新註冊類」。
N2【數值】ω_scale 之結構身份（若被定死，L6 升格；見 Z2）。
N3【跨記錄】宇宙年齡 13.774279 Gyr 與環週期 13.470067796549 Gyr 之差（2.26 ％）之結構意義
   —— 屬 M6／O121 域（T_ring = 2π/ω_ring；t_true = 131T_ring + τ）；本記錄只作 N_IDCM 之語義校正，不重推。
N4【方法】「乘純計數不變性」（T4）可一般化：任何 modulus 判詞都應測「乘純計數後是否仍不可決定」
   —— 建議他記錄沿用（己方判準已內建，見 scripts/05 T4）。
```

## §五 一句總結

```text
本記錄（M63）判詞不變：H2 標度差／H1 ✗／H3 ✗／H4 【封】；R3 之後升級為 T-M63-3（型式封閉）。
本輪只做記錄層收尾：檔件對位、五覆蓋閘、autosave、數字溯源零孤兒、引用零斷鏈、上游零漂移。
```

---

*⑧ 收案 ｜ 2026-12-19*
