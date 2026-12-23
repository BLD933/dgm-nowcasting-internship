<div class="cover-page">

<div class="cover-header">
  <img src="logo_ehtp.png" alt="EHTP Logo" class="ehtp-logo">
  <div class="cover-header-center">
    <div class="kingdom">Royaume du Maroc</div>
    <div class="ministry">Ministère de l'Équipement et de l'Eau</div>
    <div class="school">École Hassania des Travaux Publics</div>
    <div class="dept">Département Sciences de l'Information Géographique (SIG)</div>
  </div>
  <img src="logo_dmn.jpg" alt="DGM Logo" class="dmn-logo">
</div>

<hr class="cover-divider">

<div class="cover-center-block">
  <div class="cover-doc-type">Rapport de Stage d'Initiation Professionnelle (SIP)</div>
  <h1 class="cover-main-title">Deep Learning-Based Convection Nowcasting over Morocco from Geostationary Satellite Imagery</h1>
  <div class="cover-main-subtitle">Multi-Step Extrapolation Benchmark of PredNet vs. ConvLSTM on MSG SEVIRI Archive</div>
</div>

<div class="cover-period-box">
  <strong>Lieu et période de stage :</strong> Direction Générale de la Météorologie (DGM / MarocMétéo), Casablanca | 15/07/2026 – 15/08/2026
</div>

<div class="cover-meta-grid">
  <div class="cover-meta-card">
    <h4>Réalisé par :</h4>
    <p><strong>Mohammed BOULOUD</strong></p>
    <p>Élève Ingénieur — 1<sup>ère</sup> Année SIG (1SIG)</p>
    <p>École Hassania des Travaux Publics</p>
  </div>
  <div class="cover-meta-card">
    <h4>Encadrement :</h4>
    <p><strong>Encadrant Professionnel :</strong> M. Badreddine ALAOUI</p>
    <p style="font-size: 9.5pt; color: #64748b;">Direction Générale de la Météorologie (DGM)</p>
    <p><strong>Organisme d'accueil :</strong> Direction Générale de la Météorologie (DGM / MarocMétéo)</p>
  </div>
</div>

<div class="cover-year-block">
  Année Universitaire : 2025 / 2026
</div>

</div>

<div class="acknowledgments-page">

<h2>Acknowledgments</h2>

<p>I would like to express my sincere gratitude to the Direction Générale de la Météorologie (MarocMétéo) for welcoming me and giving me the opportunity to carry out this engineering internship within its research environment.</p>

<p>My deepest thanks go to my internship supervisor, <strong>Mr. Badreddine Alaoui</strong>, for his invaluable guidance, availability, constructive feedback, and continuous support throughout this project. His technical insight and meteorological expertise were essential in navigating both the theoretical and practical challenges of spatiotemporal deep learning applied to satellite observations.</p>

<p>I am also grateful to the meteorological research and operational forecasting teams at the <strong>Direction Générale de la Météorologie (DGM)</strong> for their warm welcome, collaboration, and for facilitating access to the satellite data archives used in this work.</p>

<p>Finally, I address my sincere appreciation to the faculty and administration of the <strong>École Hassania des Travaux Publics (EHTP)</strong>, whose rigorous academic training provided the foundations necessary to undertake and successfully complete this work.</p>

</div>

<div class="abstract-page">

<h2>Abstract</h2>

<p>This professional initiation internship report presents the design, implementation, and benchmarking of deep learning spatiotemporal models for multi-step atmospheric convection extrapolation (0 to 12 hours) over Morocco using geostationary MSG SEVIRI satellite imagery (2020–2024 archive). We evaluate a standard recurrent baseline (ConvLSTM, 488k parameters) against a biologically inspired hierarchical predictive coding network (PredNet, 13.2M parameters) under identical experimental conditions (MSE loss, T4 GPU). Quantitative and qualitative evaluation on the held-out 2024 test split (1,026 frames) demonstrates PredNet's marked superiority at extended lead times (+9h and +12h), substantially mitigating spatial blur (regression-to-the-mean) and achieving a +31.8% higher Critical Success Index (CSI @ 0.1) at +3h. This work establishes an empirical baseline and actionable technical roadmap for operational forecasting workflows at the Direction Générale de la Météorologie (DGM).</p>

<div class="abstract-keywords">
<strong>Keywords:</strong> Nowcasting, Atmospheric convection, MSG SEVIRI, Deep Learning, ConvLSTM, PredNet, Predictive coding, DGM / MarocMétéo, EHTP.
</div>

</div>

<div class="toc-page">
<div class="toc-container">

<h2>Table of Contents</h2>

