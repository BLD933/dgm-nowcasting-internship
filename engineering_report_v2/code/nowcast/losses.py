"""Loss functions.

The 25x convective weighting is a faithful extraction of the inline
`torch.where(y > 0.05, 25.0, 1.0)` from `prednet_kaggle.ipynb` cells 7 and 11.
The SSIM loss is new: the original project called a quantity named "SSIM" that
was literally `1.0 - MAE`, so it could not be cited against Wang et al. (2004).
"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


def weighted_mse(
    pred: torch.Tensor,
    target: torch.Tensor,
    weight: float = 25.0,
    threshold: float = 0.05,
) -> torch.Tensor:
    """Per-pixel MSE with a flat penalty on convective pixels.

    Convective cores occupy ~1.16% of the domain on average, so unweighted MSE
    lets background dominate the gradient and the model drifts toward predicting
    an all-clear scene. `weight` restores gradient share to the storm pixels.
    """
    w = torch.where(target > threshold, weight, 1.0)
    return torch.mean(w * (pred - target) ** 2)


def _gaussian_window(window_size: int, sigma: float, channels: int, device, dtype) -> torch.Tensor:
    coords = torch.arange(window_size, dtype=dtype, device=device) - (window_size - 1) / 2.0
    g = torch.exp(-(coords**2) / (2 * sigma**2))
    g = (g / g.sum()).unsqueeze(0)
    kernel_2d = (g.t() @ g).expand(channels, 1, window_size, window_size)
    return kernel_2d.contiguous()


def ssim_map(pred: torch.Tensor, target: torch.Tensor, window_size: int = 7, sigma: float = 1.5):
    """True windowed SSIM (Wang et al., 2004), returned per pixel.

    Structural similarity in [0, 1]: local luminance, local contrast and local
    structure, all on a Gaussian window. This is what the original code's
    "SSIM" column was not.
    """
    channels = pred.shape[-3]
    window = _gaussian_window(window_size, sigma, channels, pred.device, pred.dtype)
    pad = window_size // 2

    mu_x = F.conv2d(pred, window, padding=pad, groups=channels)
    mu_y = F.conv2d(target, window, padding=pad, groups=channels)
    mu_x2, mu_y2, mu_xy = mu_x**2, mu_y**2, mu_x * mu_y

    sigma_x = F.conv2d(pred * pred, window, padding=pad, groups=channels) - mu_x2
    sigma_y = F.conv2d(target * target, window, padding=pad, groups=channels) - mu_y2
    sigma_xy = F.conv2d(pred * target, window, padding=pad, groups=channels) - mu_xy

    c1, c2 = 0.01**2, 0.03**2
    numerator = (2 * mu_xy + c1) * (2 * sigma_xy + c2)
    denominator = (mu_x2 + mu_y2 + c1) * (sigma_x + sigma_y + c2)
    return numerator / denominator


class SSIMLoss(nn.Module):
    def __init__(self, window_size: int = 7, sigma: float = 1.5):
        super().__init__()
        self.window_size = window_size
        self.sigma = sigma

    def forward(self, pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
        return 1.0 - ssim_map(pred, target, self.window_size, self.sigma).mean()
