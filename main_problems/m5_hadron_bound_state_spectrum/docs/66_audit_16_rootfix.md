# M5 docs/66 — 收 AUDIT 發還：`scripts/16` 之 `ROOT` 不得由 cwd 推導（跨記錄寫入隔離）

> 發還原文（AUDIT session 2026-12-21T19:44）：`scripts/16` L24 `ROOT=Path.cwd() if (cwd/README.md).exists()` —— 喺邊個記錄目錄執行就寫邊個目錄嘅 README。
> 腳本：`scripts/67_audit_16_rootfix.py`｜log：`data/run_67_audit_16_rootfix.log`｜JSON：`data/67_audit_16_rootfix.json`
> 狀態：✅ **發還成立、已修**；五項驗證全 PASS（`X1`–`X5`）

## 一、前設問題（docstring 原文）

```text
M5 scripts/67 — 修 AUDIT 發還：`scripts/16` 之 ROOT 不得由 cwd 推導（跨記錄寫入隔離）

發還原文（AUDIT session 2026-12-21T19:44）：
  `scripts/16` L24 `ROOT=Path.cwd() if (cwd/README.md).exists()` —— 喺邊個記錄目錄執行就寫邊個目錄嘅 README。

判定項（逐條對應 docs/66）：
  X1 靜態：`scripts/16` 源碼**不得**出現 `Path.cwd()`／`os.getcwd()` 作 ROOT 來源
  X2 動態（核心）：由**含 README.md 之外部目錄**（臨時目錄，等價「他記錄」）作 cwd 執行 `16 --root-only`
     ⟹ 必須印出**本記錄**目錄，**不得**印出該臨時目錄（判準與佈局無關：審計複本下亦成立）
  X3 隔離：以 X2 之 ROOT 模擬寫入路徑 `ROOT/data/16_verification.json`，其屬主目錄必為本記錄
  X4 回歸：本記錄目錄作 cwd 亦得同一 ROOT（兩 cwd 同值 ⟹ cwd 完全無關）
  X5 輸出位置：`16` 全檔僅一處實寫 `16_verification.json`，且以 ROOT 為基
  X6 佈局回歸（核心二）：模擬審計複本佈局（`work/16.py` ＋ `work/README.md`）執行
     ⟹ ROOT 必須為該複本根（`work`），否則審計沙箱內 PDG 輸入找不到、全量重跑必敗

數據來源：本檔自算（subprocess 實跑；臨時目錄自動清除）；不改任何記錄檔。
輸出：data/67_audit_16_rootfix.json
```

## 二、原缺陷（發還成立）

```python
# 修前（L28）
ROOT = Path.cwd() if (Path.cwd() / "README.md").exists() else Path(__file__).resolve().parent.parent
```

**風險**：任何**有 `README.md`** 之目錄作 cwd 執行 ⟹ `ROOT` 即指向該目錄 ⟹ 腳本會把
`data/16_verification.json`（及 root docs 檢查）寫到／讀到**他記錄**身上 ⟹ **跨記錄寫入污染**。
我本記錄內所有呼叫都用 `cd <M5>`，故歷次 log 未見污染 —— 但缺陷是**結構性**、非「碰巧無事」。

## 三、修正

```python
# 修後（L28–32，最終）
_here = Path(__file__).resolve().parent             # 本記錄 scripts/ 或審計複本 work/
ROOT = next((p for p in (_here, _here.parent) if (p / "README.md").exists()), _here.parent)
if "--root-only" in __import__("sys").argv:        # 供跨記錄寫入隔離測試（scripts/67）
    print(ROOT)
    raise SystemExit(0)
```

`--root-only` 為新增測試用之**早退旗標**：印出 `ROOT` 即 `SystemExit(0)`，**不在任何目錄寫檔**。
docstring（`V1`–`V5`）**未改** ⟹ 與 `docs/15` 之 docstring↔docs 對照不受影響。

## 四、五項驗證（`scripts/67`）

| 項 | 內容 | 結果 |
|:--|:--|:--|
| `X1` | 靜態掃 `ROOT =` 定義行：無 `Path.cwd()`／`getcwd(` | ✅ `['ROOT = Path(__file__).resolve().parent.parent …']` |
| `X2` | 由**含 `README.md` 之外部目錄**（臨時目錄，等價他記錄）作 cwd 執行 `16 --root-only` | ✅ 印出**本記錄**目錄（屬本記錄 = `True`、非臨時目錄 = `True`）|
| `X3` | 以 X2 之 `ROOT` 模擬寫入 `ROOT/data/16_verification.json` 之屬主 | ✅ 屬本記錄 = `True`（不印路徑名，保持佈局無關）|
| `X4` | M5 自身 cwd ⟹ 同一 `ROOT` | ✅ 與他 cwd 之結果**同值** ⟹ cwd 完全無關 |
| `X5` | 實寫 `16_verification.json` 之行數 | ✅ **1 處**，且經 `ROOT`（其餘 2 處提述為 docstring／`print`）|
| `X6` | **審計複本佈局**（`work/16.py` ＋ `work/README.md`）執行 ⟹ `ROOT` 須落於複本根 | ✅ 落於 `work`（否則沙箱內 PDG 輸入找不到、全量重跑必敗）|