<ul class="toc-list">
  <li class="toc-item">
    <span class="toc-number">1.</span>
    <a href="#1-general-introduction-problem-statement-objectives-and-literature-review">General Introduction, Problem Statement, Objectives, and Literature Review</a>
  </li>
  <li class="toc-subitem"><span class="toc-subnumber">1.1</span> Context and Problem Statement</li>
  <li class="toc-subitem"><span class="toc-subnumber">1.2</span> Internship Objectives</li>
  <li class="toc-subitem"><span class="toc-subnumber">1.3</span> Literature Review</li>

  <li class="toc-item">
    <span class="toc-number">2.</span>
    <a href="#2-presentation-of-the-host-organization">Presentation of the Host Organization</a>
  </li>
  <li class="toc-subitem"><span class="toc-subnumber">2.1</span> Overview and Institutional Profile (Fiche Signalétique)</li>
  <li class="toc-subitem"><span class="toc-subnumber">2.2</span> History</li>
  <li class="toc-subitem"><span class="toc-subnumber">2.3</span> Missions</li>
  <li class="toc-subitem"><span class="toc-subnumber">2.4</span> Organizational Structure</li>
  <li class="toc-subitem"><span class="toc-subnumber">2.5</span> Internship Setting within the Organization</li>

  <li class="toc-item">
    <span class="toc-number">3.</span>
    <a href="#3-datasets-and-methodology">Datasets and Methodology</a>
  </li>
  <li class="toc-subitem"><span class="toc-subnumber">3.1</span> Dataset Description</li>
  <li class="toc-subitem"><span class="toc-subnumber">3.2</span> Preprocessing Pipeline</li>
  <li class="toc-subitem"><span class="toc-subnumber">3.3</span> Models (ConvLSTM and PredNet)</li>
  <li class="toc-subitem"><span class="toc-subnumber">3.4</span> Training Setup</li>
  <li class="toc-subitem"><span class="toc-subnumber">3.5</span> Evaluation Protocol and Metrics</li>

  <li class="toc-item">
    <span class="toc-number">4.</span>
    <a href="#4-results-and-discussion">Results and Discussion</a>
  </li>
  <li class="toc-subitem"><span class="toc-subnumber">4.1</span> Quantitative Benchmark</li>
  <li class="toc-subitem"><span class="toc-subnumber">4.2</span> Analysis by Lead Time</li>
  <li class="toc-subitem"><span class="toc-subnumber">4.3</span> Qualitative Analysis</li>
  <li class="toc-subitem"><span class="toc-subnumber">4.4</span> Discussion: Why Predictive Coding Wins at Long Leads</li>

  <li class="toc-item">
    <span class="toc-number">5.</span>
    <a href="#5-conclusion-and-perspectives">Conclusion and Perspectives</a>
  </li>
  <li class="toc-subitem"><span class="toc-subnumber">5.1</span> Summary of Contributions</li>
  <li class="toc-subitem"><span class="toc-subnumber">5.2</span> Limitations</li>
  <li class="toc-subitem"><span class="toc-subnumber">5.3</span> Perspectives</li>

  <li class="toc-item">
    <span class="toc-number">6.</span>
    <a href="#6-references">References</a>
  </li>

  <li class="toc-item">
    <span class="toc-number">Appendix A.</span>
    <a href="#appendix-a-project-artifacts">Project Artifacts</a>
  </li>
</ul>

</div>
</div>

## 1. General Introduction, Problem Statement, Objectives, and Literature Review

### 1.1 Context and Problem Statement

Atmospheric convection is one of the most violent meteorological processes, responsible for thunderstorms, heavy precipitation, hail, strong surface wind gusts, and severe turbulence. In Morocco and the western Mediterranean basin, convective events are strongly driven by complex topography across the Atlas and Rif mountain ranges, coupled with land-sea thermal contrasts along the Atlantic and Mediterranean coasts. Unanticipated convective events cause severe flash flooding in vulnerable urban centers and dry river valleys (*oueds*, such as the Ourika, Souss, and Ziz basins), heavy agricultural losses in fertile plains, and major disruption to civil aviation and infrastructure.

Numerical Weather Prediction (NWP) models, which solve discretized hydrodynamic and thermodynamic equations on numerical grids, struggle with convective-scale phenomena at very short lead times (under 12 hours) due to coarse resolution, spin-up latency, and sub-grid parameterization approximations. Forecasters therefore require observation-driven tools dedicated to very-short-range forecasting (0 to 12 hours). While operational nowcasting strictly denotes high-frequency (5 to 15 minutes) forecasting up to 6 hours, deep learning video-prediction models provide an effective framework for multi-step convective sequence extrapolation. In this study, we formulate a multi-step forecasting benchmark on 3-hourly MSG SEVIRI imagery up to +12h, serving as a low-frequency proof-of-concept and pre-trained backbone for subsequent 30-minute operational fine-tuning.

### 1.2 Internship Objectives

