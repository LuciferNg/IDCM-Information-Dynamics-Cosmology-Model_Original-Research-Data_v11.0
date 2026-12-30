# M56 · 基準漂移（v1 帳 → 2026-12-31 現況）—— 生成表

> 由 `scripts/19_outbound_scan.py` 生成（CLI-only 讀 register）。
> **判**：v1 之 226 係 2026-12-15 快照；現況已變 ⟹ 引用「真缺口 145」必帶時點。

## §1 總量

```text
v10 rows 533 → 539（+6）｜total=539  closed=228  merged=1  open=74  partial=159  registered=70  retracted=7
v11 pid  56  → 62｜total=62  closed=31  merged=1  open=2  partial=28
本帳 226 現況：{'open': 71, 'partial': 144, 'closed': 11}
```

## §2 新增 open/partial（唔在 226）= 18

| pid | state | verdict |
|:--|:--|:--|
| `O121/recurrence` | open | - |
| `O144/P4` | open | - |
| `O172` | partial | partial |
| `O261` | partial | partial |
| `O263` | partial | partial |
| `O264` | partial | partial |
| `O265` | partial | partial |
| `O267` | partial | partial |
| `O74` | partial | partial |
| `O79` | partial | partial |
| `O82` | partial | partial |
| `O89` | open | falsified |
| `O91` | partial | partial |
| `P16` | partial | partial |
| `P17` | partial | partial |
| `P18` | partial | partial |
| `P19` | partial | partial |
| `P20` | partial | partial |

> 以上 18 項**未分類**（置信 低）⟹ 入 v2 重取；本輪唔靜靜收入 v1。

## §3 registered-with-verdict（規則盲點）= 24

| pid | verdict |
|:--|:--|
| `O222/G2a` | negative |
| `O222/G2b` | closed |
| `O222/K2` | closed |
| `O222/K4` | closed |
| `O222/K5add` | closed |
| `O222/K7` | closed |
| `O222/M1` | negative |
| `O222/M2` | closed |
| `O222/M3` | closed |
| `O222/M4` | closed |
| `O222/M5` | negative |
| `O222/M6` | closed |
| `O222/M7` | closed |
| `O222/N1` | closed |
| `O222/N2` | closed |
| `O222/N2c` | negative |
| `O222/Q5a` | closed |
| `O222/Q5b` | closed |
| `O237/EP` | closed |
| `O242/Q1` | closed |
| `O242/Q2` | closed |
| `O242/Q3` | closed |
| `O242/Q4` | closed |
| `O260` | negative |

> v1 收項規則 = `state ∈ {open, partial}`（v10 533 行）⟹ `registered` 而已出 verdict 者一律漏收。
> 主 pid 只有 1 個：**O260**（owner P16，verdict=negative）—— 即 G10 之 worker。其餘 23 個係 O222/O237/O260 之子項。

## §4 效應

```text
① v1 之 226 中 11 項已 closed（現況 open 71／partial 144）
② 現況 v10 open+partial = 233（= 215 + 18）⟹ 若重建 v2，基數 +18
③ 若同時修盲點（registered 但有 verdict）⟹ 再 +24（共 257）
④ G9/G10 之判詞唔受漂移影響（兩者都係 v10 既有 pid：O243／O260）
```
