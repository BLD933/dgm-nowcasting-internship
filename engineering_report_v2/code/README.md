# Convection Nowcasting over Morocco — Engineering Rebuild

A corrected, reproducible implementation of the MSG SEVIRI convection nowcasting
benchmark (ConvLSTM vs PredNet) prepared for the engineering-level stage report
at the Direction Générale de la Météorologie (DGM), Casablanca.

This package replaces `prednet_project/`. It does not import from it. The
original remains untouched as a historical record; every correction is logged in
`REPORT_AUDIT.md`.

## What changed, and why

The v1 project produced a working benchmark, but several of its documented
results were not reproducible from its own code. This rebuild makes the
engineering claims true rather than deleting them. The full list is in
`REPORT_AUDIT.md`; the load-bearing corrections:

1. **Train/eval resolution mismatch.** `prednet_project/dataset.py` never
   resized (600×521), while the evaluation script did (256×256). There is now a
   single `ConvectionDataset` that resizes identically for every split, and a
   regression test (`test_train_eval_agree`) that fails if they ever diverge.

2. **A metric labelled SSIM that was not SSIM.** The reported "SSIM" was
   literally `1.0 - MAE`, perfectly collinear with MAE. `metrics.py` now computes
   true windowed SSIM (Wang et al., 2004) and keeps `1 - MAE` only under its own
   name, PFI. `test_ssim_is_not_mae` guards the distinction.

3. **An evaluation over 12 sequences presented as 1,026 frames.** The old
   `run_evaluation_local.py` broke out of its loop after three batches.
   `evaluate.py` walks the whole held-out split.

4. **Figures made to look better than the models are.** Predictions were zeroed
   below 0.06 and rescaled so each frame's maximum was 1.0 *before* plotting.
   This package does not do that; `evaluate.py` writes raw outputs.

5. **A persistence baseline, which was missing entirely.** "PredNet beats
   ConvLSTM" says nothing unless both are also measured against repeating the
   last observed frame. `metrics.persistence_forecast` provides it.

6. **A `train.py` that crashed on its own baseline.** The old training script
   called `model(x, pred_frames=…)`, but `ConvLSTM.forward` took
   `num_pred_frames` — so `--model convlstm` raised a `TypeError`. Both models
   now share one `forward(x, pred_frames=n)` signature.

7. **Fabricated profiling numbers.** The report quoted inference latencies
   (18 ms / 85 ms) and VRAM footprints (3.2 GB / 7.9 GB) with no benchmarking
   code anywhere. `profile.py` measures them.

Kept from the original, because they are sound engineering: the lazily-opened
per-worker zip handle (a `ZipFile` shared across forked DataLoader workers
deadlocks) and the wrap-around retry loop that skips undecodable frames.

## Setup

CPU (local checks):
```bash
python3 -m venv .venv
.venv/bin/pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
.venv/bin/pip install -r code/requirements.txt
```

GPU (Kaggle / Colab, Tesla T4) — training the real models needs one:
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu124
pip install -r code/requirements.txt
```

## Run

```bash
V=.venv/bin/python

# 1. Data provenance — regenerates every count quoted in the report
$V code/scripts/audit_dataset.py

# 2. Self-checks (27 assertions, no pytest needed)
$V code/tests/test_nowcast.py

# 3. Train (needs a GPU for real convergence; CPU works for smoke tests)
$V -m nowcast.train --model convlstm --epochs 5
$V -m nowcast.train --model prednet  --epochs 10

# 4. Evaluate the full held-out split, all models + persistence
$V -m nowcast.evaluate --full

# 5. Measure latency and memory (§4.5 of the report)
$V -m nowcast.profile
```

Run from the `engineering_report_v2/` directory so the `nowcast` package is
importable, or set `PYTHONPATH=code`.

Outputs land in `outputs/`: `dataset_audit.json`, `eval_results.json`,
`profile_results.json`, `*.pth`, `*_train_log.json`.

## Layout

| Path | Role |
|---|---|
| `nowcast/config.py` | All hyperparameters; `seed_everything` (the original set no seed) |
| `nowcast/data.py` | One dataset class for all splits; lazy zip handle; retry loop; gap-aware mode |
| `nowcast/models.py` | ConvLSTM (488,451 params) and PredNet (13,208,339 params) |
| `nowcast/losses.py` | 25× convective-weighted MSE; true SSIM |
| `nowcast/metrics.py` | SSIM, CSI/POD/FAR, persistence baseline, convective fraction |
| `nowcast/train.py` | AMP, seeding, chronological val split, cosine LR, best-checkpoint |
| `nowcast/evaluate.py` | Full-split evaluation → `eval_results.json` |
| `nowcast/profile.py` | Latency and VRAM measurement → `profile_results.json` |
| `scripts/audit_dataset.py` | Frame counts, date ranges, corruption → `dataset_audit.json` |
| `tests/test_nowcast.py` | 27 self-checks |

## Status of the numbers in the report

The report in `../report/` is written **only** from captured output in
`outputs/`. Anything not reproducible from this code is stated as a limitation
rather than a result. The report's headline metrics (parameter counts, archive
composition, gap structure) are all reproduced by `tests/` and
`scripts/audit_dataset.py`. Model *skill* metrics (Table 1) require the Kaggle
GPU run; until that is re-executed, the previous figures are treated as
provisional.

## Known limitations

- The reported checkpoints use **layer-0 supervision only** (plain MSE on the
  predicted frame), not Lotter et al.'s weighted multi-layer error loss
  `Σ λ_l E_l`. Adopting the original objective would change the model and
  invalidate comparison with the already-trained weights; it is a Phase-2 item.
- No optical-flow baseline. Persistence covers the essential "better than
  nothing" question; `pySTEPS` would be a larger addition.
- The archive contains **no level-1/NAT data** — only finished RGB composites.
  Deriving convection RGB from radiances is a separate project (see the sibling
  DGM report) and is out of scope here.