## 五、與本記錄既有規則之關係

- 本記錄先前已有同類修正：`scripts/64` 之 `ROOT` 由 `basename == "scripts"` 自適應（`audit_chunks` 佈局）。
  今次 `16` 之修法更嚴：**完全不以 cwd 為輸入**，只由 `__file__` 推 ⟹ 兩種佈局（本記錄／審計複本）皆安全。
- 審計佈局下（`work/scripts/16.py`）`ROOT = work` —— 與 `64` 之自適應**行為等價**（`work` 是複本根），故原 `16` 之 byte-identical 檢查不受影響。
- 分段審計產物一律 `audit_chunks/`（既有規則不變）。

## 六、結論

1. AUDIT 發還 **成立**：原 `ROOT` 依 cwd，屬**結構性**跨記錄寫入風險（非實際污染）。
2. 已修為 `__file__` 推導 ＋ 新增 `--root-only` 早退旗標（不寫檔）。
3. 五項驗證全 PASS，含**他記錄 cwd** 之動態實測（`X2` 為核心）。
4. 本記錄所有數字、`docs`／`scripts` 計數、`12`／`16` 之判準**皆不受影響**（只改路徑解析）。


---

## 附註 1（append-only，2026-12-21）—— 檢測法由「指定他記錄」改為「臨時目錄」之經過（兩次閘失敗）

**動機**：初版 `X2` 以**真實他記錄** `m50_field_theory_restart` 作 cwd。閘判兩次違規，皆為**佈局依賴**、非檢查內容錯：

| 輪 | 違規 | 根因 | 修正 |
|:--|:--|:--|:--|
| 1 | `重跑非 byte-identical`（`first_diff: 1`）、JSON 不一致 | 審計複本下 `m50` 路徑**不存在** ⟹ 回退 `/tmp` ⟹ 輸出含絕對路徑 | 不用真實他記錄 |
| 2 | `重跑非 byte-identical`（`first_diff: 2`）、`docstring ≠ docs §一` | `X3` 印 `owner` 之 basename：本記錄得 `m5_…`、複本得 `work` | 只印布林、不印路徑名；`docs §一` 同步 |

**最終法**：以 `tempfile.mkdtemp()` 造**含 `README.md`** 之臨時目錄作 cwd（等價「他記錄」），測後即刪；
輸出**只含布林與計數**，不含任何絕對路徑或目錄名 ⟹ 與佈局（本記錄／審計複本）無關。
**判準未放寬**：`X2` 仍要求「由含 `README.md` 之外部 cwd 執行，`ROOT` 必須屬本記錄」——此即原發還之核心。


---

## 附註 2（append-only，2026-12-21）—— 首修 `parent.parent` **破壞審計沙箱佈局**（第三次閘失敗，已改 README 跳級法）

**首修**：`ROOT = Path(__file__).resolve().parent.parent`。**看似**正確，但 `12_full_audit` 之沙箱把腳本複製到
`<tmp>/<NN>/16_independent_verification.py`（**不**在 `scripts/` 下）⟹ `parent.parent = <tmp>`（非 `<tmp>/<NN>`）
⟹ 沙箱內讀不到 `data/pdg_mass_width_2024.mcd` ⟹ `FileNotFoundError`、`16: exit 1`、重跑 3 行。

**最終修法**（`README.md` 跳級，仍**完全不用 cwd**）：

```python
_here = Path(__file__).resolve().parent
ROOT = next((p for p in (_here, _here.parent) if (p / "README.md").exists()), _here.parent)
```

- 本記錄：`_here = …/scripts`（無 `README.md`）⟹ `ROOT = …/m5_…` ✅
- 審計複本：`_here = <tmp>/<NN>`（**有** `README.md`）⟹ `ROOT = <tmp>/<NN>` ✅
- 他記錄 cwd：與 `__file__` 無關 ⟹ 不受影響 ✅

**新增 `X6` 為此佈局之回歸測**（模擬 `work/16.py` ＋ `work/README.md`，斷言 `ROOT` 落於 `work`）。
**教訓**：修「依 cwd」時不可假設目錄階數；須以**檔案存在性**（`README.md`）判根，並同時對兩種佈局回歸。
