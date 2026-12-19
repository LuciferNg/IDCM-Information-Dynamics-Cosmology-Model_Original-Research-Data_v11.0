# M29 §07 ckpt 封存／刪除裁定（npy 保留策略）

> 觸發：`/home/wsl/idcm_ckpt/M29/data` 佔 24 GiB。問題：npy 應**封存**抑或**刪除**。
> 裁定日期：2026-12-03（本檔為 append-only 憑證，含刪前 sha256 manifest）。
> 結論：**兩者都唔係答案** —— 有 sha256 實證之**冗餘**直接刪（零資訊損失），
> **唯一內容**只留一份正典向量；「封存」在本案應理解為「留 manifest 而非留 bytes」（float64 壓縮≈零收益）。

---

## §1 盤點（刪前，23.87 GiB / 35 檔 >1 MiB）

| 項 | 大小 | 內容 | 重建成本 |
|---|---:|---|---|
| `runA/` | 9.0 GiB | 12 × `acc_w*.npy`（799,075,328 B）＋ 50 × `dig_*.jsonl` | **56.8 h**（唯一昂貴物） |
| `runA2/` | 9.0 GiB | 同上（第二跑） | 58.5 h |
| `gate_resume/` | 3.0 GiB | `ref/`＋`res/` 各 2 × acc（resume gate 對照） | **166 s**（`scripts/05`） |
| `V97_runA.npy` | 763 MiB | 合併結果向量（正典） | 118 s（由 `runA/acc`） |
| `V97_runA2.npy` | 763 MiB | 第二跑合併向量 | 119 s（由 `runA2/acc`） |
| `V97_ref.npy` | 763 MiB | 歷史 8 段稠密參考（上游 p97C） | 上游 `idcm_ckpt/e8`（75 GB 仍在） |
| `smoke/run/` | 763 MiB | 4 塊 x 200k 態冒煙產物 | 分鐘級 |
| `tail_ck/` | 60 MiB | Q3 尾鏈 φ 投影快取 | **冷啟 921 s**（2026-12-04 實測；先前 81 s 屬暖快取殘留，非重建成本） |
| 其餘（probe／log／backup／run1） | <1 MiB | 排程與探針 | — |

## §2 ★sha256 實證（本檔最重要一節）

對全部 35 檔取 sha256（33 s）後逐檔比對，得**比 T3 更強**之事實：

```
runA/acc_w0..w11  vs  runA2/acc_w0..w11 ：12/12 逐檔 sha256 相同（不同 0）
V97_runA.npy       vs  V97_runA2.npy    ：相同（325fbdd57d33af18…）
tail_ck/m29_t75_runA vs runA2           ：相同
gate_resume/ref/*  vs  gate_resume/res/*：相同（2/2）
```

⟹ T3 原判「兩跑 digest 逐字節相同 ＋ V97 逐位相同」可**升級**為：
**中間態（12 個 worker 累加向量）亦逐位元相同** —— 即兩跑不只同結果，連累加殘餘都全同。
⟹ `runA2/` 與 `V97_runA2.npy` 係 `runA/`、`V97_runA.npy` 之**位元級副本**，
   刪之為「去重」而非「毀證據」。

## §3 三案成本階梯

| 案 | 動作 | 刪後佔用 | 代價 |
|---|---|---:|---|
| **A 全封存** | 全部保留，只此 manifest | 24 GiB | 零風險，零節省 |
| **B 去重（本檔裁定）** | 刪 `runA2/`、`V97_runA2.npy`、`gate_resume/`、`smoke/run/`、`tail_ck/` | **≈10.6 GiB** | 零資訊損失（sha 已證）；`03` 兩跑模式（C5）不可再跑 —— 但重跑只會重得同一份 byte，無新資訊 |
| C 只留正典向量 | 再刪 `runA/`（12 acc） | ≈1.6 GiB | `03`／`06` 機核失去 2 min 重跑能力 ⟹ 要驗須重跑 56.8 h |

## §4 裁定與清單

**取 B 案。** 保留（唯一內容，共 ≈10.6 GiB）：

```
runA/            12 acc（56.8 h 原始計算）＋ dig jsonl
V97_runA.npy     正典結果向量（04／03 C3 之輸入）
V97_ref.npy      歷史參考（上游 e8 仍在 ⟹ 可重建，但留一份省事）
probe_*.py／*.json、renice_guard、backup_03、run1/（排程）
```

