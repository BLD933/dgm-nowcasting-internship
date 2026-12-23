"""Verification metrics.

The single most important correction in this rebuild: the original project
labelled `1.0 - MAE` as "SSIM" and reported it in a column called SSIM. That
quantity is perfectly collinear with MAE and contains no structural term. Real
windowed SSIM is provided here, and `1 - MAE` is kept only under its own name,
PFI (Pixel Fidelity Index).

Also added: a persistence baseline. Without it, "PredNet beats ConvLSTM" says
nothing about whether either model beats predicting the last observed frame and
doing nothing, which is the first question any operational forecaster asks.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import torch

from .losses import ssim_map


@dataclass
class MetricAccumulator:
    """Running mean over batches, per lead time."""
    n_steps: int = 4
    sums: dict[str, list[float]] = field(default_factory=dict)
    counts: list[int] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.sums:
            self.sums = {k: [0.0] * self.n_steps for k in
                         ("mse", "mae", "psnr", "ssim", "pfi", "csi", "pod", "far")}
        if not self.counts:
            self.counts = [0] * self.n_steps

    def update(self, pred: torch.Tensor, target: torch.Tensor, csi_threshold: float = 0.1) -> None:
        """pred/target: [B, n_steps, C, H, W]."""
        for t in range(min(self.n_steps, pred.shape[1])):
            p, y = pred[:, t], target[:, t]
            b = p.shape[0]
            mse = torch.mean((p - y) ** 2).item()
            mae = torch.mean(torch.abs(p - y)).item()
            self.sums["mse"][t] += mse * b
            self.sums["mae"][t] += mae * b
            self.sums["psnr"][t] += 10.0 * torch.log10(torch.tensor(1.0 / (mse + 1e-12))).item() * b
            self.sums["ssim"][t] += ssim_map(p.clamp(0, 1), y).mean().item() * b
            self.sums["pfi"][t] += (1.0 - mae) * b
            csi, pod, far = contingency(p, y, csi_threshold)
            self.sums["csi"][t] += csi * b
            self.sums["pod"][t] += pod * b
            self.sums["far"][t] += far * b
            self.counts[t] += b

    def result(self) -> dict[str, list[float]]:
        return {k: [s / max(c, 1) for s, c in zip(v, self.counts)] for k, v in self.sums.items()}


def contingency(pred: torch.Tensor, target: torch.Tensor, threshold: float = 0.1) -> tuple[float, float, float]:
    """CSI, POD and FAR at one threshold, averaged over the RGB channels.

    Binarising on the channel mean, then counting per channel. The original
    `compute_csi` binarised each channel independently and pooled the counts,
    which lets a channel with no convection inflate the denominator.
    """
    p_bin = (pred.mean(dim=-3) >= threshold)
    y_bin = (target.mean(dim=-3) >= threshold)
    hits = (p_bin & y_bin).sum(dim=(-2, -1)).float()
    misses = (y_bin & ~p_bin).sum(dim=(-2, -1)).float()
    false_alarms = (~y_bin & p_bin).sum(dim=(-2, -1)).float()

    eps = 1e-8
    csi = (hits / (hits + misses + false_alarms + eps)).mean().item()
    pod = (hits / (hits + misses + eps)).mean().item()
    far = (false_alarms / (hits + false_alarms + eps)).mean().item()
    return csi, pod, far


def persistence_forecast(history: torch.Tensor, pred_frames: int) -> torch.Tensor:
    """Repeat the most recent observed frame forward.

    history: [B, T, C, H, W] -> [B, pred_frames, C, H, W].
    The trivial nowcast. Convective systems at 3-hour cadence are not
    perfectly persistent, but at +9h and +12h this is a genuinely hard
    baseline to beat.
    """
    last = history[:, -1:]
    return last.repeat(1, pred_frames, 1, 1, 1)


def convective_fraction(tensor: torch.Tensor, threshold: float = 0.05) -> float:
    """Share of pixels above the convective threshold. Feeds the class-imbalance
    figure in the report's loss section."""
    return (tensor.mean(dim=-3) >= threshold).float().mean().item()
