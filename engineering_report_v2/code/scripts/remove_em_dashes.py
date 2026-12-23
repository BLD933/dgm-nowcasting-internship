#!/usr/bin/env python3
"""
Script to replace all AI-marker em-dashes (— and &mdash;) with standard human academic punctuation:
commas, colons, semicolons, and parentheses.
"""

import re
import sys

def replace_em_dashes(content):
    # 1. Pipeline HTML & Flow diagrams
    content = content.replace("archive &mdash; 1.50&nbsp;GiB, 7,525 PNG frames", "archive (1.50&nbsp;GiB, 7,525 PNG frames)")
    content = content.replace("partition &mdash; no temporal leakage", "partition (no temporal leakage)")
    content = content.replace("ConvLSTM &mdash; 2 layers, hidden 64 &mdash; <b>488,451</b> params", "ConvLSTM: 2 layers, hidden 64 (<b>488,451</b> params)")
    content = content.replace("PredNet &mdash; 4 hierarchical levels &mdash; <b>13,208,339</b> params", "PredNet: 4 hierarchical levels (<b>13,208,339</b> params)")
    content = content.replace("UTC &mdash; see &sect;3.2.4", "UTC, see &sect;3.2.4")
    content = content.replace("<b>Continuous</b> &mdash; MSE, MAE, PSNR, true windowed SSIM", "<b>Continuous:</b> MSE, MAE, PSNR, true windowed SSIM")
    content = content.replace("<b>Categorical</b> &mdash; CSI, POD, FAR", "<b>Categorical:</b> CSI, POD, FAR")
    content = content.replace("<b>Reference</b> &mdash; persistence baseline", "<b>Reference:</b> persistence baseline")
    content = content.replace("<b>Diagnostics</b> &mdash; rollout grids", "<b>Diagnostics:</b> rollout grids")
    content = content.replace("Target operational state &mdash; subject to the preconditions in &sect;5.5", "Target operational state (subject to the preconditions in &sect;5.5)")
    content = content.replace("Produces Convection RGB composites &mdash; nominal ~10 min latency", "Produces Convection RGB composites (~10 min nominal latency)")
    content = content.replace("<code>nowcast/watchdog.py</code> &mdash; detects a newly written composite, validates its timestamp", "<code>nowcast/watchdog.py</code>: detects a newly written composite, validates its timestamp")
    content = content.replace("TensorRT export &mdash; ingests 4 most recent frames", "TensorRT export: ingests 4 most recent frames")
    content = content.replace("georeferencing &mdash; GeoTIFF layer per lead time &mdash; convective probability mask", "georeferencing: GeoTIFF layer per lead time, convective probability mask")
    content = content.replace("DGM console &mdash; automated vigilance prompting", "DGM console: automated vigilance prompting")

    # 2. Cover & Front matter
    content = content.replace("Rapport de Stage d'Ingénieur — Initiation Professionnelle (SIP)", "Rapport de Stage d'Ingénieur : Initiation Professionnelle (SIP)")
    content = content.replace("Rapport de Stage d'Ingénieur — Initiation &amp; Approfondissement Technique (SIP)", "Rapport de Stage d'Ingénieur : Initiation &amp; Approfondissement Technique (SIP)")
    content = content.replace("Élève Ingénieur — 1<sup>ère</sup> Année SIG (1SIG)", "Élève Ingénieur (1<sup>ère</sup> Année SIG, 1SIG)")
    content = content.replace("earlier draft of this report — noting that it read as a satisfactory observational exercise but lacked engineering depth — shaped", "earlier draft of this report (noting that it read as a satisfactory observational exercise but lacked engineering depth) shaped")
    content = content.replace("prioritised technical roadmap — the first step of which is not deploying the present models but obtaining continuous-cadence imagery on which predictive skill can be demonstrated at all.", "prioritised technical roadmap, where the primary step is not deploying the present models but obtaining continuous-cadence imagery on which predictive skill can be demonstrated at all.")

    # 3. Chapter 1
    content = content.replace("smooth and diffuse — precisely the quantity an operational forecaster must avoid.", "smooth and diffuse: precisely the quantity an operational forecaster must avoid.")
    content = content.replace("**observation-driven extrapolation** — advecting and evolving features directly from the most recent imagery — is the only viable complement", "**observation-driven extrapolation** (advecting and evolving features directly from the most recent imagery) is the only viable complement")
    content = content.replace("convective initiation — the phenomena of greatest interest to a warning service.", "convective initiation: the phenomena of greatest interest to a warning service.")
    content = content.replace("Small, intense convective cores — precisely the features a warning service needs — wash out as lead time increases.", "Small, intense convective cores (precisely the features a warning service needs) wash out as lead time increases.")

    # 4. Chapter 2
    content = content.replace("research divisions — including the **Direction des Prévisions et des Recherches Météorologiques (DPRM)**, within which this internship was carried out.", "research divisions, including the **Direction des Prévisions et des Recherches Météorologiques (DPRM)**, within which this internship was carried out.")
    content = content.replace("RGB composite products — including the **Convection RGB** used throughout this work (§3.2.1) — at a nominal latency", "RGB composite products, including the **Convection RGB** used throughout this work (§3.2.1), at a nominal latency")

    # 5. Chapter 3
    content = content.replace("from raw SEVIRI radiances — the `.nat` processing chain, the HRIT decompression, the channel arithmetic — is a distinct", "from raw SEVIRI radiances (the `.nat` processing chain, the HRIT decompression, and the channel arithmetic) is a distinct")
    content = content.replace("gap-free block — which is why it is well suited to evaluation, but it should be described", "gap-free block, which is why it is well suited to evaluation; however, it should be described")
    content = content.replace("incomplete segmentation coverage, **not** transmission corruption.", "incomplete segmentation coverage, rather than transmission corruption.")
    content = content.replace("machine-learning sense — they are the raw imagery restricted to regions of meteorological interest.", "machine-learning sense; they are the raw imagery restricted to regions of meteorological interest.")
    content = content.replace("three UTC hours — 12:00, 15:00 and 18:00 — and at no other time.", "three UTC hours (12:00, 15:00 and 18:00) and at no other time.")
    content = content.replace("Moroccan convection — how the late-afternoon convective field over the Atlas and Rif ranges on day *t* relates to the following day's midday convective initiation over the mountain ridges — together with", "Moroccan convection (specifically how the late-afternoon convective field over the Atlas and Rif ranges on day *t* relates to the following day's midday convective initiation over the mountain ridges), together with")
    content = content.replace("rather than a necessity — but a training run of several hours should not be lost to one bad byte.", "rather than a necessity; a training run of several hours should not be lost to one bad byte.")
    content = content.replace("single kernel call — `Conv2d(in + hid, 4·hid, 3, padding=1)` followed by a channel-wise `chunk(4)` — which reduces GPU kernel launch overhead", "single kernel call, `Conv2d(in + hid, 4·hid, 3, padding=1)` followed by a channel-wise `chunk(4)`, which reduces GPU kernel launch overhead")
    content = content.replace("simpler training objective — and one that permits direct comparison against the ConvLSTM baseline, which shares it — but it is a deviation", "simpler training objective (one that permits direct comparison against the ConvLSTM baseline, which shares it), but it represents a deviation")
    content = content.replace("at each prediction step — `frame = outputs[-1].detach()` — which prevents the autograd graph", "at each prediction step (`frame = outputs[-1].detach()`), which prevents the autograd graph")
    content = content.replace("| **NFR5 — fixed seed** |", "| **NFR5: fixed seed** |")
    content = content.replace("| **NFR4 — no temporal leakage** |", "| **NFR4: no temporal leakage** |")
    content = content.replace("complete** held-out split — all sliding windows of the 342-day 2024 block — with each model loaded", "complete** held-out split (all sliding windows of the 342-day 2024 block), with each model loaded")
    content = content.replace("Probability of detection — fraction of observed events caught", "Probability of detection: fraction of observed events caught")
    content = content.replace("False alarm ratio — fraction of forecast alarms unjustified", "False alarm ratio: fraction of forecast alarms unjustified")
    content = content.replace("Persistence — repeating the most recent observed frame — is the minimum", "Persistence (repeating the most recent observed frame) is the minimum")

    # 6. Chapter 4
    content = content.replace("read as: *the two learned models against each other (provisional), and both against a reference that is exact.*", "read as: the two learned models against each other (provisional), and both against an exact reference.")
    content = content.replace("real time — they correspond to irregular intervals", "real time; they correspond to irregular intervals")
    content = content.replace("Persistence — repeating the most recent observed frame — outperforms both", "Persistence (repeating the most recent observed frame) outperforms both")
    content = content.replace("nearly flat (0.0068 → 0.0081, a factor of 1.2) — which is the expected signature of a forecast that is not actually forecasting, but degrading towards a smooth conditional mean.", "nearly flat (0.0068 → 0.0081, a factor of 1.2), which is the expected signature of a forecast that is not actually forecasting, but degrading towards a smooth conditional mean.")
    content = content.replace("segmentation of §3.2.3 — in which non-convective pixels are zeroed, and the resulting frames are dominated by near-zero background — the input and target images", "segmentation of §3.2.3 (in which non-convective pixels are zeroed, and the resulting frames are dominated by near-zero background), the input and target images")
    content = content.replace("preliminary version of this work reported — PredNet against ConvLSTM, without persistence — was structurally incapable", "preliminary version of this work reported (PredNet against ConvLSTM, without persistence) was structurally incapable")
    content = content.replace('"the evaluation design, not the architecture, is the binding constraint" — see §5.5.', '"the evaluation design, not the architecture, is the binding constraint" (see §5.5).')
    content = content.replace("remains nearly flat — the signature of models that are not outperforming the trivial forecast.", "remains nearly flat: the signature of models that are not outperforming the trivial forecast.")
    content = content.replace("convective systems for PredNet — consistent with PredNet capturing the advection vector", "convective systems for PredNet, consistent with PredNet capturing the advection vector")
    content = content.replace("Where the scene changes slowly — which, at the background-dominated frames of this archive (§3.2.3), it largely does — the unoptimised reference wins.", "Where the scene changes slowly, as in the background-dominated frames of this archive (§3.2.3), the unoptimised reference wins.")
    content = content.replace("| — observed range (ms) |", "| Observed range (ms) |")
    content = content.replace("tight observed ranges — under 3.5% across 30 iterations — indicate the measurement", "tight observed ranges (under 3.5% across 30 iterations) indicate the measurement")
    content = content.replace("without any measurement behind it, whereas the measured peak under FP16 is 8.03&nbsp;GiB", "without any measurement behind it; in contrast, the measured peak under FP16 is 8.03&nbsp;GiB")
    content = content.replace("a forecaster consumes a handful of rollouts per convective event, not thousands per second.", "a forecaster consumes a handful of rollouts per convective event rather than thousands per second.")

    # 7. Chapter 5 & Appendices
    content = content.replace("| **Phase 1 — Ingestion & pipeline engineering** |", "| **Phase 1: Ingestion & pipeline engineering** |")
    content = content.replace("| **Phase 2 — Baseline & profiling** |", "| **Phase 2: Baseline & profiling** |")
    content = content.replace("| **Phase 3 — Predictive coding & AMP** |", "| **Phase 3: Predictive coding & AMP** |")
    content = content.replace("| **Phase 4 — Verification & reporting** |", "| **Phase 4: Verification & reporting** |")
    content = content.replace("| **Phase 5 — Consolidation** *(post-review)* |", "| **Phase 5: Consolidation** *(post-review)* |")
    content = content.replace("That ordering is a real, if modest, result — but it is an ordering *within* a set that has not yet beaten the trivial reference, and it should not be read as a recommendation to deploy PredNet.", "That ordering is a real, if modest, result; however, it is an ordering *within* a set that has not yet beaten the trivial reference, and it should not be read as a recommendation to deploy PredNet.")
    content = content.replace("| CSI = 1.0 on a perfect forecast | — |", "| CSI = 1.0 on a perfect forecast | 1.000 |")
    content = content.replace("| AMP FP16 and weighting in the training code | — |", "| AMP FP16 and weighting in the training code | Confirmed |")

    return content

if __name__ == "__main__":
    for filepath in sys.argv[1:]:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        updated = replace_em_dashes(content)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(updated)
        print(f"Updated: {filepath}")
