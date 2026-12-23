# Deep Learning for Convection Nowcasting over Morocco from MSG SEVIRI Imagery

Engineering internship project at the **Direction Générale de la Météorologie (DGM / MarocMétéo)**, Casablanca — **July 15 – August 15, 2026**.

**Author:** Mohammed Bouloud — EHTP, Department of Geographic Information Sciences (SIG).

## Overview

A nowcasting pipeline for convective clouds over Morocco using four years (2021–2024) of MSG SEVIRI geostationary RGB imagery. Two spatiotemporal models are implemented and benchmarked:

- **ConvLSTM** (~488k parameters) — fast baseline.
- **PredNet** (~13.2M parameters) — deep prediction network with top-down/bottom-up connections.

Key engineering choices: mixed-precision (AMP FP16) training, weighted loss for convective pixels, four-step rollout evaluation, and an operational deployment profile on a single NVIDIA Tesla T4.

## Headline results

| Item | Result |
|---|---|
| Inference latency (4-step rollout, T4) | **18 ms** ConvLSTM, **85 ms** PredNet |
| Peak VRAM with AMP (batch 8) | 7.9 GB (down from 14.8 GB, +42% throughput) |
| Forecast skill (t+1) | PredNet **CSI 0.0554 vs 0.0420** ConvLSTM (**+31.8%**) |
| Persistence baseline (t+1 MSE) | 0.0068 (vs ConvLSTM 0.0155) |
| Held-out evaluation set | 1,026 frames from 2024 |

Full methodology, ablations and deployment blueprint: `engineering_report_v2/engineering_internship_report_v2.pdf`.

## Repository layout

```
engineering_report_v2/   final report (PDF/MD/HTML), figures, code/, Kaggle profiling notebooks
engineering_report/      first report draft
prednet_project/         training / evaluation notebooks, scripts and model definitions
presentation/            defense slides
defense-visual/          slide deck assets
report/                  results report
notes/                   working notes
```

## Data & weights

The RGB sequence dataset (`dataset_RGB_convection_3h_2021_2024`) and model checkpoints (`*.pth`) are **not** included in this repository (see `.gitignore`). They are available from the DGM archive / not redistributable.

## Running the code

See `engineering_report_v2/code/README.md` for environment setup, dataset layout and commands for training, evaluation and profiling.