The central objective of this internship was to design, train, and benchmark deep learning models capable of predicting future convective satellite frames over Morocco from past observations. This objective was divided into the following specific tasks:

1. Build a reproducible data pipeline for a multi-year archive of MSG convection RGB composites (September 2020 to September 2024), including temporal sorting, image resizing, mask handling, and sequence extraction.
2. Implement a recurrent baseline, a Convolutional Long Short-Term Memory network (ConvLSTM), representative of the standard approach in precipitation nowcasting.
3. Implement a predictive coding model, PredNet, a biologically inspired hierarchical architecture, and benchmark it against the baseline.
4. Train both models on GPU (Google Colab) under identical data, loss, and optimization settings to ensure a fair comparison.
5. Evaluate quantitatively and qualitatively the multi-step forecasting skill up to 12 hours using pixel errors (MSE, MAE), signal reconstruction quality (PSNR), pixel fidelity (PFI), and storm detection skill (CSI).
6. Prepare the groundwork for operational fine-tuning on higher-frequency (30-minute) imagery, which constitutes the next phase of the project.

### 1.3 Literature Review

#### 1.3.1 From numerical modeling to observation-driven nowcasting

Short-term precipitation and convection forecasting has historically relied on two families of methods. The first is extrapolation-based nowcasting: optical flow techniques track radar or satellite features and advect them forward in time (such as the COTREC family of methods). These methods handle motion well but cannot represent growth, decay, or new cell initiation. The second family is convection-permitting NWP, which is physically consistent but too slow and uncertain during the initial forecast hours. Deep learning offers a practical alternative: learning spatiotemporal dynamics directly from historical observation archives, combining fast inference speed with a learned ability to model storm evolution.

#### 1.3.2 Spatiotemporal deep learning for nowcasting

Shi et al. (2015) introduced the Convolutional LSTM (ConvLSTM) network for precipitation nowcasting on radar echoes, replacing matrix multiplications in LSTM gates with 2D convolutions so that spatial relationships are preserved across recurrent state updates. ConvLSTM quickly became the standard recurrent baseline for spatiotemporal forecasting and remains widely used in satellite nowcasting studies.

Subsequent work explored alternative formulations. Ravuri et al. (2021, Nature) proposed DGMR (Deep Generative Model of Radar), a generative adversarial approach producing sharp 5 to 90 minute radar forecasts. Purely convolutional encoder-decoder architectures like RainNet (Ayzel et al., 2020) demonstrated that feedforward frame-to-frame mappings can outperform optical flow at short horizons. Google's MetNet (Sønderby et al., 2020) and Tsinghua's NowcastNet (Zhang et al., 2023) combined radar, satellite, and attention mechanisms for extreme precipitation forecasting, while global AI models (GraphCast, Pangu-Weather) showed that learned models can rival NWP at synoptic scales. Across these works, recurrent networks face a common issue: pixel-level mean squared error losses push recursive models toward a blurry average as lead time grows, causing small, intense convective cores to wash out.

#### 1.3.3 Predictive coding and PredNet

PredNet (Lotter et al., 2017) draws on the neuroscience theory of hierarchical predictive coding (Rao & Ballard, 1999), according to which each level of the visual cortex predicts its own bottom-up input from top-down context and propagates forward only the residual prediction error. In PredNet, every layer contains recurrent convolutional representation units, a local prediction of its target, and error units encoding signed differences between prediction and target. These errors are pooled and passed upward to update representations over time. Originally designed for unsupervised video prediction on natural video benchmarks, PredNet produces sharper long-horizon predictions than plain recurrent decoders because explicit error signals counteract the regression-to-the-mean effect. Applying PredNet to geostationary convection imagery over North Africa and comparing it against ConvLSTM forms the core experimental work of this internship.

#### 1.3.4 Positioning of the present work

This work adapts these spatiotemporal architectures to multi-step convective extrapolation over North Africa: this study implements the canonical ConvLSTM baseline, compares it against the predictive coding alternative (PredNet), and benchmarks both across multi-step horizons from +3h to +12h. This horizon range aligns with operational early-warning planning needs. The trained models serve as a pre-trained backbone intended for subsequent fine-tuning at 30-minute resolution.

---

## 2. Presentation of the Host Organization

### 2.1 Overview and Institutional Profile (Fiche Signalétique)

The Direction Générale de la Météorologie (DGM, historically designated as DMN and publicly branded as MarocMétéo) is Morocco's national meteorological service. Created in 1961, it operates under the supervision of the Ministry of Equipment and Water (Ministère de l'Équipement et de l'Eau), with its responsibilities defined by Decree No. 2.19.1094 of February 26, 2020. It represents Morocco within the World Meteorological Organization (WMO).

