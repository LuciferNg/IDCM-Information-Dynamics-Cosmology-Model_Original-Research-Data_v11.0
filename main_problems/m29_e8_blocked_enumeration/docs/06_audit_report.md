# M29 §06 收尾審計報告（audit-verify）

> 收尾八步之②③⑥：自寫審計器 `scripts/08_audit_verify.py`（A1–A10 ＋ H1–H4），判詞見
> `data/08_audit_verify.json`；本檔只記**判據設計、本輪修正、殘留**，不抄審計自身計數（防自指）。
> 建檔：2026-12-03。

---

## §1 判據表

| 判據 | 內容 | 本輪狀態 |
|---|---|---|
| A1 | 腳本覆蓋：`scripts/[0-9][0-9]_*.py` 逐支在 `docs/05` 清冊內 | ✅ |
| A2 | doc→script：`docs∪四件套` 之 `scripts/NN` 引用逐條命中磁碟 | ✅ |
| A3 | data→doc：`data/*.json` 基名逐個在 `docs∪四件套` 出現 | ✅ |
| A4 | log↔json：每份帶 `checks` 之 json，同名 `.log` 之 `[PASS]`／`[FAIL]` 數須等於 `n_pass`／`n_total` | ✅（自指排除 `08_audit_verify.json`，其 log 由 shell tee 同步寫） |
| A5 | 引用解析：本地 `docs/NN` 斷鏈 = 0；跨記錄（pid 前綴／同行 pid／`IDCM-v`）跳過 | ✅ |
| A6 | 四件套：四份皆有 `state: closed` 且皆有水位錨 | ✅ |
| A7 | docs 可達：每份 `docs/*.md` 至少被 README 或 `01_problem_record` 提及 | ✅ |
| A8 | 數字溯源：關鍵常數在 data 池；文檔 ≥6dp token 逐字或半 ulp 可溯 | ✅ |
| A9 | 宣稱 vs 機核：`paths = 3696×NQ9`、`nblocks = 220`、`Σn = NQ9`、03/06 digest 一致、C5 兩跑逐位 | ✅ |
| A10 | 跨記錄字面依賴：M31 note 之 γ 鏈名 —— 含 γ 與數字之文檔行須帶 `/88`／`/90`／`Dirichlet`／`鏈名` | ✅（申報見 `docs/00 §0.7`） |
| H1 | `scripts/*.py` 無 `/tmp/` 字面（排除自身） | ✅ |
| H2 | 無字面 `True` 閘（`gate(..., True)`；排除註釋行與自身） | ✅ |
| H3 | docs∪四件套無 `U+FFFD` | ✅ |
| H4 | 每份 md 圍欄數為偶 | ✅ |

---

## §2 本輪（收尾）實際修正項（非放寬判據）

```
① scripts/03 C2 原為 gate(..., True) 恆真閘（docs/03 §8）→ 已改真斷言（220 行／n 域／
   paths≡3,696×n／全 finite），改名 C2_digest_table。數值逐位不變。
② scripts/03 C5 分支兩個真 bug：digest_table(tag2) 缺 nw、load_run(tag2) 缺 NW/NB；
   C5 現額外斷言 run2 覆蓋（e2 is None）。屬「首次執行 tag2 分支才暴露」，非判據放寬。
③ scripts/00／01／03／04／05／06 補 out["checks"]（{script, n_pass, n_total, n_fail}）；
   03 另寫 data/03_combine_<tag>.json（原只寫 ckpt），06 A4 改讀本地檔（fallback ckpt）。
④ 探針歸檔：ckpt 之 probe_*.py（6 支）＋ renice_guard.sh → scripts/oneoff/probes_m29/（7 檔）。
⑤ docs/02 §2.6.1 圍欄缺失（H4 捕捉）：該 fenced block 原無收尾 fence，已補；內容未改。
⑥ docs/00 §0.7 新增 γ 鏈名申報（回應 M31 note）；H2 誤報之註釋行、A5 同行 pid 規則、
   A8 千分位正規化，屬**判據自身修正**（誤報，非數據問題），逐項已寫入本節。
```

**重跑結果**：`scripts/00`–`06` 全部重跑，所有閘值與 2026-12-03 closed 判詞**逐位相同**
（03 C3 rel 見 `data/03_combine_runA_vs_runA2.log`；04 E₈ 三量見 `data/04_q3_tail_runA*.log`）。

---

## §3 下游影響（八步之⑥）

```
本輪改動類別：閘結構（C2 真斷言／C5 補參數）＋ own_checks ＋ 探針歸檔 ＋ 文檔圍欄／γ 鏈名。
對物理結論影響：零（所有判據值不變；V97、E₈、φ 投影、digest sha 皆逐位相同）。
對下游記錄影響：
  M14 docs/57 §十三「R8 → M29（… 落地未做）」屬措辭過時 ⟹ register handoff 發還（不改其檔）。
  M31 RA3「M29 /90 γ 表未標鏈名」⟹ 已申報（docs/00 §0.7）＋ 回執。
```

---

## §4 殘留（八步之⑧）

```
RA  源區間分塊 vs 歷史 8 段稠密：相對差 8.054e−16（≲1 ulp，非逐位）
    性質：累加次序不同（220 塊 vs 8 段）⟹ 結構層事實，非缺陷
    重開條件：若要逐位，須重建 p97C 之 8 段累加次序（屬 M14 產物）⟹ 本 M 不自行處理

RB  記錄錨「元素數 54,532,500」不可由本 M 重現（獨立算得 55,454,591，屬另一歸約）
    現況：M14 docs/49 §16.2 已裁「58,442,310 = 路徑數非非零元」；元素數出處源碼未找到
    重開條件：M14 交出 emb 濾之歸一化定義檔 ⟹ 屬其域

RC  worker 支（02）無 data json（9.0 GB／跑 runtime 大檔，紀律不入 data/git）
    已由 03 C1（12 acc size）與 06 A1–A2（paths／Σn）機核存在性與完整性

RD  07_status.py 與 watch_run.sh 之 stdout 含 volatile（進程數、ETA）⟹ 不作 byte-identical 判據

RE  ckpt 內 runA acc（9.0 GiB）＋ V97_runA（763 MiB）＋ V97_ref（763 MiB）留存
    2026-12-04 已刪冗餘 13.55 GiB（runA2／V97_runA2／gate_resume／smoke/run／tail_ck）：
    sha256 實證其與保留者逐位元相同或秒級可重建 ⟹ 零資訊損失；裁定見 `docs/07_ckpt_retention.md`
    代價：C5 兩跑模式不可再跑（重跑只得同一份 byte）；要重證須 `run_r2.sh runA2 12`（58 h）

新開放問題：無（本 M 屬工程落地型；四項判準 T1–T4 全成立。RB 屬上游 M14 域）

更正（2026-12-05，append-only）：上列 RE 之「runA acc 留存」已被全店 A 案取代 ——
  12-05 外部 session 刪 161 檔／13.66 GiB（含 M29 之 12 acc ＋ tail_ck，還原來源 /mnt/e 備份），
  本輪再刪無讀者之 V97_ref.npy。M29 現只剩 V97_runA.npy（763 MiB，結果本體）。
  能力損失：03 C1／C5、06 A1–A3 不可再機跑（需重跑 56.8 h）；判詞不變（各閘 12-03 真跑已入庫）。
  詳 `docs/07_ckpt_retention.md` §7。
```