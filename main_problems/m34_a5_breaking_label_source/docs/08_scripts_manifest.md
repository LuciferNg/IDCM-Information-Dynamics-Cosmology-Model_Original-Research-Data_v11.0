# M34 docs/08 — 腳本清冊（逐支：產物 data → 對應文檔節）

**日期**：2026-11-29（八步收尾輪）
**用途**：回應八步協議 ①「所有推導鏈腳本是否已存於 `/scripts`、過程與結果是否已記錄於文檔」。
**性質**：清冊（append-only；新增探針／腳本須以「更新節」補列，禁改原計數行）。

---

## §1 正典鏈（`scripts/0N_*.py`；`N = 00–08`）

| # | 腳本 | 產物 `data/` | 判詞 log | 對應文檔節 |
|:-:|:--|:--|:--|:--|
| 00 | `00_r1_candidate_inventory.py` | `00_inventory.json`（六候選凍結 sha ＋ 14 源檔 sha ＋ 31 verbatim） | `logs/00.txt`（57/57） | `docs/01` §〇–§二 |
| 01 | `01_a5_chain_disjoint.py` | `01_a5_chain.json`（A₅ 群論、A₅-set 計數、CA1） | `logs/01.txt`（20/20） | `docs/02` §一–§五 |
| 02 | `02_breaking_cost_ledger.py` | `02_ledger.json`（六候選 dof 賬本） | `logs/02.txt`（13/13） | `docs/03` §一–§五 |
| 03 | `03_density_gate.py` | `03_density_gate.json`（可達集重現、逐比、CGB、MC 10⁷） | `logs/03.txt`（14/14） | `docs/04` §一–§六 |
| 04 | `04_rigidity.py` | `04_rigidity.json`（N×K 六組合、τ/μ N 專屬、後驗診斷） | `logs/04.txt`（9/11） | `docs/05` §一–§三 |
| 05 | `05_verdict_summary.py` | `05_verdict.json`（判詞表、定理前提、殘留清帳） | `logs/05.txt`（7/7） | `docs/05` §四–§六；`final_result.md` |
| 06 | `06_theorem_closure.py` | `06_theorem_closure.json`（G1 二歧完備／G2 作用成本／G3 群剛性） | `logs/06.txt`（18/18） | `docs/06` §一–§六 |
| 07 | `07_sector_pinning_cgb.py` | `07_sector_pinning.json`（釘層二讀、釘層池 CGB、自由度賬、天花板） | `logs/07.txt`（11/11） | `docs/07` §一–§八 |
| 08 | `08_audit_verify.py` | `08_audit_verify.json`（九項判據 A1–A9 ＋ 逐項明細） | `logs/08.txt`（自 Tee 寫） | `docs/09_audit_report.md`（本輪新建） |

```text
合計（00–07）：151 檢查 ＝ 149 PASS ＋ 2 FAIL
其中 2 FAIL 皆為 scripts/04 之【事前凍結判據 FAIL】＝ 真發現（τ/μ 排除非 N-穩健），非程式錯；
原判據保留不動（T4.2／T4.2b），另立後驗節 T4.2p 診斷。
audit（08）：見 docs/09（水位隨輪次更新；四件套同步引用）。
```

## §2 每支腳本之可重跑性

```text
· 全部 /usr/bin/python3（numpy 2.4.6／sympy 1.13.1／mpmath 1.3.0）；PYTHONDONTWRITEBYTECODE=1
· 全部零外部下載、零 GPU、零網絡；上游只讀（v11 main_problems ∪ v10 main_problems ∪ register.jsonl）
· 確定性：連跑兩次 log 逐字相同（seed 固定：03 rng 3411／MC 20261129；04 無隨機）
· 每支自寫 data json，內含 `checks{n_pass,n_total,n_fail}` 供 audit A4 逐對核
```

## §3 缺口聲明（誠實）

1. **無 `scripts/oneoff/` 探針**：本 M 全程以 `scripts/0N_*.py` 正典腳本推進；臨時計算（例如
   天花板常數 784.964664 之手算核）已改為 `scripts/07` 內之後驗節（P7）機械化，唔存在只在
   ckpt 生存之探針。
2. **無大檔／.npy**：M34 全部產物為 JSON（最大 `07_sector_pinning.json` 之 1496-set 整數為字串），
   無 runtime 大檔需排除出 git。
