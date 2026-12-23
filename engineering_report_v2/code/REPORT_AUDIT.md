# Claim → Evidence Audit

Every quantitative claim the engineering report makes, and the command or file
that produces it. Claims marked **UNVERIFIED** are not asserted in the report as
results; they appear only as limitations.

Regenerate the whole table with:

```bash
.venv/bin/python code/scripts/audit_dataset.py
.venv/bin/python code/tests/test_nowcast.py
.venv/bin/python -m nowcast.evaluate --full
.venv/bin/python -m nowcast.profile
```

## A. Architecture claims

| Claim | Value | Evidence | Status |
|---|---|---|---|
| ConvLSTM parameter count | 488,451 | `tests/test_nowcast.py::test_parameter_counts` — `count_parameters()` sums the live model | **VERIFIED** |
| PredNet parameter count | 13,208,339 | same test | **VERIFIED** |
| Both models accept `forward(x, pred_frames=n)` | — | `test_unified_forward_signature`; fixes the v1 `TypeError` on ConvLSTM | **VERIFIED** |
| ConvLSTM/PredNet produce gradients | — | `test_gradients_flow` | **VERIFIED** |

## B. Dataset claims

All rows from `scripts/audit_dataset.py` → `outputs/dataset_audit.json`.

| Claim | Value | Status |
|---|---|---|
| Total PNG frames in archive | 7,525 | **VERIFIED** |
| Raw composite frames | 3,808 | **VERIFIED** |
| Segmented frames (train + test) | 3,717 | **VERIFIED** |
| Native image size | 600 × 521 px | **VERIFIED** (`test_dataset_shapes` reads real frames) |
| Raw date range | 2020-09-01 → 2024-09-07 | **VERIFIED** |
| train_seg date range | **2021-01-01 → 2023-12-31** | **VERIFIED** — the v1 report's "Sep 2020 – Dec 2023" is **wrong**; 2020 exists only in raw |
| test_seg date range | 2024-01-01 → 2024-12-07 | **VERIFIED** |
| test_seg = complete year | 342 days × 3 frames, no gaps | **VERIFIED** — it is a clean 342-day block, not "a year" |
| UTC hours present | 12, 15, 18 only | **VERIFIED** — no other hour exists anywhere |
| Corrupt frames | **1** (`prod_2022-09-04T12-00-00.000Z.png`) | **VERIFIED** — the v1 report's "91 omitted due to transmission dropouts" is **wrong**; 91 is the *unsegmented* count, unrelated to corruption |
| Train/eval resolution identical | 256×256 both | **VERIFIED** (`test_train_eval_agree`) — v1 trained at 600×521, evaluated at 256×256 |
| Validation split has no leakage | disjoint, chronological | **VERIFIED** (`test_no_gap_leakage`) |
| 18-hour nocturnal gap is unavoidable | 0 gap-aware windows survive | **VERIFIED** (`test_gap_aware_mode`) — an 8-frame window always spans 3 h, 3 h, 18 h |

## C. Metric claims

| Claim | Value / status | Evidence |
|---|---|---|
| "SSIM" in v1 was actually `1 − MAE` | — | `prednet_project/run_evaluation_local.py:209`; confirmed numerically (MAE 0.097444 → "SSIM" 0.902556) |
| This package computes real SSIM | Wang et al. 2004, windowed | `nowcast/losses.py::ssim_map` |
| Real SSIM ≠ 1 − MAE | ssim=0.902 vs pfi=0.893 on a noisy pair | `test_ssim_is_not_mae` — guards the distinction |
| CSI/POD/FAR on a contingency table | per-channel, threshold 0.1 | `nowcast/metrics.py::contingency`; `test_contingency` |
| Persistence baseline exists | repeat last frame | `nowcast/metrics.py::persistence_forecast`; `test_persistence` |
| Convective-pixel fraction | measured per run, feeds §3.4.2 | `nowcast/metrics.py::convective_fraction` |
| v1 `metrics_report.txt` scope | 12 sequences, not 1,026 frames | `prednet_project/run_evaluation_local.py:198` (`if b_idx >= 3: break`) |
| v1 `evaluate_and_visualize.py` weight loading | never called `load_state_dict` → random weights | direct read of the file |
| v1 Table 1 checkpoint mixing | PredNet matches notebook cell 7; ConvLSTM does not | `report/notebookd6c316c776.ipynb` cell 7 vs Table 1 |

## D. Training claims

| Claim | Status | Evidence |
|---|---|---|
| AMP (FP16) used | **VERIFIED** — real, in `prednet_kaggle.ipynb` cells 7 & 11; reproduced here | `nowcast/train.py` |
| 25× convective weighting | **VERIFIED** — real, same cells; `torch.where(y > 0.05, 25.0, 1.0)` | `nowcast/losses.py::weighted_mse`; `test_weighted_mse` |
| v1 `train.py` did AMP/weighting | **NO** — plain FP32 unweighted MSE, and crashed on ConvLSTM | direct read |
| Random seed set | **ADDED** (v1 set none) | `nowcast/config.py::seed_everything` |
| Validation split exists | **ADDED** (v1 had none) | `nowcast/train.py`, `data.chrono_split` |
| LR decays to 5e-4 | **ADDED** (v1 claimed it, did none except a notebook resume cell) | `nowcast/train.py::lr_at` |
| Best-checkpoint on val loss | **ADDED** | `nowcast/train.py` |

## E. Performance claims (require the GPU run)

| Claim | Status |
|---|---|
| Inference latency (18 ms / 85 ms GPU; 145 ms / 820 ms CPU) | **UNVERIFIED in v1** — no benchmarking code existed. Re-measured by `nowcast/profile.py` → `outputs/profile_results.json`. Not quoted as a result until that runs. |
| VRAM (3.2 / 7.9 GB train; 340 / 480 MB inference) | **UNVERIFIED in v1** — same; replaced by `profile.py`. |
| "AMP reduced 14.8 → 7.9 GB, +42% throughput" | **UNVERIFIED in v1** — no measurement. Replaced by `profile.py`. |
| Table 1 skill metrics | **Provisional** — from the Kaggle notebook, but ConvLSTM row is from a different checkpoint than PredNet. Re-run `nowcast.evaluate` to regenerate a single-run table. |

## F. Product / domain claims

| Claim | Status | Evidence |
|---|---|---|
| Severe Storms RGB = Red WV6.2−WV7.3, Green IR3.9−IR10.8, Blue NIR1.6−VIS0.6 | **VERIFIED** | sibling DGM report `7086_2_rapport_main.pdf` §2.1; the v1 draft's "or IR10.8−IR12.1" for blue is **wrong** |
| Archive contains level-1/NAT data | **NO** — composites only | `audit_dataset.py` structure; no level-1 present |
| RGB derivation was performed in-project | **NO** — composites received ready-made | out of scope; stated as a boundary in the report |
| PredNet uses Lotter's multi-layer loss `Σ λ_l E_l` | **NO** — layer-0 MSE only | `models.py`; documented as a limitation |

## Summary

- **Verified and now reproducible:** all architecture counts, the full dataset
  inventory, the metric definitions, and the training recipe.
- **Corrected:** train/eval resolution, the SSIM mislabel, the evaluation scope,
  the figure post-processing, the missing persistence baseline, the crashing
  training script, the wrong train-split date range, the wrong corruption count,
  the wrong blue RGB channel.
- **Downgraded to limitations:** all latency/VRAM numbers, and the previous
  Table 1 until regenerated from a single run.
