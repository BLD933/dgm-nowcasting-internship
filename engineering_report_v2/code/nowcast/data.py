"""Data engineering.

Replaces the two divergent `ConvectionDataset` copies in the original project:

  * `prednet_project/dataset.py`          — no resize at all (600x521)
  * `prednet_project/run_evaluation_local.py` — resizes to 256x256

Training therefore ran at native resolution while evaluation ran at 256x256.
This module has exactly one dataset class, and it resizes identically for every
split.

Two pieces of the original design are kept because they are sound engineering:
the lazily-opened per-worker zip handle (a `ZipFile` opened in `__init__` is
shared across forked DataLoader workers and deadlocks), and the wrap-around
retry loop that skips undecodable frames instead of aborting a long GPU run.
"""
from __future__ import annotations

import io
import re
import zipfile
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from torch.utils.data import DataLoader, Dataset

from .config import DataConfig

# prod_2024-01-01T12-00-00.000Z.png  /  2024-01-01T12-00-00.000Z.png
# The test split omits the `prod_` prefix, so the prefix is not part of the pattern.
_TIMESTAMP = re.compile(r"(\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2})\.000Z")

SPLIT_MARKERS = {"raw": "dataset_3h_raw_RGB_convection", "train_seg": "train_seg", "test_seg": "test_seg"}


def parse_timestamp(name: str) -> datetime | None:
    m = _TIMESTAMP.search(name)
    return datetime.strptime(m.group(1), "%Y-%m-%dT%H-%M-%S") if m else None


def list_frames(archive: Path, split: str) -> list[str]:
    """Member paths for one split, sorted chronologically.

    `sorted()` on the ISO-like filename is already chronological, and it stays
    correct for `test_seg` even though those files drop the `prod_` prefix —
    the timestamp starts the basename in both conventions.
    """
    marker = SPLIT_MARKERS[split]
    with zipfile.ZipFile(archive) as z:
        names = [n for n in z.namelist() if marker in n and n.endswith(".png")]
    return sorted(names)


class ConvectionDataset(Dataset):
    """Sliding-window spatiotemporal sequences streamed from the zip archive.

    Parameters
    ----------
    gap_aware:
        When True, only build windows whose consecutive frames are separated by
        at most `max_gap_hours`. At the archive's 12/15/18 UTC cadence an
        8-frame window almost always crosses the 18-hour nocturnal gap, so this
        discards most of the data; it is off by default and exists so the
        experiment can be measured rather than argued about. Use
        `scripts/audit_dataset.py` to see the gap structure first.
    """

    def __init__(
        self,
        archive: Path | str,
        split: str = "train_seg",
        seq_len: int = 4,
        pred_len: int = 4,
        image_size: tuple[int, int] = (256, 256),
        members: Sequence[str] | None = None,
        gap_aware: bool = False,
        max_gap_hours: float = 3.5,
    ):
        self.archive = Path(archive)
        self.seq_len = seq_len
        self.pred_len = pred_len
        self.image_size = image_size
        self.max_gap_hours = max_gap_hours
        # Opened lazily per worker; see module docstring.
        self._z: zipfile.ZipFile | None = None

        self.members = list(members) if members is not None else list_frames(self.archive, split)
        if not self.members:
            raise ValueError(f"split {split!r} matched no PNG members in {self.archive}")

        self.timestamps = [parse_timestamp(m) for m in self.members]
        self.starts = self._valid_starts() if gap_aware else list(range(self._n_windows()))

    # -- sequence indexing -------------------------------------------------
    def _n_windows(self) -> int:
        return len(self.members) - self.seq_len - self.pred_len + 1

    def _valid_starts(self) -> list[int]:
        """Window starts with no gap larger than `max_gap_hours` inside them."""
        span = self.seq_len + self.pred_len
        valid = []
        for i in range(self._n_windows()):
            stamps = self.timestamps[i : i + span]
            if any(s is None for s in stamps):
                continue
            deltas = [
                (stamps[j + 1] - stamps[j]).total_seconds() / 3600.0
                for j in range(span - 1)
            ]
            if max(deltas) <= self.max_gap_hours:
                valid.append(i)
        return valid

    def __len__(self) -> int:
        return len(self.starts)

    # -- decoding ----------------------------------------------------------
    def _decode(self, member: str) -> torch.Tensor:
        """One frame as [C, H, W] float32 in [0, 1], resized to `image_size`."""
        img = Image.open(io.BytesIO(self._z.read(member))).convert("RGB")
        if self.image_size is not None and img.size != self.image_size:
            img = img.resize(self.image_size, Image.BILINEAR)
        arr = np.asarray(img, dtype=np.float32) / 255.0
        return torch.from_numpy(arr).permute(2, 0, 1)

    def __getitem__(self, idx: int):
        if self._z is None:
            self._z = zipfile.ZipFile(self.archive, "r")

        span = self.seq_len + self.pred_len
        # Walk forward from the requested window until one decodes cleanly.
        for attempt in range(len(self)):
            start = self.starts[(idx + attempt) % len(self.starts)]
            try:
                frames = [self._decode(self.members[start + i]) for i in range(span)]
            except Exception:
                continue  # truncated PNG or transient zip read error
            x = torch.stack(frames[: self.seq_len])
            y = torch.stack(frames[self.seq_len :])
            return x, y

        raise RuntimeError("no decodable sequence found in the archive")


def chrono_split(members: list[str], val_fraction: float) -> tuple[list[str], list[str]]:
    """Carve a validation set off the end of a chronologically sorted list.

    Splitting the *frame list* before windows are built — rather than slicing
    indices after — guarantees no training window can straddle the boundary and
    leak a validation frame into its own conditioning history.
    """
    if not 0.0 < val_fraction < 1.0:
        raise ValueError("val_fraction must be in (0, 1)")
    cut = int(len(members) * (1.0 - val_fraction))
    return members[:cut], members[cut:]


def build_loaders(cfg: DataConfig, val_fraction: float | None = None) -> tuple[DataLoader, DataLoader | None]:
    """Training and validation loaders over `train_seg`."""
    val_fraction = cfg.val_fraction if val_fraction is None else val_fraction
    train_members, val_members = chrono_split(list_frames(cfg.archive, "train_seg"), val_fraction)

    def make(members, shuffle):
        ds = ConvectionDataset(
            cfg.archive, split=cfg.split, seq_len=cfg.seq_len, pred_len=cfg.pred_len,
            image_size=cfg.image_size, members=members,
        )
        return DataLoader(
            ds, batch_size=cfg.batch_size, shuffle=shuffle,
            num_workers=cfg.num_workers, pin_memory=True,
        )

    train_loader = make(train_members, shuffle=True)
    val_loader = make(val_members, shuffle=False) if len(val_members) else None
    return train_loader, val_loader


def build_eval_loader(cfg: DataConfig) -> DataLoader:
    ds = ConvectionDataset(
        cfg.archive, split=cfg.split, seq_len=cfg.seq_len, pred_len=cfg.pred_len,
        image_size=cfg.image_size,
    )
    return DataLoader(ds, batch_size=cfg.batch_size, shuffle=False, num_workers=cfg.num_workers)
