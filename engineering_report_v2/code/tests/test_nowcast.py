"""Self-checks for the nowcast package. No pytest — run it directly.

    python3 tests/test_nowcast.py

The dataset tests read the real 1.5 GB archive; the rest run on synthetic
tensors so they stay fast.
"""
from __future__ import annotations

import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from nowcast.config import DataConfig, ModelConfig, TrainConfig  # noqa: E402
from nowcast.data import ConvectionDataset, chrono_split, list_frames, parse_timestamp  # noqa: E402
from nowcast.losses import ssim_map, weighted_mse  # noqa: E402
from nowcast.metrics import contingency, convective_fraction, persistence_forecast  # noqa: E402
from nowcast.models import build_model, count_parameters  # noqa: E402

PASSED: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    if not condition:
        raise AssertionError(f"FAIL {name}: {detail}")
    PASSED.append(name)
    print(f"  ok  {name}{(' — ' + detail) if detail else ''}")


# -- data -----------------------------------------------------------------
def test_dataset_shapes() -> None:
    cfg = DataConfig()
    ds = ConvectionDataset(cfg.archive, split="test_seg", seq_len=4, pred_len=4,
                           image_size=cfg.image_size)
    x, y = ds[0]
    check("dataset returns [T,C,H,W]", tuple(x.shape) == (4, 3, 256, 256), f"x={tuple(x.shape)}")
    check("target returns [pred,C,H,W]", tuple(y.shape) == (4, 3, 256, 256), f"y={tuple(y.shape)}")
    check("normalised to [0,1]", 0.0 <= x.min().item() and x.max().item() <= 1.0)
    check("split size", len(ds) == 1026 - 8 + 1, f"len={len(ds)}")


def test_train_eval_agree() -> None:
    """Regression test: the original pipeline trained at 600x521 and evaluated
    at 256x256 because two dataset classes disagreed about resizing."""
    cfg = DataConfig()
    shapes = {}
    for split in ("train_seg", "test_seg"):
        ds = ConvectionDataset(cfg.archive, split=split, seq_len=4, pred_len=4,
                               image_size=cfg.image_size)
        shapes[split] = tuple(ds[0][0].shape)
    check("train and eval resolutions match", shapes["train_seg"] == shapes["test_seg"],
          f"{shapes['train_seg']} vs {shapes['test_seg']}")


def test_no_gap_leakage() -> None:
    """A validation frame must never appear in a training window's history."""
    members = list_frames(DataConfig().archive, "train_seg")
    train, val = chrono_split(members, 0.1)
    check("chronological split is disjoint", not (set(train) & set(val)))
    check("validation is the later block",
          max(train) < min(val), f"last train={max(train).split('/')[-1]}")


def test_gap_aware_mode() -> None:
    """At 12/15/18 UTC the frame spacing is 3 h, 3 h, then 18 h. An 8-frame
    window spans 7 gaps, so it *always* contains the 18-hour nocturnal jump.
    Gap-aware filtering therefore empties the dataset — a measured fact about
    the archive, not a bug, and the reason the report frames this as a
    low-frequency proof of concept rather than operational nowcasting."""
    cfg = DataConfig()
    ds = ConvectionDataset(cfg.archive, split="test_seg", seq_len=4, pred_len=4,
                           image_size=cfg.image_size, gap_aware=True, max_gap_hours=3.5)
    check("no 8-frame window avoids the 18h gap", len(ds) == 0, f"kept {len(ds)} windows")


def test_timestamp_parsing() -> None:
    raw = parse_timestamp("prod_2024-01-01T12-00-00.000Z.png")
    seg = parse_timestamp("2024-01-01T12-00-00.000Z.png")
    check("parses both filename conventions", raw == seg == __import__("datetime").datetime(2024, 1, 1, 12))


# -- losses ----------------------------------------------------------------
def test_weighted_mse() -> None:
    quiet = torch.zeros(1, 1, 3, 4, 4)
    check("no weighting below threshold", torch.allclose(weighted_mse(quiet, quiet), torch.tensor(0.0)))

    target = torch.ones(1, 1, 3, 4, 4)
    pred = torch.zeros(1, 1, 3, 4, 4)
    unweighted = torch.mean((pred - target) ** 2)
    weighted = weighted_mse(pred, target, weight=25.0, threshold=0.05)
    check("25x weight applies above threshold", torch.allclose(weighted, unweighted * 25.0),
          f"{weighted.item():.3f} vs {unweighted.item() * 25:.3f}")


