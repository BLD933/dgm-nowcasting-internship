"""Central configuration.

The original project hardcoded every hyperparameter across four files and set no
seed anywhere, so no two runs were guaranteed to agree. Everything lives here now.
"""
from __future__ import annotations

import os
import random
from dataclasses import dataclass, field, asdict
from pathlib import Path

import numpy as np

# Repository layout
CODE_ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT = CODE_ROOT.parent
DEFAULT_ARCHIVE = PROJECT_ROOT.parent / "dataset_RGB_convection_3h_2021_2024.zip"
OUTPUT_DIR = PROJECT_ROOT / "outputs"


@dataclass(frozen=True)
class DataConfig:
    """Archive and preprocessing settings.

    The native composite is 600x521. Both training and evaluation resize to
    256x256 — 2^4 = 16 divides 256, matching PredNet's four pooling levels. The
    previous pipeline resized only at evaluation time, so the two paths saw
    different tensor shapes.
    """
    archive: Path = DEFAULT_ARCHIVE
    native_size: tuple[int, int] = (600, 521)
    image_size: tuple[int, int] = (256, 256)
    seq_len: int = 4            # conditioning frames [t-3 .. t]
    pred_len: int = 4           # forecast frames [t+1 .. t+4] -> +3h .. +12h
    batch_size: int = 8
    num_workers: int = 2
    val_fraction: float = 0.1   # carved from train_seg, chronologically last
    split: str = "train_seg"    # raw | train_seg | test_seg

    def __post_init__(self) -> None:
        if not self.archive.exists():
            raise FileNotFoundError(
                f"archive not found: {self.archive}\n"
                "Pass --archive or set DataConfig.archive."
            )


@dataclass(frozen=True)
class ModelConfig:
    """Architecture. Math is unchanged from the original implementation; only
    the call signature is unified so both models take `pred_frames=`."""
    convlstm_hidden: int = 64
    convlstm_layers: int = 2
    in_channels: int = 3
    prednet_stack_sizes: tuple[int, ...] = (3, 16, 32, 64)
    prednet_R_sizes: tuple[int, ...] = (48, 96, 192, 384)


@dataclass(frozen=True)
class TrainConfig:
    """Training settings.

    AMP and the 25x convective weighting are genuine — both were implemented in
    prednet_kaggle.ipynb cells 7 and 11, and are reproduced here. Seeding,
    validation split and LR decay are additions; the original had none of them
    despite the report claiming a decaying schedule.
    """
    epochs: int = 10
    lr: float = 1e-3
    lr_min: float = 5e-4       # cosine floor, matching the notebook resume cell
    weight_decay: float = 0.0
    batch_size: int = 8
    amp: bool = True
    grad_clip: float = 1.0
    conv_weight: float = 25.0  # penalty on convective pixels
    conv_threshold: float = 0.05
    seed: int = 42
    device: str = "auto"       # auto | cuda | cpu


@dataclass(frozen=True)
class EvalConfig:
    csi_threshold: float = 0.1
    conv_threshold: float = 0.05
    full: bool = True          # evaluate the whole split, not a sample of it
    max_batches: int | None = None


@dataclass
class Config:
    data: DataConfig = field(default_factory=DataConfig)
    model: ModelConfig = field(default_factory=ModelConfig)
    train: TrainConfig = field(default_factory=TrainConfig)
    evaluation: EvalConfig = field(default_factory=EvalConfig)

    def to_dict(self) -> dict:
        return asdict(self)


def seed_everything(seed: int) -> None:
    """Seed every RNG the pipeline touches. Called once at the top of every
    entry point so that a rerun with the same seed reproduces the same numbers."""
    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch
    except ImportError:            # torch optional for data-only scripts
        return
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def resolve_device(spec: str = "auto") -> str:
    import torch
    if spec == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if spec == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("device='cuda' requested but no CUDA device is available")
    return spec
