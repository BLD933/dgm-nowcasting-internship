"""Latency and memory profiling.

This exists because the previous report quoted inference latencies (18 ms / 85 ms
GPU, 145 ms / 820 ms CPU) and VRAM footprints (3.2 GB / 7.9 GB training, 340 MB
/ 480 MB inference) with no benchmarking code anywhere in the project. Those
numbers are replaced here by measured ones.

Usage
-----
    python3 -m nowcast.profile
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import torch

from .config import (Config, DataConfig, EvalConfig, ModelConfig, TrainConfig,
                     OUTPUT_DIR, resolve_device, seed_everything)
from .losses import weighted_mse
from .models import build_model, count_parameters


def sync(device: str) -> None:
    if device == "cuda":
        torch.cuda.synchronize()


def time_rollout(model, x, device, pred_frames, warmup: int = 3, iters: int = 20) -> float:
    """Median wall-clock ms for one full 4-step autoregressive rollout."""
    with torch.no_grad():
        for _ in range(warmup):
            model(x, pred_frames=pred_frames)
        sync(device)
        timings = []
        for _ in range(iters):
            sync(device)
            t0 = time.perf_counter()
            model(x, pred_frames=pred_frames)
            sync(device)
            timings.append((time.perf_counter() - t0) * 1000.0)
    timings.sort()
    return timings[len(timings) // 2]


def time_training_step(model, x, y, device, amp: bool, weight: float, thr: float,
                       iters: int = 10) -> float:
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    scaler = torch.amp.GradScaler("cuda", enabled=amp)
    timings = []
    for i in range(iters + 2):
        if device == "cuda":
            torch.cuda.reset_peak_memory_stats()
        sync(device)
        t0 = time.perf_counter()
        opt.zero_grad(set_to_none=True)
        with torch.autocast("cuda", dtype=torch.float16, enabled=amp):
            loss = weighted_mse(model(x, pred_frames=y.shape[1]), y, weight, thr)
        if scaler is not None:
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
        else:
            loss.backward()
            opt.step()
        sync(device)
        if i >= 2:
            timings.append((time.perf_counter() - t0) * 1000.0)
    peak = (torch.cuda.max_memory_allocated() / 2**30) if device == "cuda" else None
    timings.sort()
    return timings[len(timings) // 2], peak


def main() -> None:
    ap = argparse.ArgumentParser(description="Measure inference latency and memory")
    ap.add_argument("--device", default="auto", choices=["auto", "cuda", "cpu"])
    ap.add_argument("--batch", type=int, default=1)
    ap.add_argument("--iters", type=int, default=20)
    ap.add_argument("--out", type=Path, default=OUTPUT_DIR)
    args = ap.parse_args()

    seed_everything(0)
    cfg = Config(data=DataConfig(), model=ModelConfig(), train=TrainConfig(), evaluation=EvalConfig())
    pred_frames = cfg.data.pred_len
    rows, devices = [], [d for d in ([resolve_device("cuda")] if torch.cuda.is_available() else []) + ["cpu"]]

    for device in devices:
        x = torch.rand(args.batch, cfg.data.seq_len, cfg.model.in_channels, *cfg.data.image_size, device=device)
        y = torch.rand(args.batch, pred_frames, cfg.model.in_channels, *cfg.data.image_size, device=device)
        for name in ("convlstm", "prednet"):
            model = build_model(name, cfg.model).to(device).eval()
            inference_ms = time_rollout(model, x, device, pred_frames, iters=args.iters)
            del model
            if device == "cuda":
                torch.cuda.empty_cache()
                torch.cuda.reset_peak_memory_stats()
            train_ms, peak = time_training_step(build_model(name, cfg.model).to(device), x, y, device,
                                                amp=(device == "cuda"),
                                                weight=cfg.train.conv_weight, thr=cfg.train.conv_threshold)
            rows.append({
                "device": device, "model": name, "params": count_parameters(build_model(name, cfg.model)),
                "inference_ms": round(inference_ms, 2), "train_step_ms": round(train_ms, 2),
                "train_peak_vram_gb": None if peak is None else round(peak, 2),
                "amp": device == "cuda",
            })
            if device == "cuda":
                torch.cuda.empty_cache()

    print(f"\nbatch={args.batch}  seq={cfg.data.seq_len}  pred={pred_frames}  "
          f"image={cfg.data.image_size}  iters={args.iters}\n")
    print(f"{'device':<8}| {'model':<10}| {'params':>12}| {'inference ms':>14}| {'train step ms':>15}| {'peak VRAM GB':>13}")
    print("-" * 82)
    for r in rows:
        vram = "n/a" if r["train_peak_vram_gb"] is None else f"{r['train_peak_vram_gb']:.2f}"
        print(f"{r['device']:<8}| {r['model']:<10}| {r['params']:>12,}| "
              f"{r['inference_ms']:>14.2f}| {r['train_step_ms']:>15.2f}| {vram:>13}")

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "profile_results.json").write_text(json.dumps(rows, indent=2))
    print(f"\nwrote {args.out / 'profile_results.json'}")


if __name__ == "__main__":
    main()