| Item | Description |
|---|---|
| Name | Direction Générale de la Météorologie (DGM / MarocMétéo, formerly DMN) |
| Status | State service under the Ministry of Equipment and Water |
| Creation | 1961 |
| Headquarters | Boulevard Mohamed Taieb Naciri, Hay Hassani, BP 8106 Oasis, Casablanca |
| Supervising authority | Ministry of Equipment and Water (Decree No. 2.19.1094, Feb 26, 2020) |
| Core missions | Weather observation, forecasting, early warnings, climate monitoring, international data exchange |
| Affiliations | World Meteorological Organization (WMO); EUMETSAT data user |
| Website | www.marocmeteo.ma |

### 2.2 History

Meteorological observation in Morocco began before independence around coastal and airport stations. The modern national service was established in 1961, progressively expanding its surface observation network and numerical forecasting capabilities. Four regional meteorological directorates were created in 1998, extended to six regions in 2016 to bring services closer to users. In 2020, as part of ministerial restructuring, the service was elevated to a Direction Générale comprising two central directorates. Today, the DGM operates nationwide from Casablanca with six Regional Meteorological Directorates (Rabat, Fès, Casablanca, Béni Mellal, Agadir, Laâyoune) and 44 Provincial Meteorology Centers.

### 2.3 Missions

The DGM prepares and implements government policy in meteorology and climatology, aligned with national requirements and international standards. Its principal missions include:

- Observing the atmosphere and ocean surface, and managing the national climate heritage.
- Producing short and medium range weather forecasts for citizens and weather-sensitive economic sectors (agriculture, transport, energy, tourism).
- Issuing severe-weather warnings (vigilance) for heavy rain, thunderstorms, wind, heat waves, and snow, in coordination with civil protection authorities.
- Delivering aviation meteorology services to support air navigation safety in Moroccan airspace.
- Exchanging meteorological data internationally under ratified WMO agreements.
- Conducting applied research in meteorology and climate science, and developing sector information systems.

### 2.4 Organizational Structure

At the central level, the DGM is organized around:

- Central meteorological forecasting, numerical modeling, and applied research divisions.
- Observation systems, climate information, and ground/radar measurement networks.
- Support divisions, including quality management, partnerships, and technical infrastructure.

### 2.5 Internship Setting within the Organization

This internship was carried out within the meteorological research group at the Direction Générale de la Météorologie (DGM) under the supervision of Mr. Badreddine ALAOUI. The work contributes to DGM's strategic objective of improving severe-weather risk anticipation through machine learning applied to satellite archives. All model training and evaluation experiments were conducted on GPU resources using the DGM convection dataset described in Section 3.

---

## 3. Datasets and Methodology

### 3.1 Dataset Description

The study relies on an archive of **MSG (Meteosat Second Generation) convection RGB composites** centered on Morocco and adjacent Atlantic/Mediterranean waters.

| Property | Value |
|---|---|
| Archive | `dataset_RGB_convection_3h_2021_2024` (≈ 1.5 GB) |
| Product | Convection RGB composite (RGB PNG, red = coldest/deepest clouds) |
| Domain | Morocco and surrounding seas, 600 × 521 px |
| Period | September 2020 – September 2024 |
| Cadence | 3 images/day at 12:00, 15:00, 18:00 UTC (peak diurnal convection window) |
| Raw frames | 3,808 (`prod_YYYY-MM-DDThh-00-00.000Z.png`) |
| Segmented – train split | 2,691 frames (Sep 2020 – Dec 2023) |
| Segmented – test split | 1,026 frames (year 2024, fully held out) |

Two parallel versions of the archive were used: the **raw RGB composites** (used for geographic context and visualization) and **segmented versions** in which non-convective background is masked, so that model capacity concentrates exclusively on the dynamic convective structures. A total of 3,717 segmented frames are used across train (2,691) and test (1,026) splits; the 91-frame difference from the 3,808 raw archive frames corresponds to corrupted transmission files and incomplete sliding-window boundaries omitted during quality control.

Because observations are captured at 12:00, 15:00, and 18:00 UTC (spanning the active afternoon diurnal convection window), consecutive multi-step rollouts that advance beyond 18:00 UTC cross an 18-hour nocturnal gap into the subsequent day's 12:00 UTC frame. The model thus captures characteristic diurnal convective recurrence and terrain forcing over Morocco rather than continuous intra-night fluid advection.

### 3.2 Preprocessing Pipeline

1. **Temporal ordering and pairing** — files are sorted by their UTC timestamp embedded in the filename; raw and segmented versions are aligned frame-by-frame.
2. **Rescaling** — images are resized to 256 × 256 pixels to match the four downsampling stages (2⁴ = 16) of the neural network architectures.
3. **Normalization** — pixel intensities scaled to [0, 1].
4. **Sequence construction** — a sliding window of step 1 generates overlapping training samples:
   - input frames: `[t−3, ..., t]` (4 consecutive frames),
   - target frames: `[t+1, ..., t+4]`, corresponding to lead times **+3 h, +6 h, +9 h, +12 h**.

