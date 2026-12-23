"""Model architectures.

The layer mathematics is carried over unchanged from `prednet_project/`, so the
parameter counts the report quotes still hold exactly: ConvLSTM 488,451 and
PredNet 13,208,339. What changed is the interface — both models now expose
`forward(x, pred_frames=n)`. The original ConvLSTM took `num_pred_frames`, which
made `train.py --model convlstm` fail with a TypeError against the shared
training loop.
"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

from .config import ModelConfig


class ConvLSTMCell(nn.Module):
    """Non-peephole convolutional LSTM cell, gates fused into one kernel call."""

    def __init__(self, in_channels: int, hidden_channels: int, kernel_size: int = 3):
        super().__init__()
        self.hidden_channels = hidden_channels
        self.conv = nn.Conv2d(
            in_channels + hidden_channels,
            4 * hidden_channels,
            kernel_size,
            padding=kernel_size // 2,
        )

    def forward(self, x: torch.Tensor, state: tuple[torch.Tensor, torch.Tensor]):
        h, c = state
        gates = self.conv(torch.cat([x, h], dim=1))
        i, f, o, g = gates.chunk(4, dim=1)
        i, f, o, g = torch.sigmoid(i), torch.sigmoid(f), torch.sigmoid(o), torch.tanh(g)
        c_next = f * c + i * g
        h_next = o * torch.tanh(c_next)
        return h_next, (h_next, c_next)


class ConvLSTM(nn.Module):
    def __init__(
        self,
        in_channels: int = 3,
        hidden_channels: int = 64,
        kernel_size: int = 3,
        num_layers: int = 2,
    ):
        super().__init__()
        self.num_layers = num_layers
        self.cells = nn.ModuleList()
        for i in range(num_layers):
            ch_in = in_channels if i == 0 else hidden_channels
            self.cells.append(ConvLSTMCell(ch_in, hidden_channels, kernel_size))

        self.output_conv = nn.Sequential(
            nn.Conv2d(hidden_channels, hidden_channels, 3, padding=1),
            nn.ReLU(),
            nn.Conv2d(hidden_channels, in_channels, 3, padding=1),
            nn.Sigmoid(),
        )

    def forward(self, x: torch.Tensor, pred_frames: int = 1) -> torch.Tensor:
        """x: [B, T, C, H, W] -> [B, pred_frames, C, H, W], autoregressive."""
        b, t, _, h, w = x.shape
        states = []
        for layer in range(self.num_layers):
            hidden = x.new_zeros(b, self.cells[layer].hidden_channels, h, w)
            states.append((hidden, hidden.clone()))

        outputs: list[torch.Tensor] = []
        for step in range(t - 1 + pred_frames):
            frame = x[:, step] if step < t - 1 else outputs[-1]
            for layer in range(self.num_layers):
                inp = frame if layer == 0 else states[layer - 1][0]
                _, states[layer] = self.cells[layer](inp, states[layer])
            outputs.append(self.output_conv(states[-1][0]))

        return torch.stack(outputs, dim=1)[:, -pred_frames:]


class PredNetLayer(nn.Module):
    """One hierarchical predictive-coding level: recurrent representation,
    generative prediction, target map, split error units."""

    def __init__(self, stack_size: int, next_stack_size: int, r_size: int,
                 r_up: int | None, is_top: bool):
        super().__init__()
        in_ch = 2 * stack_size + r_size + (r_up or 0)
        self.conv_i = nn.Conv2d(in_ch, r_size, 3, padding=1)
        self.conv_f = nn.Conv2d(in_ch, r_size, 3, padding=1)
        self.conv_o = nn.Conv2d(in_ch, r_size, 3, padding=1)
        self.conv_c = nn.Conv2d(in_ch, r_size, 3, padding=1)
        self.conv_ahat = nn.Conv2d(r_size, stack_size, 3, padding=1)
        # Projects this level's error into the *next* level's target channels.
        self.conv_a = None if is_top else nn.Conv2d(2 * stack_size, next_stack_size, 3, padding=1)


class PredNet(nn.Module):
    def __init__(
        self,
        in_channels: int = 3,
        stack_sizes: tuple[int, ...] = (3, 16, 32, 64),
        R_sizes: tuple[int, ...] = (48, 96, 192, 384),
    ):
        super().__init__()
        self.nb_layers = len(stack_sizes)
        self.stack_sizes = stack_sizes
        self.R_sizes = R_sizes
        self.layers = nn.ModuleList(
            PredNetLayer(
                stack_size=stack_sizes[l],
                next_stack_size=stack_sizes[l + 1] if l < self.nb_layers - 1 else 0,
                r_size=R_sizes[l],
                r_up=R_sizes[l + 1] if l < self.nb_layers - 1 else None,
                is_top=(l == self.nb_layers - 1),
            )
            for l in range(self.nb_layers)
        )

    def forward(self, x: torch.Tensor, pred_frames: int = 1) -> torch.Tensor:
        b, t, _, h, w = x.shape
        # Four max-pool stages need the input divisible by 2^4.
        pad_h = (16 - h % 16) % 16
        pad_w = (16 - w % 16) % 16
        if pad_h or pad_w:
            x = F.pad(x, (0, pad_w, 0, pad_h))
            h, w = x.shape[-2:]

        # Each level keeps its own spatial scale: level l operates at
        # H / 2^l. The target map fed to level l is the error from the level
        # below, max-pooled by 2, and the top-down signal is a 2x upsample of
        # the level above — so the scales stay consistent (Lotter et al. 2017).
        hid = [x.new_zeros(b, self.R_sizes[l], h // 2**l, w // 2**l) for l in range(self.nb_layers)]
        cel = [z.clone() for z in hid]
        err = [
            x.new_zeros(b, 2 * self.stack_sizes[l], h // 2**l, w // 2**l)
            for l in range(self.nb_layers)
        ]
        outs: list[torch.Tensor] = []

        for step in range(t - 1 + pred_frames):
            # Detach on rollout steps: without this the graph grows across the
            # whole horizon and backprop through time stalls.
            a = x[:, step] if step < t - 1 else outs[-1].detach()

            # --- top-down: representations, coarse to fine -----------------
            r_up = None
            for l in reversed(range(self.nb_layers)):
                layer = self.layers[l]
                parts = [hid[l], err[l]] + ([r_up] if r_up is not None else [])
                lstm_in = torch.cat(parts, dim=1)
                i = torch.sigmoid(layer.conv_i(lstm_in))
                f = torch.sigmoid(layer.conv_f(lstm_in))
                o = torch.sigmoid(layer.conv_o(lstm_in))
                g = torch.tanh(layer.conv_c(lstm_in))
                cel[l] = f * cel[l] + i * g
                hid[l] = o * torch.tanh(cel[l])
                if l > 0:
                    # Level l is 2x the size of level l+1; upsample the coarser
                    # representation to this level's scale before feeding it down.
                    r_up = F.interpolate(hid[l], size=hid[l - 1].shape[-2:],
                                         mode="bilinear", align_corners=False)

            # --- bottom-up: predictions and error propagation ---------------
            pred = None
            for l in range(self.nb_layers):
                layer = self.layers[l]
                ahat = layer.conv_ahat(hid[l])
                if l == 0:
                    ahat = ahat.clamp(0, 1)
                    pred = ahat
                # Split error units: signed residual, both polarities.
                err[l] = torch.cat([F.relu(ahat - a), F.relu(a - ahat)], dim=1)
                if layer.conv_a is not None:
                    # Target for the level above: pool the error down one level,
                    # which is exactly that level's spatial scale.
                    a = F.max_pool2d(layer.conv_a(err[l]), 2)
            outs.append(pred)

        out = torch.stack(outs, dim=1)
        if pad_h or pad_w:
            out = out[..., : out.shape[-2] - pad_h, : out.shape[-1] - pad_w]
        return out[:, -pred_frames:]


def build_model(name: str, cfg: ModelConfig | None = None) -> nn.Module:
    cfg = cfg or ModelConfig()
    if name == "convlstm":
        return ConvLSTM(
            in_channels=cfg.in_channels,
            hidden_channels=cfg.convlstm_hidden,
            num_layers=cfg.convlstm_layers,
        )
    if name == "prednet":
        return PredNet(
            in_channels=cfg.in_channels,
            stack_sizes=cfg.prednet_stack_sizes,
            R_sizes=cfg.prednet_R_sizes,
        )
    raise ValueError(f"unknown model {name!r}; expected 'convlstm' or 'prednet'")


def count_parameters(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())