刪除（冗餘或秒級可重建，共 ≈13.55 GiB）：`runA2/`、`V97_runA2.npy`、`gate_resume/`、
`smoke/run/`、`tail_ck/`。

**重開條件**：若日後要重跑 C5（兩跑同碼）⟹ 依 `scripts/run_r2.sh runA2 12` 重跑 58 h 即可；
或直接比對本檔 manifest 與重跑輸出之 sha。若磁碟再告急 ⟹ 轉 C 案（省 9 GiB，代價如上）。

## §5 刪前 sha256 manifest（35 檔，2026-12-03 23:5x 取）

```
SHA256(64)                                                          BYTES       PATH
971b04773a3565ebc04724273f3016df7577c4ba6fa2da40850529074847113b  799075328  gate_resume/ref/acc_w0.npy
8a8e8da08f4dd37215c2120684e7af6eea9f8e13ea7e4c69b3e5a45f6a5cbe6c  799075328  gate_resume/ref/acc_w1.npy
971b04773a3565ebc04724273f3016df7577c4ba6fa2da40850529074847113b  799075328  gate_resume/res/acc_w0.npy
8a8e8da08f4dd37215c2120684e7af6eea9f8e13ea7e4c69b3e5a45f6a5cbe6c  799075328  gate_resume/res/acc_w1.npy
87382d860fcbc8d447385a28600cd30210a0e3d18a2960fffb5348aa244ccffa  799075328  runA2/acc_w0.npy
7eda3e0edc97ec3bc87a894a20b69276475bb73b6a928b04e4f82d7f1d04513f  799075328  runA2/acc_w10.npy
2d31294b364e822cd6ef5ce4831524f0581c390d5fefc41bb0e7806ef74b085d  799075328  runA2/acc_w11.npy
cda09662b295fc5972b4565b47717d38b5ffa2cdbe39214d03d6fd1773f58925  799075328  runA2/acc_w1.npy
89bc4d678025b3eafb71dd08206665975c2a7cb0d4a34f68c45f1c2aeaabb114  799075328  runA2/acc_w2.npy
ddada88e6ab1a73508f508cc022acc96607eab00821f9a71c8fd03251f01a970  799075328  runA2/acc_w3.npy
f139d8c0629b76dc2ea4f1df1ef3d9ed0b47fe6a6b667d0c97d41fc76c07a31d  799075328  runA2/acc_w4.npy
31def9932a9f60d98dcfc7307053d867d0ac49d4a539a7941c28ceba914da389  799075328  runA2/acc_w5.npy
f1e250104bbb8b6b19c7eb94149de85a260423a16b73bb8e2b4231fb0cd0d255  799075328  runA2/acc_w6.npy
e72d106222a3b194cd69b505afdc644ab40cb1b26400d7b77f6f49e4adacdeb4  799075328  runA2/acc_w7.npy
a914d6fd7083820d5e31ad7aef81948448f38123abc8df4a7cd8c70ecf075dcc  799075328  runA2/acc_w8.npy
ffed00a26119a1d05d7bdcfe45d4f57b03b2dcb5c8c4d5353fbd05766ba47b28  799075328  runA2/acc_w9.npy
87382d860fcbc8d447385a28600cd30210a0e3d18a2960fffb5348aa244ccffa  799075328  runA/acc_w0.npy
7eda3e0edc97ec3bc87a894a20b69276475bb73b6a928b04e4f82d7f1d04513f  799075328  runA/acc_w10.npy
2d31294b364e822cd6ef5ce4831524f0581c390d5fefc41bb0e7806ef74b085d  799075328  runA/acc_w11.npy
cda09662b295fc5972b4565b47717d38b5ffa2cdbe39214d03d6fd1773f58925  799075328  runA/acc_w1.npy
89bc4d678025b3eafb71dd08206665975c2a7cb0d4a34f68c45f1c2aeaabb114  799075328  runA/acc_w2.npy
ddada88e6ab1a73508f508cc022acc96607eab00821f9a71c8fd03251f01a970  799075328  runA/acc_w3.npy
f139d8c0629b76dc2ea4f1df1ef3d9ed0b47fe6a6b667d0c97d41fc76c07a31d  799075328  runA/acc_w4.npy
31def9932a9f60d98dcfc7307053d867d0ac49d4a539a7941c28ceba914da389  799075328  runA/acc_w5.npy
f1e250104bbb8b6b19c7eb94149de85a260423a16b73bb8e2b4231fb0cd0d255  799075328  runA/acc_w6.npy
e72d106222a3b194cd69b505afdc644ab40cb1b26400d7b77f6f49e4adacdeb4  799075328  runA/acc_w7.npy
a914d6fd7083820d5e31ad7aef81948448f38123abc8df4a7cd8c70ecf075dcc  799075328  runA/acc_w8.npy
ffed00a26119a1d05d7bdcfe45d4f57b03b2dcb5c8c4d5353fbd05766ba47b28  799075328  runA/acc_w9.npy
4a2898a5bab526f5a749d01256f951dc0c19dd713c9d89f927b5d85edda58eb1  799075328  smoke/run/acc_w0.npy
1125c241003de10030afa7a72d31cfde06a6aef196cb22adb8e4849389cbee2f  13698560  tail_ck/m29_t75_runA2.npy
1125c241003de10030afa7a72d31cfde06a6aef196cb22adb8e4849389cbee2f  13698560  tail_ck/m29_t75_runA.npy
39b792f3708715bcc7c2543ed3ed49578ebab3ad99c4195a1967e32f5d40c81e  34246208  tail_ck/qui5.npy
a16465c087f40d19bf1a812e7cd9b39d38069face387851bb45963406bd6ee1a  799075328  V97_ref.npy
325fbdd57d33af18206b8636e77434e20b689892d797a6d2ebdf3f2c9627d46a  799075328  V97_runA2.npy
325fbdd57d33af18206b8636e77434e20b689892d797a6d2ebdf3f2c9627d46a  799075328  V97_runA.npy
```