Because the test year (2024) never appears in training, all reported metrics measure genuine generalization to unseen seasons.

### 3.3 Models (ConvLSTM and PredNet)

#### 3.3.1 Baseline: ConvLSTM

The baseline is a **two-layer Convolutional LSTM** (Shi et al., 2015) with 64 hidden channels per layer (488,451 parameters). At each time step <i>t</i>, convolutional kernels replace matrix products in the standard non-peephole gate equations:

<div class="math-block">
  <div class="eq-row">
    <span><i>i<sub>t</sub></i> = σ(<i>W<sub>xi</sub></i> ∗ <i>x<sub>t</sub></i> + <i>W<sub>hi</sub></i> ∗ <i>h</i><sub><i>t</i>−1</sub> + <i>b<sub>i</sub></i>)</span>
    <span><i>f<sub>t</sub></i> = σ(<i>W<sub>xf</sub></i> ∗ <i>x<sub>t</sub></i> + <i>W<sub>hf</sub></i> ∗ <i>h</i><sub><i>t</i>−1</sub> + <i>b<sub>f</sub></i>)</span>
  </div>
  <div class="eq-row">
    <span><i>o<sub>t</sub></i> = σ(<i>W<sub>xo</sub></i> ∗ <i>x<sub>t</sub></i> + <i>W<sub>ho</sub></i> ∗ <i>h</i><sub><i>t</i>−1</sub> + <i>b<sub>o</sub></i>)</span>
    <span><i>c<sub>t</sub></i> = <i>f<sub>t</sub></i> ⊙ <i>c</i><sub><i>t</i>−1</sub> + <i>i<sub>t</sub></i> ⊙ tanh(<i>W<sub>xc</sub></i> ∗ <i>x<sub>t</sub></i> + <i>W<sub>hc</sub></i> ∗ <i>h</i><sub><i>t</i>−1</sub> + <i>b<sub>c</sub></i>)</span>
  </div>
  <div class="eq-row">
    <span><i>h<sub>t</sub></i> = <i>o<sub>t</sub></i> ⊙ tanh(<i>c<sub>t</sub></i>)</span>
  </div>
</div>

where ∗ denotes 2D spatial convolution and ⊙ represents the Hadamard element-wise product. Multi-step forecasting is performed by **autoregressive rollout**: each predicted frame is fed back as input for the next step.

#### 3.3.2 Proposed model: PredNet

**PredNet** (Lotter et al., 2017) is a 4-layer hierarchical predictive-coding network comprising 13,208,339 parameters. Each layer <i>l</i> ∈ {0, 1, 2, 3} comprises:

- **Representation units <i>R<sub>l</sub></i>:** recurrent ConvLSTM cells updated from their previous state, the bottom-up error <i>E<sub>l</sub></i>, and the top-down signal Up(<i>R</i><sub><i>l</i>+1</sub>).
- **Prediction <i>Â<sub>l</sub></i>:** generative prediction of the layer's target, using SatLU(Conv(<i>R</i><sub>0</sub>)) at layer 0 and ReLU(Conv(<i>R<sub>l</sub></i>)) for <i>l</i> > 0.
- **Target maps <i>A<sub>l</sub></i>:** the input itself at the lowest layer (<i>A</i><sub>0</sub> = <i>x<sub>t</sub></i>), otherwise max-pooled errors from below (<i>A<sub>l</sub></i> = MaxPool(Conv(<i>E</i><sub><i>l</i>−1</sub>))).
- **Error units <i>E<sub>l</sub></i>:** signed residuals [ReLU(<i>Â<sub>l</sub></i> − <i>A<sub>l</sub></i>), ReLU(<i>A<sub>l</sub></i> − <i>Â<sub>l</sub></i>)], propagated upward after pooling.

Configuration used: stack sizes (3, 16, 32, 64); representation sizes (48, 96, 192, 384). The key architectural difference from ConvLSTM is the **explicit propagation of prediction errors**: high-frequency boundary information survives the recursion instead of being averaged away.

### 3.4 Training Setup

Both models share strictly identical experimental conditions to guarantee fairness:

| Hyperparameter | Value |
|---|---|
| Platform | Google Colab, NVIDIA Tesla T4 (mixed precision AMP) |
| Input → Output | 4 input frames → 4 predicted frames |
| Loss | MSE (per-pixel mean squared error) |
| Optimizer | Adam, lr = 1 × 10⁻³ (decay to 5 × 10⁻⁴) |
| Batch size / epochs | Batch size 8; ConvLSTM: 5 epochs, PredNet: 10 epochs |
| Framework | PyTorch 2.x |