3. **上游圖未重建**：C1 之「30 族」引 M12 實算（見 `docs/03 §六.1`），本 M 未重建 rhombic
   hexecontahedron —— 屬 M12 範圍，已在 docs 明文標記。
4. `docs/08`（本檔）與 `docs/09`（審計報告）為**收尾輪新增**，其引用之 script（08）已存在。

---

## §4 更新節（2026-11-29 第四輪；append-only）

新增一支正典腳本，補列如下（原 §1 之計數「N = 00–08」**更正為 00–09**，原行保留不動）：

| # | 腳本 | 產物 `data/` | 判詞 log | 對應文檔節 |
|:-:|:--|:--|:--|:--|
| 09 | `09_coset_lemma.py` | `09_coset_lemma.json`（陪集作用引理：k\*、各地板、A₆ 極大性 300/300、S₅ 反例） | `logs/09.txt`（21/21，hash-seed 不變 `993cc74eef94`） | `docs/10` §一–§六 |

```text
水位更新：scripts 00–10 = 223 檢查（220 PASS ＋ 2 FAIL＝真發現；08 audit 為 meta 排除）
確定性：scripts/09 於 PYTHONHASHSEED ∈ {預設, 7} 下 log md5 相同
```

## §5 更新節（2026-11-30 第五輪；append-only）

| # | 腳本 | 產物 `data/` | 判詞 log | 對應文檔節 |
|:-:|:--|:--|:--|:--|
| 10 | `10_handoff_reply_verify.py` | `10_handoff_reply_verify.json`（A₆=6／PSL=7／b/u 0.9023 dex／M24 算術／M26 位元） | `logs/10.txt`（**28/28**） | `docs/11` §二–§五 |

```text
水位：scripts 00–11 = 224 檢查（221 PASS ＋ 3 FAIL）；08 audit 為 meta 排除
首跑 23/28：5 FAIL 全屬本腳本 check 寫錯（非數學錯），逐條修正後 28/28（docs/11 §七）
```

## §6 更新節（2026-12-04；append-only）

| # | 腳本 | 產物 `data/` | 判詞 log | 對應文檔節 |
|:-:|:--|:--|:--|:--|
| 11 | `11_handoff_ledger_audit.py`（**唯讀** register） | `11_handoff_ledger.json`（出/入賬目、dangling、dup、pending、未回應表、回執/請求分類） | `logs/11.txt`（**13/14**，1 FAIL＝register 無 terminal 旗標，原樣保留） | `docs/12` §一–§六 |

```text
水位：scripts 00–11 = 223 檢查（220 PASS ＋ 3 FAIL＝2 事前凍結 ＋ 1 預註冊計數錯）
確定性：連兩跑 md5 相同 fe8325d6b0
```

## §7 更新節（2026-12-04；append-only）

| # | 腳本 | 產物 `data/` | 判詞 log | 對應文檔節 |
|:-:|:--|:--|:--|:--|
| 12 | `12_residual_register.py`（**定義處**） | `12_residual_register.json`（22 項殘留：MB 11／MC 6／MD 2／ME 3；MA = ∅） | `logs/12.txt`（**10/10**） | `docs/13` §一–§六 |

```text
水位：scripts 00–12 = 224 檢查（221 PASS ＋ 3 FAIL）
確定性：連跑 md5 相同（見 logs/12.txt 重跑記錄）
```

## §8 更新節（2026-12-04 第三段；append-only）

| # | 腳本 | 產物 `data/` | 判詞 log | 對應文檔節 |
|:-:|:--|:--|:--|:--|
| 13 | `13_number_trace_scan.py`（**全鏈掃描器**，唯讀） | `13_number_trace.json`（N1–N10、孤兒 0、豁免 3、實計水位） | `logs/13.txt`（**10/10**） | `docs/09 §14` |

```text
水位：scripts 00–13（14 支）；08（審計器）與 13（掃描器）屬 meta，不計入水位
     ⟹ 水位仍 224 檢查（221 PASS ＋ 3 FAIL）
N6 自我指涉防呆：掃描器自身結果不計入水位，否則水位隨掃描結果浮動（跑前已鎖）
N9 同理：13 之 log 由 shell 重定向、執行中為空 ⟹ 排除自身
```