## §6 執行記錄與事後更正（append-only，2026-12-04）

```
刪除時刻：2026-12-04 00:0x（HKT）｜刪 runA2/、V97_runA2.npy、gate_resume/、smoke/run/、tail_ck/
刪後：24 GiB ⟹ 11 GiB｜磁碟可用 239 ⟹ 253 GB

刪後自足性驗證（保留集能否重跑全部機核）：
  03 runA  → 4/4 PASS（C2 digest sha 9cbf67e0…、C3 rel 8.054e-16 皆與刪前逐位相同）
  06 runA  → 4/4 PASS（A1 違例 []；A2 Σn = 3,679,075,400；A3 三塊 bit=True；A4 sha 同）
  04 runA  → 3/3 PASS（921 s，冷啟）：E₈ −199888.18990182545、Δ −2.910e-11、rel 1.456e-16
  V97_runA.npy sha256 重生成後不變：325fbdd57d33af18…（== 刪前）

更正（本檔 §1 原文保留）：
  `tail_ck` 之重建成本原文寫「81 s」——該數字來自暖快取狀態（連續跑第二次）。
  刪 cache 後冷啟實測 921 s。判定不變（仍屬「分鐘級可重建」一類）。實測：刪後跑 04 於 23:05 **自動重建** tail_ck（46 MiB，3 檔），代價為該次冷啟 921 s；之後再跑仍 81 s（暖快取）。
  但成本數字已按實測更正，避免日後以錯誤成本再裁。
```

## §7 第二次裁定（2026-12-05，全店 A 案後之現況）

> 背景：外部 session 於 2026-12-05 對整個 `/home/wsl/idcm_ckpt` 執行「A 案」，刪 161 檔／
> 13.66 GiB（清單 `RETENTION_DELETED_20261205.txt`，還原來源 `/mnt/e/IDCM Backup/idcm_ckpt/<同路徑>`），
> 並按專案重構為 `M29/data/…`（原 `m29/`）。**本 M 之 §4「保留 runA/ 12 acc」已被該次全店動作取代。**

### 7.1 M29 實際現況