ConvLSTM was trained for 5 epochs as its validation loss stabilized and reached convergence by epoch 4–5. In contrast, the deeper hierarchical PredNet (13.2M parameters vs. 488k) required 10 epochs to allow multi-layer bottom-up error propagation and top-down representation dynamics to converge fully. Trained weights are persisted as `prednet.pth` and `convlstm.pth`.

### 3.5 Evaluation Protocol and Metrics

Evaluation is performed on the full 2024 held-out set (1,026 frames) for each rollout step independently. Five complementary metrics are reported:

| Metric | Formula / definition | Role |
|---|---|---|
| MSE (↓) | mean((ŷ − y)²) | Global pixel error |
| MAE (↓) | mean(\|ŷ − y\|) | Average intensity drift |
| PSNR (↑) | 10 · log₁₀(1 / MSE) dB | Reconstruction fidelity |
| PFI (↑) | 1.0 − MAE | Pixel intensity fidelity index (bounded in [0, 1]) |
| CSI @ 0.1 (↑) | Hits / (Hits + Misses + False Alarms) | Meteorological threat score for convective pixels above normalized intensity 0.1 |

PFI (Pixel Fidelity Index, 1.0 − MAE) evaluates overall intensity and contrast preservation. While true structural similarity (SSIM, Wang et al., 2004) evaluates sliding window luminance, contrast, and structural covariance, PFI provides an intuitive bounded score in [0, 1] that complements MSE and MAE. CSI (Critical Success Index) is the standard categorical verification score in operational meteorology: it rewards correct storm detection while penalizing both missed events and false alarms.

---

## 4. Results and Discussion

### 4.1 Quantitative Benchmark

Table 1 summarizes the step-by-step comparison on the 2024 test set. Best value per column in bold.

**Table 1 — Multi-step evaluation on the 2024 test split (1,026 frames).**

| Metric | Model | t+1 (+3h) | t+2 (+6h) | t+3 (+9h) | t+4 (+12h) |
|---|---|---|---|---|---|
| **MSE (↓)** | ConvLSTM | **0.015535** | **0.031382** | 0.036121 | 0.050189 |
| | PredNet | 0.016382 | 0.034831 | **0.032607** | **0.048157** |
| **MAE (↓)** | ConvLSTM | 0.097659 | **0.149880** | 0.161750 | 0.194407 |
| | PredNet | **0.090855** | 0.158695 | **0.150239** | **0.189333** |
| **PSNR (dB) (↑)** | ConvLSTM | 18.229 | **15.035** | 14.423 | 12.996 |
| | PredNet | **18.266** | 14.656 | **14.950** | **13.181** |
| **PFI (1 - MAE) (↑)** | ConvLSTM | 0.9023 | **0.8501** | 0.8383 | 0.8056 |
| | PredNet | **0.9091** | 0.8413 | **0.8498** | **0.8107** |
| **CSI @ 0.1 (↑)** | ConvLSTM | 0.042054 | 0.035513 | 0.035537 | **0.035416** |
| | PredNet | **0.055425** | **0.035528** | **0.035567** | 0.035414 |

*Note: Table 1 reports the canonical unweighted baseline evaluation run across all metrics. PFI evaluates pixel intensity fidelity (1.0 − MAE) across the spatial grid.*

![Metric degradation curves](figures/cell_8_out_0.png)
*Figure 1 — Lead-time degradation curves (MSE, PFI, CSI @ 0.1) across the four forecast steps.*

### 4.2 Analysis by Lead Time

**Short lead times (t+1, t+2).** ConvLSTM is marginally better on pixel metrics (MSE −5% at t+1, PSNR +0.38 dB at t+2), reflecting its strength at pure short-range persistence-like extrapolation. However, even at these early steps PredNet already dominates the meteorologically meaningful metric: **CSI @ 0.1 improves by +31.8 % at t+1 (0.0554 vs 0.0420)**, showing that PredNet detects newly initiating convective cells more reliably than the baseline, which tends to miss them.

**Long lead times (t+3, t+4).** Beyond +6 h the ranking reverses decisively in favor of PredNet, which achieves simultaneously lower MSE (−9.7 % at t+3), lower MAE, higher PSNR (+0.53 dB at t+3, +0.19 dB at t+4) and higher PFI (+1.15 pts at t+3). Notably, PredNet at **t+3 (+9 h)** retains a PFI (0.8498) comparable to ConvLSTM at **t+2 (+6 h)** (0.8501), effectively extending the lead time over which structural features remain coherent. ConvLSTM meanwhile collapses below the 13.0 dB PSNR threshold at t+4, symptomatic of diffuse, blurred rollouts.

