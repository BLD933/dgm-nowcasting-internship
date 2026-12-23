# Satellite Convection Prediction — AI Agent Task

## Project Overview

Predict satellite images of atmospheric convection over Morocco using deep learning video prediction models. This is a pre-training phase; fine-tuning on 30-min data comes later.

## Dataset

**File:** `dataset_RGB_convection_3h_2021_2024.zip` (1.5 GB)

### Contents
| Split | Count | Details |
|---|---|---|
| Raw RGB | 3,808 | 600×521 PNG, 3 channels |
| Segmented (train) | 2,691 | Same dimensions |
| Segmented (test) | 1,026 | Same dimensions |

- **Time range:** Sep 2020 – Sep 2024
- **Frequency:** 3 images per day at 12:00, 15:00, 18:00 UTC
- **File naming:** `prod_YYYY-MM-DDThh-00-00.000Z.png`

### Directory structure
```
dataset_RGB_convection_3h_2021_2024.zip
├── dataset_3h_raw_RGB_convection/
│   └── prod_2020-09-01T12-00-00.000Z.png  (3808 files)
└── dataset_segmented/
    ├── train_seg/  (2691 files)
    └── test_seg/   (1026 files)
```

## Task

Implement and train **PredNet** (Lotter et al. 2016) for video frame prediction.

### Model architecture
PredNet is a predictive coding network:
- **4 layers** with ConvLSTM recurrent units
- Each layer: receives input → predicts next frame → computes error → passes error up
- Top-down: representation (R) units updated from top layer to bottom
- Bottom-up: predictions (Ahat), errors (E = [ReLU(Ahat−A), ReLU(A−Ahat)]), and pooled targets (A) for next layer
- Layer config: stack_sizes=(3, 16, 32, 64), R_sizes=(48, 96, 192, 384)

### Baseline (must beat)
**ConvLSTM** — 2-layer convolutional LSTM with 64 hidden channels.

### Training setup
- **Platform:** Google Colab (GPU runtime)
- **Input:** sequences of 4 frames, predict next 1 frame
- **Loss:** MSE
- **Optimizer:** Adam, lr=1e-3
- **Images:** 600×521, pad to multiple of 16 (for 4 pooling layers)

### Sequence sampling
Sliding window over time-ordered images:
- Input: frames [t, t+1, t+2, t+3]
- Target: frame [t+4]
- Step: 1 (consecutive windows overlap)

## Evaluation
- Compare PredNet MSE vs ConvLSTM MSE on test set
- Visualize predictions (side-by-side with ground truth)
- Test multi-step prediction (input 4, predict next 4)

## Files to generate

1. **`prednet_model.py`** — PredNet PyTorch implementation
2. **`convlstm_model.py`** — ConvLSTM baseline
3. **`dataset.py`** — Dataset loader from zip
4. **Colab notebook** — everything in one runnable notebook

## Papers to read
- **PredNet:** arXiv:1605.08104 — "Deep Predictive Coding Networks for Video Prediction and Unsupervised Learning" (Lotter et al. 2016)
- **ConvLSTM:** arXiv:1506.04214 — "Convolutional LSTM Network: A Machine Learning Approach for Precipitation Nowcasting"