```
刪（12-05，全店 A 案）：runA/acc_w0..w11（12 檔，9.0 GiB）、tail_ck/（3 檔）
         另刪（同案）：M14/data/e8/p97B/p97C/p97D 各 8 片、p79 系列、e7ckpt2/B 等（共 161 檔）
本輪（12-05）曾刪 V97_ref.npy 763 MiB ⟹ **已即時還原**（/mnt/e 備份，sha a16465c0… 逐位相符）
  誤判經過：讀者圖見 03／04 之 hist 讀 p97C_0..7，遂判 V97_ref「無讀者」；
  但 p97C 8 片已於同日全店 A 案刪除 ⟹ 該判據失效（快取之上游已不存在）
保留：V97_runA.npy 763 MiB ＋ V97_ref.npy 763 MiB（全店 A 案明示保留之 3 檔之二）＋
      runA/dig_w*.jsonl 12 檔 ＋ run1/ ＋ 探針腳本
M29 現佔 1.5 GiB｜磁碟可用 355 GB
```

### 7.2 為何 V97_ref 可刪、V97_runA 不可刪（判據：讀者圖，非感覺）

```
V97_ref.npy   讀者 = 0（全 repo py/sh/md/json 實掃）；但**佢並唔係 p97C 8 片之和**：
              ‖V97_ref‖ = 105.71435001649563，而 03／04 記錄之 hist = 105.8650302892153（差 0.14%）
              ⟹ 兩者不同歸一化，V97_ref 不能替代 hist。
              全店 A 案明示保留（「保留 3 檔」之一）⟹ 本輪刪後已還原，往後刪除須經店主同意。

V97_runA.npy  讀者 = 04（Q3 尾鏈實驗組）。且 acc 已於 12-05 刪除 ⟹ 無「2 分鐘重建」路徑，
              唯一重建 = 全枚舉重跑 56.8 h。它就是「計算結果本體」，非中間態 ⟹ KEEP。
              763 MiB 是全案最抵之保險（比值 ≈ 1:265,000 相對重算成本）。
```

### 7.3 已提取入庫（刪前取證）

```
data/ckpt_witness/dig_w0..w11.jsonl（12 檔，52 KB）
  = 每 worker 逐塊摘要（b/lo/hi/n/paths/norm/sum/nnz），220 塊全集之逐塊指紋庫
  用途：日後任何重跑只需比對此 12 檔，即可證「同碼」而無需保留 9 GiB acc
acc 之 sha256：見 §5 manifest（35 檔）與 RETENTION_DELETED_20261205.txt（全店）
```

### 7.4 能力損失（誠實記）

```
12-05 之後，以下機核**不可再跑**（需重跑 56.8 h 才有 acc）：
  03 C1（12 acc 完整）、03 C5（兩跑逐位）、06 A1（每塊 paths）、06 A2（Σn）、06 A3（三塊 bit）
仍可跑：04（讀 V97_runA）、08（讀 data 小檔）、03 C2/C3/C4 之數據來源（dig ＋ p97C）
判詞不變：上述各閘之 4/4／5/5／4/4 已於 12-03 以真實 acc 跑出並入庫（data/*.log）
重開條件：`scripts/run_r2.sh runA 12`（56.8 h）⟹ 重生 acc ⟹ 全閘復活；或由 /mnt/e 備份還原
```

### 7.5 ★ 全店 A 案之連帶斷源（實測，須上游裁決）

```
現象：本輪（12-05）跑 `scripts/04_q3_tail_compare.py runA` 失敗（EXIT=1），
  完整 stderr 已留證：`data/04_q3_tail_runA.blocked_p97c.log`（698 B）
  FileNotFoundError: /home/wsl/idcm_ckpt/M14/data/e8/p97C_0.npy（scripts/04:129）
成因：全店 A 案把 p97B／p97C／p97D 各 8 片一併刪除，但 RETENTION.md §3.1 原分類為 **KEEP**
      （理由：「M29 docs/00_freeze 引 p97C」、「尾鏈三慣例」）⟹ 執行清單與分類清單不一致
影響（M29 側）：
  04 Q3-A 控制組（E₈ 復現）—— **斷源，不可跑**
  03 C3／C4（與歷史稠密比對）—— 斷源（且 acc 亦已刪，整支 03 本已不可跑）
  仍可跑：04 Q3-B 之數據載入（讀 V97_runA）、08 審計（讀 data 小檔）
判詞：不變 —— 12-03 以真 p97C 跑出之 3/3、4/4 日誌已入庫（data/*.log）
還原路徑：/mnt/e/IDCM Backup/idcm_ckpt/M14/data/e8/p97C_{0..7}.npy（8 × 799,075,328 B）
裁決歸屬：p97C 屬 M14 域 ⟹ 本 M 不擅自還原，已以 register handoff 發還
```