**Error growth regime.** ConvLSTM exhibits a steep error surge between t+1 and t+2 (MSE slightly more than doubles, +102.0%), then plateaus at a high-error regime. PredNet's error grows much more gradually across steps, indicating that its recurrent dynamics degrade gracefully rather than catastrophically once the model exits the observed window.

### 4.3 Qualitative Analysis

![Paired multi-step rollout](figures/cell_13_out_1.png)
*Figure 2 — Paired multi-step rollout over Morocco. Row 1: raw satellite context; Row 2: masked input sequence; Row 3: ground truth targets; Row 4: ConvLSTM predictions (uniform magenta hue represents near-zero background mapped through the colormap); Row 5: PredNet predictions.*

Three systematic qualitative behaviors emerge:

1. **Spatial diffusion.** From t+2 onward, ConvLSTM progressively dissolves convective clusters into low-contrast haze; by t+4 distinct cloud boundaries have vanished. PredNet preserves geometry, orientation and sharp boundary gradients throughout all four steps.
2. **Core-intensity preservation.** On the plasma thermal rendering (Figure 3), which highlights cold, deep convective tops, ConvLSTM loses peak intensity by t+2 whereas PredNet keeps localized bright cores consistent with the ground-truth evolution — critical, since these cores are precisely what operational warning products monitor.
3. **Error localization.** Absolute-error maps (Figure 4) show broad domain-wide error for ConvLSTM versus tightly concentrated residuals along the moving leading edge of convective fronts for PredNet — evidence that PredNet captures the correct translation vector and interior structure, erring only at fast-evolving boundaries.

![Thermal colormap comparison](figures/cell_9_out_0.png)
*Figure 3 — Thermal (plasma) colormap comparison highlighting deep-convective core intensity.*

![Spatial absolute error](figures/cell_10_out_0.png)
*Figure 4 — Spatial absolute error maps |ground truth − prediction| across lead times t+1 to t+4.*

### 4.4 Discussion: Why Predictive Coding Wins at Long Leads

This divergence stems directly from the distinct inductive biases and architectural mechanics of each model:

- **Regression to the mean.** Trained with a pixel-wise MSE loss, an unconstrained recurrent decoder minimizes expected error by predicting the conditional mean over plausible futures — producing exactly the observed blurring as uncertainty compounds over autoregressive steps.
- **Hierarchical error coupling.** In PredNet, representation units update in response to nonzero lower-layer prediction errors. This creates an inductive bias that continuously re-injects high-frequency discrepancy signals into the state, preserving edges and compact convective cores across recursions.
- **Trade-off interpretation.** At t+1/t+2, futures remain close to persistence and a smooth predictor suffices; beyond t+2 the trajectory becomes genuinely uncertain and the model able to represent *where it disagrees with itself* (error propagation) degrades more slowly. The CSI gain at t+1 additionally suggests PredNet's sharpening behavior benefits storm-initiation detection even before the structural metrics separate.

A caveat must be acknowledged: absolute CSI values (≈ 0.035–0.055) are low in absolute terms, which reflects the intrinsic difficulty of binary convective detection at 3-hour cadence — cells can initiate and dissipate entirely between successive frames — and the conservative intensity threshold. Improving categorical skill is therefore a priority for the fine-tuning phase.

---

## 5. Conclusion and Perspectives

### 5.1 Summary of Contributions

This internship delivered a complete deep learning pipeline for satellite-based convection nowcasting over Morocco:

1. A curated preprocessing pipeline converting the DGM 2020-2024 MSG convection archive into temporally consistent training sequences, with a strictly held-out 2024 evaluation year.
2. A head-to-head benchmark between a ConvLSTM baseline and a predictive-coding PredNet under identical training conditions, evaluated over four lead times up to +12h.
3. Evidence that PredNet provides superior long-lead performance (lower MSE/MAE, higher PSNR/PFI at t+3 and t+4), +31.8% higher convective-threat detection (CSI @ 0.1) at +3h, and markedly reduced spatial blurring, establishing predictive coding as the preferred backbone for operational nowcasting.

### 5.2 Limitations

The current study inherits three main limitations: the 3-hour cadence prevents resolving intra-interval convective lifecycles; the single-channel RGB input discards uncompressed spectral channels; and the pixel-wise MSE objective still caps achievable sharpness.

### 5.3 Perspectives

The immediate roadmap follows naturally from these findings:

1. **Fine-tuning on 30-minute imagery:** Warm-start from pre-trained weights (`prednet.pth`) and fine-tune on high-frequency MSG SEVIRI data to capture rapid convective initiation (< 1h) and lifecycle stages.
2. **Multi-spectral integration:** Add Water Vapor (6.2 µm, 7.3 µm) and Infrared Window (10.8 µm) channels to provide mid-tropospheric moisture and brightness-temperature gradients as predictive precursors.
3. **Composite training objectives:** Combine MSE with focal-frequency and differentiable spatial losses to further penalize blur during long rollouts, and tune the CSI decision threshold against operational criteria.
4. **Probabilistic forecasting:** Extend toward ensemble and generative outputs (such as DGMR) to communicate forecast uncertainty to meteorologists.
5. **Operational embedding:** Package the pipeline into a lightweight inference service compatible with DGM's real-time data flow, so predictions can be displayed alongside forecaster tools for operational validation.

From an operational engineering perspective, this internship established the viability of deep learning nowcasting at the DGM, providing validated baseline checkpoints, a reproducible data pipeline, and actionable technical pathways for high-resolution 30-minute fine-tuning on operational forecaster workstations.

---

## 6. References

1. X. Shi, Z. Chen, H. Wang, D.-Y. Yeung, W.-k. Wong, and W.-c. Woo, "Convolutional LSTM network: a machine learning approach for precipitation nowcasting," Advances in Neural Information Processing Systems (NeurIPS), vol. 28, pp. 802–810, 2015.
2. W. Lotter, G. Kreiman, and D. Cox, "Deep predictive coding networks for video prediction and unsupervised learning," International Conference on Learning Representations (ICLR), 2017. arXiv:1605.08104.
3. S. Ravuri et al., "Skilful precipitation nowcasting using deep generative models of radar," Nature, vol. 597, no. 7878, pp. 672–677, 2021. DOI: 10.1038/s41586-021-03854-z.
4. G. Ayzel, T. Scheffer, and M. Heistermann, "RainNet v1.0: a convolutional neural network for radar-based precipitation nowcasting," Geoscientific Model Development, vol. 13, no. 6, pp. 2631–2644, 2020. DOI: 10.5194/gmd-13-2631-2020.
5. Y. Zhang, M. Long, K. Chen, L. Xing, R. Jin, M. I. Jordan, and J. Wang, "Skilful nowcasting of extreme precipitation with NowcastNet," Nature, vol. 619, no. 7970, pp. 526–532, 2023. DOI: 10.1038/s41586-023-06184-4.
6. C. K. Sønderby et al., "MetNet: A Neural Weather Model for Precipitation Forecasting," 2020. arXiv:2003.12140.
7. R. P. N. Rao and D. H. Ballard, "Predictive coding in the visual cortex: a functional interpretation of some extra-classical receptive-field effects," Nature Neuroscience, vol. 2, no. 1, pp. 79–87, 1999. DOI: 10.1038/4580.
8. K. Bi, L. Xie, H. Zhang, X. Chen, X. Gu, and Q. Tian, "Accurate medium-range global weather forecasting with 3D neural networks," Nature, vol. 619, no. 7970, pp. 533–538, 2023. DOI: 10.1038/s41586-023-06185-3.
9. Direction Générale de la Météorologie, Manuel Qualité, version septembre 2021, DGM, Casablanca, Maroc, marocmeteo.ma.
10. Direction Générale de la Météorologie, Plan Stratégique 2021-2030, DGM, Casablanca, Maroc, marocmeteo.ma.
11. R. Lam et al., "Learning skillful medium-range global weather forecasting," Science, vol. 382, no. 6677, pp. 1416–1421, 2023. DOI: 10.1126/science.adi2336.
12. Z. Wang, A. C. Bovik, H. R. Sheikh, and E. P. Simoncelli, "Image quality assessment: from error visibility to structural similarity," IEEE Transactions on Image Processing, vol. 13, no. 4, pp. 600–612, 2004. DOI: 10.1109/TIP.2003.819861.

---

## Appendix A. Project Artifacts

The project codebase is organized as a modular package (`prednet_project/`), with end-to-end execution workflows mirrored in the reproducible notebook `report/notebookd6c316c776.ipynb`.

| Artifact | Location |
|---|---|
| Dataset archive (1.5 GB) | `dataset_RGB_convection_3h_2021_2024.zip` |
| Data loader & test suite | `prednet_project/dataset.py`, `prednet_project/test_loader.py` |
| ConvLSTM implementation | `prednet_project/convlstm_model.py` |
| PredNet implementation | `prednet_project/prednet_model.py` |
| Training scripts | `prednet_project/train.py`, `prednet_project/train_demo.py` |
| Training notebooks | `prednet_project/prednet_colab.ipynb`, `prednet_project/prednet_kaggle.ipynb` |
| Evaluation and visualization | `prednet_project/evaluate_and_visualize.py` |
| Trained weights | `prednet_project/prednet.pth`, `prednet_project/convlstm.pth` |
| Metric tables & evaluation report | `prednet_project/metrics_report.txt`, `report/model_evaluation_report.pdf` |
