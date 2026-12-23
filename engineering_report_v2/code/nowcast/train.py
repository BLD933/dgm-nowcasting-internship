"""Training entry point.

Kept from the original: AMP (FP16 autocast + GradScaler) and the 25x convective
weighting. Both are real — they were implemented in `prednet_kaggle.ipynb`
cells 7 and 11, not invented.

Added, because the original had none of it and the report implied it did:
seeding, a chronological validation split, a cosine learning-rate floor, and
best-checkpoint selection on validation loss.

Usage
-----
    python3 -m nowcast.train --model convlstm --epochs 5
    python3 -m nowcast.train --model prednet  --epochs 10
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import torch
import torch.nn.functional as F

from .config import (Config, DataConfig, EvalConfig, ModelConfig, TrainConfig,
                     OUTPUT_DIR, resolve_device, seed_everything)
from .data import build_loaders
from .losses import weighted_mse
from .metrics import convective_fraction
from .models import build_model, count_parameters


def make_scaler(enabled: bool):
    return torch.amp.GradScaler("cuda", enabled=enabled) if enabled else None


def lr_at(step: int, total: int, peak: float, floor: float) -> float:
    """Cosine decay from `peak` down to `floor` — the schedule the report
    described as "decay to 5e-4" but which no script actually performed."""
    if total <= 0:
        return peak
    import math
    t = min(step / total, 1.0)
    return floor + 0.5 * (peak - floor) * (1 + math.cos(math.pi * t))


@torch.no_grad()
def validation_loss(model, loader, device, amp: bool, weight: float, threshold: float) -> float:
    model.eval()
    total, batches = 0.0, 0
    for x, y in loader:
        x, y = x.to(device, non_blocking=True), y.to(device, non_blocking=True)
        with torch.autocast("cuda", dtype=torch.float16, enabled=amp):
            pred = model(x, pred_frames=y.shape[1])
            loss = weighted_mse(pred, y, weight, threshold)
        total += loss.item()
        batches += 1
    return total / max(batches, 1)


def train_one(cfg: Config, model_name: str, out_dir: Path) -> dict:
    device = resolve_device(cfg.train.device)
    seed_everything(cfg.train.seed)
    torch.backends.cudnn.benchmark = not torch.backends.cudnn.deterministic

    train_loader, val_loader = build_loaders(cfg.data, cfg.data.val_fraction)
    model = build_model(model_name, cfg.model).to(device)
    n_params = count_parameters(model)
    print(f"device={device}  model={model_name}  params={n_params:,}")
    print(f"train windows={len(train_loader.dataset)}  batches={len(train_loader)}"
          f"  val windows={len(val_loader.dataset) if val_loader else 0}")

    opt = torch.optim.Adam(model.parameters(), lr=cfg.train.lr,
                           weight_decay=cfg.train.weight_decay)
    amp = cfg.train.amp and device == "cuda"
    scaler = make_scaler(amp)
    total_steps = cfg.train.epochs * len(train_loader)

    out_dir.mkdir(parents=True, exist_ok=True)
    ckpt_path = out_dir / f"{model_name}.pth"
    history, best_val, step = [], float("inf"), 0

    conv_frac = None
    for x, y in train_loader:
        conv_frac = convective_fraction(y)
        break

    for epoch in range(cfg.train.epochs):
        model.train()
        t0, running, nbatch = time.time(), 0.0, 0
        for x, y in train_loader:
            for group in opt.param_groups:
                group["lr"] = lr_at(step, total_steps, cfg.train.lr, cfg.train.lr_min)
            x = x.to(device, non_blocking=True)
            y = y.to(device, non_blocking=True)
            opt.zero_grad(set_to_none=True)
            with torch.autocast("cuda", dtype=torch.float16, enabled=amp):
                pred = model(x, pred_frames=y.shape[1])
                loss = weighted_mse(pred, y, cfg.train.conv_weight, cfg.train.conv_threshold)
            if scaler is not None:
                scaler.scale(loss).backward()
                scaler.unscale_(opt)
                torch.nn.utils.clip_grad_norm_(model.parameters(), cfg.train.grad_clip)
                scaler.step(opt)
                scaler.update()
            else:
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), cfg.train.grad_clip)
                opt.step()
            running += loss.item()
            nbatch += 1
            step += 1

        train_loss = running / max(nbatch, 1)
        val_loss = validation_loss(model, val_loader, device, amp,
                                   cfg.train.conv_weight, cfg.train.conv_threshold) if val_loader else float("nan")
        history.append({"epoch": epoch + 1, "train_loss": train_loss, "val_loss": val_loss,
                        "seconds": round(time.time() - t0, 1)})
        print(f"epoch {epoch + 1}/{cfg.train.epochs}  train={train_loss:.6f}  "
              f"val={val_loss:.6f}  ({time.time() - t0:.1f}s)")

        if val_loss == val_loss and val_loss < best_val:  # NaN-safe
            best_val = val_loss
            torch.save(model.state_dict(), ckpt_path)
            print(f"  -> saved {ckpt_path.name} (val {best_val:.6f})")

    if not ckpt_path.exists():
        torch.save(model.state_dict(), ckpt_path)
        print(f"  -> no validation split; saved final weights to {ckpt_path.name}")

    summary = {
        "model": model_name, "params": n_params, "device": device, "amp": amp,
        "seed": cfg.train.seed, "convective_fraction_train": conv_frac,
        "train_windows": len(train_loader.dataset),
        "val_windows": len(val_loader.dataset) if val_loader else 0,
        "best_val_loss": None if best_val == float("inf") else best_val,
        "checkpoint": str(ckpt_path), "history": history,
    }
    (out_dir / f"{model_name}_train_log.json").write_text(json.dumps(summary, indent=2))
    return summary


def main() -> None:
    ap = argparse.ArgumentParser(description="Train a convection nowcast model")
    ap.add_argument("--model", choices=["convlstm", "prednet"], required=True)
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--val-fraction", type=float, default=0.1)
    ap.add_argument("--device", default="auto", choices=["auto", "cuda", "cpu"])
    ap.add_argument("--no-amp", action="store_true")
    ap.add_argument("--archive", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=OUTPUT_DIR)
    args = ap.parse_args()

    cfg = Config(
        data=DataConfig(archive=args.archive or DataConfig().archive, val_fraction=args.val_fraction,
                        batch_size=args.batch),
        model=ModelConfig(),
        train=TrainConfig(epochs=args.epochs, lr=args.lr, seed=args.seed,
                          device=args.device, amp=not args.no_amp),
        evaluation=EvalConfig(),
    )
    train_one(cfg, args.model, args.out)


if __name__ == "__main__":
    main()
