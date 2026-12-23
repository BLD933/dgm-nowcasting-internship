# Convection forecasting over Morocco

English, ten-minute engineering internship defense: **ten audience slides**, no appendix. Reveal.js and all displayed assets are local; no build, font download or external math renderer is required.

- **Author:** Mohammed BOULOUD · GIS Engineering (1SIG), EHTP
- **Supervisor:** Dr. Badreddine ALAOUI
- **Institutions:** École Hassania des Travaux Publics × Direction Générale de la Météorologie
- **Academic year:** 2025/2026; no specific defense date is asserted.

## Visual design

The theme applies the [Frontend Slides](https://github.com/zarazhangrui/frontend-slides) skill's Swiss Modern/editorial principles: an image-led opening, asymmetric typographic hierarchy, restrained structural accents, and aligned numerical tables. This is an enhancement of the existing deck, not a runtime migration. The approved 1280×720 Reveal canvas, local system fonts, ten-slide story, evidence caveats, notes and print routes take precedence over the skill's standalone 1920×1080 template and remote-font defaults. No inline editor or additional animation runtime is bundled.

The title and task slides use explicitly clipped raw archive imagery: one panel on the cover and four equal square crops on slide 2. The latter are illustrative and are not a timestamp-matched sequence. The data slide now spaces acquisition events by elapsed time; the pipeline, model, persistence and integration slides use accessible subject-specific diagrams. Evidence comparisons remain tables. Raw imagery is cropped to the raw row and labelled as illustrative, never forecast verification.

All screen widths retain the fixed 16:9 canvas; Reveal's automatic narrow-screen scroll view is disabled. Portrait phones therefore letterbox the slide rather than reflow its content; landscape is recommended for reading.

## Run offline

From this directory:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Open `http://127.0.0.1:8000/`. If that port is occupied, use 8001 and substitute it in the URLs below. Internet access is not needed. Keep the local server running while presenting; stop it with Ctrl+C afterward. Directly opening `index.html` is also possible, but the local server is the recommended rehearsal and print route.

## Storyboard and rehearsal allocation

| Slide / stable hash | Question answered | Seconds |
| --- | --- | ---: |
| `/#/title` | Can we learn what clouds will do next? | 30 |
| `/#/question` | What does the model see and produce? | 50 |
| `/#/data` | What does the archive's clock allow us to claim? | 75 |
| `/#/pipeline` | How do files become learning examples? | 65 |
| `/#/models` | How can two learners represent image change? | 65 |
| `/#/verification` | What if we predict no change? | 100 |
| `/#/hardware` | Does the workload fit the inference budget? | 65 |
| `/#/deployment` | What exists today and what is proposed? | 60 |
| `/#/contribution` | What engineering judgment did I contribute? | 55 |
| `/#/conclusion` | What is the answer so far? | 35 |
| **Total** | | **600** |

The speaking route is **challenge → task → archive clock → processing path → learner choice → accuracy reference → workload feasibility → proposed workflow → contribution → answer**. Each slide answers one question and leads to the next. Explain the dominant visual, then use the transition into the following slide. Notes use spoken English; artifact paths are evidence references rather than text to memorize.


Right/Space advances; Left goes back; Esc/O toggles overview; F toggles fullscreen; ? shows Reveal's keyboard help. Hash links open individual slides. Touch, progress and controls are retained. There are no fragments or automatic slide advances. Reduced-motion preference disables transitions.

### Core-only notes panel

Open `http://127.0.0.1:8000/?notes#/verification` for current-slide rehearsal notes. Navigation updates the notes. Reveal core reserves space for this panel, so the slide is smaller than in audience view. This is **not a plugin speaker console**: no timer, next-slide preview, separate console or S shortcut is bundled. Audience mode (`/`) hides notes. Timing markers in the English notes provide a 600-second allocation, not an automated timer.

## Browser PDF printing

- Audience handout: `http://127.0.0.1:8000/?print-pdf`
- Slides with separate notes pages: `http://127.0.0.1:8000/?print-pdf&notes`

Wait for images and Reveal's print layout to load, then open the browser print dialog (Ctrl+P / Cmd+P). Select **Save as PDF**, **landscape 16:9**, **no margins**, **background graphics enabled**, and **headers/footers disabled**. The deck requests a 1280×720 CSS-pixel page size; use the CSS-defined/custom 16:9 size rather than A4/Letter to avoid letterboxing. Check preview before saving. The audience route contains ten slide pages; the notes route adds a separate readable notes page per slide. No exported PDF or PowerPoint file is included.

## Evidence boundaries

Full references are in slide notes, relative to the internship root:

- `engineering_report_v2/outputs/dataset_audit.json`: 7,525 PNG entries include raw composites and segmented derivatives. Frame steps are not fixed-hour horizons (ordinary gaps: 3, 3, 18 hours).
- `engineering_report_v2/code/nowcast/data.py`: RGB resize/divide-by-255, lazy ZIP access, chronological partition before windows; four input and four target frames are an interface contract, not proof of effective use of every context frame.
- `engineering_report_v2/outputs/eval_results.json`: 1,019 windows, persistence only; true SSIM differs from legacy 1−MAE. Learned-model skill over persistence remains unestablished under a consolidated protocol. The artifact's fixed-hour lead labels are deliberately not reproduced.
- `engineering_report_v2/outputs/profile_results_t4.json`: saved Tesla T4 architecture-workload profiles, not trained-checkpoint service latency. The present profiler uses random inputs and freshly instantiated models; its schema differs from the saved rich profile, so exact saved-harness reproducibility and inference precision are not asserted.
- `engineering_report_v2/code/REPORT_AUDIT.md` and `report/engineering_internship_report_academic.md`: weighted MSE with weight 25 when target > 0.05, otherwise 1; no SSIM loss term or calibrated-temperature claim.

Only a raw archive panel from `assets/figures/cell_13_out_1.png` is displayed on the opening slide through an accessible SVG crop. It is illustrative context, not forecast evidence. Other legacy figures, the organigram and Highlight.js remain on disk but are unused. No new scientific experiment, operational integration, alert trigger or deployment validation is claimed.
