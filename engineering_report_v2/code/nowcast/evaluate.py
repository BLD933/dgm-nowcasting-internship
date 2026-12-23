"""Evaluation on the held-out split.

Three corrections against the original evaluation:

  1. It ran over the whole split. `run_evaluation_local.py:198` breaks after
     three batches, so `metrics_report.txt` describes 12 sequences, not 1,026
     frames.
  2. It loads real weights. `evaluate_and_visualize.py` builds the models and
     calls `.eval()` but never `load_state_dict`, so its SSIM output came from
     randomly initialised networks.
  3. It reports real windowed SSIM, not `1.0 - MAE`, and it includes the
     persistence baseline.

Usage
-----
    python3 -m nowcast.evaluate --full
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch

from .config import (Config, DataConfig, EvalConfig, ModelConfig, TrainConfig,
                     OUTPUT_DIR, resolve_device, seed_everything)
from .data import build_eval_loader
from .metrics import MetricAccumulator, persistence_forecast
from .models import build_model, count_parameters

LEAD_LABELS = ["t+1 (+3h)", "t+2 (+6h)", "t+3 (+9h)", "t+4 (+12h)"]


@torch.no_grad()
def evaluate_model(name, weights, loader, device, cfg, pred_frames):
    if name == "persistence":
        acc = MetricAccumulator(n_steps=pred_frames)
        for x, y in loader:
            acc.update(persistence_forecast(x.to(device), pred_frames), y.to(device),
                       cfg.evaluation.csi_threshold)
        return acc.result(), 0

    model = build_model(name, cfg.model)
    if weights and Path(weights).exists():
        model.load_state_dict(torch.load(weights, map_location="cpu"))
    elif weights:
        raise FileNotFoundError(f"checkpoint not found for {name}: {weights}")
    else:
        raise ValueError(f"{name} evaluated without weights; pass --weights or --skip")
    model = model.to(device).eval()

    acc = MetricAccumulator(n_steps=pred_frames)
    for x, y in loader:
        x, y = x.to(device), y.to(device)
        acc.update(model(x, pred_frames=pred_frames), y, cfg.evaluation.csi_threshold)
    return acc.result(), count_parameters(model)


def render_table(results: dict[str, dict]) -> str:
    metric_dir = {"mse": "MSE (v)", "mae": "MAE (v)", "psnr": "PSNR dB (^)",
                  "ssim": "SSIM (^)", "pfi": "PFI 1-MAE (^)", "csi": "CSI@0.1 (^)",
                  "pod": "POD (^)", "far": "FAR (v)"}
    lines = ["", "=" * 96,
             f"{'Metric':<16}| {'Model':<12}| " + " | ".join(f"{l:<12}" for l in LEAD_LABELS),
             "-" * 96]
    for key, label in metric_dir.items():
        for name, res in results.items():
            vals = " | ".join(f"{v:12.6f}" for v in res[key])
            lines.append(f"{label:<16}| {name:<12}| {vals}")
        lines.append("-" * 96)
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="Evaluate nowcast models on the held-out split")
    ap.add_argument("--models", nargs="+", default=["convlstm", "prednet", "persistence"])
    ap.add_argument("--weights-dir", type=Path, default=OUTPUT_DIR)
    ap.add_argument("--archive", type=Path, default=None)
    ap.add_argument("--split", default="test_seg", choices=["raw", "train_seg", "test_seg"])
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--max-batches", type=int, default=None,
                    help="debug only; omit for the full split")
    ap.add_argument("--device", default="auto", choices=["auto", "cuda", "cpu"])
    ap.add_argument("--out", type=Path, default=OUTPUT_DIR)
    args = ap.parse_args()

    seed_everything(0)
    device = resolve_device(args.device)
    cfg = Config(
        data=DataConfig(archive=args.archive or DataConfig().archive, split=args.split,
                        batch_size=args.batch),
        model=ModelConfig(), train=TrainConfig(), evaluation=EvalConfig(),
    )
    raw_loader = build_eval_loader(cfg.data)
    total_seqs = len(raw_loader.dataset)
    if args.max_batches:
        loader = [b for i, b in enumerate(raw_loader) if i < args.max_batches]
    else:
        loader = raw_loader

    print(f"device={device}  split={args.split}  sequences={total_seqs}"
          f"  batches={len(loader)}{'  (TRUNCATED)' if args.max_batches else '  (full split)'}")

    results, params = {}, {}
    for name in args.models:
        weights = None if name == "persistence" else args.weights_dir / f"{name}.pth"
        res, n = evaluate_model(name, weights, loader, device, cfg, cfg.data.pred_len)
        results[name], params[name] = res, n
        print(f"  evaluated {name}")

    print(render_table(results))
    args.out.mkdir(parents=True, exist_ok=True)
    payload = {"split": args.split, "sequences": total_seqs, "device": device,
               "params": params, "lead_labels": LEAD_LABELS, "results": results}
    (args.out / "eval_results.json").write_text(json.dumps(payload, indent=2))
    print(f"\nwrote {args.out / 'eval_results.json'}")


if __name__ == "__main__":
    main()
