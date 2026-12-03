# M31 docs/09 — `E_6 = −546.319…` 最終清單（S23；三路併集）

> 併集 10 行：defect 1｜labeled 5｜artifact 4
> artifact = 歷史執行紀錄（.json／.log，不可改）；labeled = 同檔 ±6 行內有更正／作廢／標度錯記述。

## defect（1 行）

- `main_problems/m14_uds_assignment/scripts/l3_doc_crosscheck.py:254` — {"doc": "docs/51_precise_vertex_e6.md", "key": "pv_E6", "label": "E_6 = −546.319250994",

## labeled（5 行）

- `main_problems/m14_uds_assignment/01_problem_record.md:137` — | 38 | `docs/51`＋GPU 7 模態 kernel | **E_6 閉合** | 7 模通道 `V^{5→7}`／`V^{7→5}` 建立；kernel 單態 40/40（6e−8）；`E_6 = −546.319250994`、7 模貢獻 `−1.2650777`（0.232%）；比
- `main_problems/m14_uds_assignment/README.md:524` — > - **結果（n=1）**：`E_6 = −546.319250994`（5 模截斷為 `−545.054173272`）⟹ **7 模貢獻 = −1.2650777（0.232%）**。
- `main_problems/m14_uds_assignment/docs/51_precise_vertex_e6.md:67` — E_6      −545.054173272       **−546.319250994**
- `main_problems/m14_uds_assignment/docs/52_e7_full_cpu_chain.md:4` — > **★ 本文附帶一項更正**：`docs/51` 之 `E_6 = −546.319250994` 建於 GPU `V^{7→5}` 通道，該通道有標度錯；
- `main_problems/m14_uds_assignment/docs/52_e7_full_cpu_chain.md:90` — `docs/51` 之 `E_6 = −546.319250994` 來自 GPU `V^{7→5}` 通道。全 CPU 重建後分解：

## artifact（4 行）

- `main_problems/m14_uds_assignment/data/l2_independent_verify.json:434` — "X92 E_6（7 模態）= −546.319250994": {
- `main_problems/m14_uds_assignment/data/l2_independent_verify.json:436` — "detail": "-546.319250994"
- `main_problems/m14_uds_assignment/data/l3_doc_crosscheck.json:550` — "C.51_precise_vertex_.E_6 = −546.319250994": {
- `main_problems/m14_uds_assignment/data/run_l3_doc_crosscheck.log:146` — [PASS] C.51_precise_vertex_.E_6 = −546.319250994  |  L2 -546.319 ↔ 文檔 546.319（rel 1.4e-13）