## §8 第三次裁定（2026-12-06）：還原後只刪中間態

> 調律者指示：「已還原資料夾，只刪除 idcm_ckpt m29 的中間態檔案」。

### 8.1 還原完整性（先核後刪）

```
還原內容：/mnt/e/IDCM Backup → M29/data/runA/acc_w0..w11.npy（12 檔）＋ data/tail_ck/（3 檔）
逐檔 sha256 對 docs/07 §5 之 12-04 刪前 manifest：**12/12 MATCH**（w0…w11 全中）
⟹ 還原係位元忠實（非近似），故隨後之刪除屬「刪同一份 byte 的副本」，非刪證據。

還原缺口（實測，須記）：
  runA/ 只有 12 acc ＋ 12 dig ＋ 24 w.out/err；**無 led_w*.json**
  ⟹ scripts/03 仍不可跑：FileNotFoundError /home/wsl/idcm_ckpt/M29/data/runA/led_w0.json
  M14/data/e8 仍只有 mrB；**p79f／p97C 未還原**
  ⟹ scripts/06 跑至 A2 後斷：FileNotFoundError /home/wsl/idcm_ckpt/M14/data/e8/p79_w0.json
  ⟹ scripts/04 仍斷：p97C_0.npy（見 §7.5）
  仍全綠：scripts/08（純讀 repo data 小檔）
```

### 8.2 刪除清單與理由

```
刪 runA/acc_w0..w11.npy   12 檔  8.94 GiB  中間態（worker 累加向量；結果已凝結為 V97_runA.npy）
刪 tail_ck/                3 檔  46.7 MiB  純快取（04 冷啟 921 s 自動重建，見 §6）
保留 V97_runA.npy                763 MiB   **計算結果本體**（04 讀；重建 = 56.8 h）
保留 V97_ref.npy                 763 MiB   店主明示保留之物；且與 hist 非同物（§7.2），無替代副本
保留 runA/dig_w*.jsonl    12 檔  52 KB     220 塊逐塊指紋（另已複本入 repo data/ckpt_witness/）
保留 runA/w*.out|err      24 檔  <10 KB    執行記錄
M29：11 GiB ⟹ 1.5 GiB｜磁碟可用 356 GB
```

### 8.3 能力現況（刪後）

```
不可跑：03（缺 led json ＋ p97C）｜04（缺 p97C）｜06（缺 p79f json，acc 亦已刪）
可跑　：08（A1–A10 ＋ H1–H4 全綠，見 data/08_audit_verify.json）
判詞　：不變 —— 12-03／12-04 以真 acc／真 p97C／真 p79f 跑出之 4/4、3/3、4/4 日誌全部已入庫
恢復條件：由 /mnt/e 還原 M14/data/e8 之 p79f（12 × 2.28 GB）＋ p97C（8 × 763 MB）約 33 GiB，
          並補 led_w*.json（若備份有），即可復活 03／04／06
```

## §9 2026-12-10／12-20 補記（上游還原到位後）

```
12-10 M14 裁定 p97C【① 還原】並執行：M14/data/e8/p97C_0..7.npy 8 檔在位（各 799,075,328 B）
12-20 本 M 補還原 M14/data/e7/e7ckpt2（53 檔 7.1 GiB，sha 抽核 MATCH）
      ＋ 修 scripts/04 ghost path（.json 已隨重構移至 M14/results/e7/e7ckpt2）
      ＋ 04 runA 重跑 3/3 PASS（1170 s，冷啟），判詞與 12-03 逐位相同
備份位置已遷：/mnt/e/IDCM Backup/idcm_ckpt ⟹ /mnt/e/idcm_ckpt（108 GiB）
仍不可跑：00（缺 p79f 27.41 GiB）、03（缺 led_w*.json）、06（缺 acc ＋ p79f）
詳 docs/08_inbound_2026_12_20.md §3–§5
```