def test_ssim_is_not_mae() -> None:
    """The core correction: the old 'SSIM' was 1 - MAE and was therefore
    perfectly collinear with it. Real SSIM must not be."""
    torch.manual_seed(0)
    a = torch.rand(1, 3, 32, 32)
    b = (a + 0.15 * torch.randn_like(a)).clamp(0, 1)
    s = ssim_map(a, b).mean().item()
    pfi = 1.0 - torch.mean(torch.abs(a - b)).item()
    check("real SSIM is not 1-MAE", abs(s - pfi) > 1e-3, f"ssim={s:.6f} pfi={pfi:.6f}")
    check("SSIM is 1.0 for identical images", abs(ssim_map(a, a).mean().item() - 1.0) < 1e-5)
    check("SSIM in valid range", -1.0 <= s <= 1.0, f"{s:.4f}")


# -- metrics ---------------------------------------------------------------
def test_contingency() -> None:
    y = torch.zeros(1, 3, 8, 8)
    y[..., :4, :4] = 1.0
    csi, pod, far = contingency(y, y, threshold=0.5)
    check("CSI = 1.0 for a perfect forecast", abs(csi - 1.0) < 1e-6, f"csi={csi:.4f}")
    check("POD = 1.0 for a perfect forecast", abs(pod - 1.0) < 1e-6)
    check("FAR = 0.0 for a perfect forecast", abs(far) < 1e-6)

    z = torch.zeros(1, 3, 8, 8)
    csi0, _, _ = contingency(y, z, threshold=0.5)
    check("CSI = 0.0 for disjoint events", csi0 < 1e-6, f"csi={csi0:.6f}")


def test_persistence() -> None:
    x = torch.rand(2, 4, 3, 16, 16)
    out = persistence_forecast(x, 4)
    check("persistence shape", tuple(out.shape) == (2, 4, 3, 16, 16))
    check("persistence repeats the last frame",
          torch.equal(out[:, 0], x[:, -1]) and torch.equal(out[:, 3], x[:, -1]))


def test_convective_fraction() -> None:
    img = torch.zeros(1, 3, 10, 10)
    img[..., :1, :] = 1.0  # 10% of pixels convective
    check("convective fraction", abs(convective_fraction(img, 0.5) - 0.1) < 1e-6,
          f"{convective_fraction(img, 0.5):.3f}")


# -- models ----------------------------------------------------------------
def test_parameter_counts() -> None:
    """These two numbers are quoted throughout the report; a silent
    architecture change must not pass silently."""
    check("ConvLSTM parameters", count_parameters(build_model("convlstm", ModelConfig())) == 488_451,
          f"{count_parameters(build_model('convlstm', ModelConfig())):,}")
    check("PredNet parameters", count_parameters(build_model("prednet", ModelConfig())) == 13_208_339,
          f"{count_parameters(build_model('prednet', ModelConfig())):,}")


def test_unified_forward_signature() -> None:
    """Both models must accept pred_frames=; the original ConvLSTM took
    num_pred_frames, so `train.py --model convlstm` raised a TypeError."""
    x = torch.rand(1, 4, 3, 64, 64)
    for name in ("convlstm", "prednet"):
        model = build_model(name, ModelConfig())
        with torch.no_grad():
            out = model(x, pred_frames=4)
        check(f"{name} forward(x, pred_frames=4)", tuple(out.shape) == (1, 4, 3, 64, 64),
              f"{tuple(out.shape)}")


def test_gradients_flow() -> None:
    x = torch.rand(1, 4, 3, 64, 64)
    for name in ("convlstm", "prednet"):
        model = build_model(name, ModelConfig())
        model(x, pred_frames=1).mean().backward()
        grads = [p.grad for p in model.parameters() if p.grad is not None and p.grad.abs().sum() > 0]
        check(f"{name} produces gradients", len(grads) > 0, f"{len(grads)} tensors")


def main() -> int:
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        print(f"\n{t.__name__}")
        t()
    print(f"\n{'=' * 60}\n{len(PASSED)} checks passed\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
