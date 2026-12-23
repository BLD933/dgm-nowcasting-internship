# From observation to prediction

Independent English, ten-minute visual internship defense for Mohammed BOULOUD, GIS Engineering (1SIG), EHTP × DGM, supervised by Dr. Badreddine ALAOUI. Academic year 2025/2026. The existing `../presentation/` is not modified or required at runtime.

Visual system: selected Swiss Modern direction, with Archivo headings, Nunito body text, white/black surfaces and a restrained red accent. Font files and SIL Open Font License notices are bundled under `assets/fonts/`; no font service is required at runtime. The presentation now uses custom SVG diagrams for the observed-to-future image sequence, proportional acquisition cadence, split-before-windowing pipeline, recurrent-memory/error flow and conceptual resolution/detail tradeoff. These explain concepts and preserve evidence qualifications; none are forecast outputs or measured comparisons.

## Present and rehearse offline

From this directory run `python3 -m http.server 8001 --bind 127.0.0.1`.

- Audience: `http://127.0.0.1:8001/`
- Rehearsal notes: `http://127.0.0.1:8001/?notes`
- Audience print layout: `http://127.0.0.1:8001/?print-pdf`
- Separate slide and notes pages: `http://127.0.0.1:8001/?print-pdf&notes`

All resources are local. Direct file opening also works; a local server is recommended. Right/Space advances, Left returns, Esc/O opens overview, F enables fullscreen. No fragments or automatic advance. Reduced-motion disables transitions. Reveal core notes are not a speaker console: no timer or next-slide preview is bundled. Portrait screens letterbox; landscape is recommended.

For PDF export wait for the print layout, then open the browser print dialog. Use CSS-defined 1280×720 (16:9) landscape pages, no margins, background graphics on, browser headers/footers off. Audience layout contains ten slide pages; notes mode adds ten separate notes pages. No PDF or PowerPoint export is included.

## Story and speaking allocation

| Hash | Idea | Seconds |
| --- | --- | ---: |
| `#/opening` | From observation to prediction | 35 |
| `#/observe` | DGM context and project mission | 50 |
| `#/task` | Four input frames, four targets | 50 |
| `#/clock` | Irregular observation cadence | 75 |
| `#/pipeline` | Files become learning examples | 65 |
| `#/learners` | Memory versus prediction error | 70 |
| `#/benchmark` | Persistence as the accuracy reference | 95 |
| `#/compute` | Supporting T4 workload evidence | 65 |
| `#/contribution` | My memory challenge, response and outcome | 55 |
| `#/next` | Engineering lessons and next validation gate | 40 |
| **Total** | | **600** |

The deck uses explanatory visuals rather than generic cards: the sequence uses archive crops only to illustrate image format; cadence is drawn to elapsed-time scale; chronological windows stay within their partitions; model diagrams show conceptual information flow; the memory illustration is conceptual and not a measured before/after comparison. Satellite imagery is illustrative, not timestamp-matched forecast evidence.

The defense centers on internship learning through challenges. The firsthand example, confirmed by the student, is GPU memory failure → reduced image resolution → training ran without the previous memory failure. Visual inspection was performed, but no controlled numerical quality comparison between resolutions is claimed. Original image size, exact resizing sequence and quantitative quality preservation are not asserted. Saved T4 measurements and later data/evaluation audits are supporting artifacts, not proof of the student's personal troubleshooting sequence or authorship of every implementation detail. Rehearse toward 9–9½ minutes for delivery margin; the 600-second table is an allocation, not a measured rehearsal.

## Evidence boundaries

Sources, relative to `/home/bld/internship/`:

- `engineering_report_v2/outputs/dataset_audit.json`: raw and segmented entries; development/test frame counts; 3/3/18-hour ordinary acquisition gaps with further development gaps.
- `engineering_report_v2/code/nowcast/data.py`: lazy ZIP access, RGB resize and divide-by-255, chronological frame split before windows. Four input frames are the interface, not proof of effective use of all four: current model loops skip the last supplied context frame.
- `engineering_report_v2/code/REPORT_AUDIT.md`: weighted MSE uses weight 25 above target-pixel value 0.05, otherwise 1; no SSIM loss or calibrated-temperature threshold.
- `engineering_report_v2/outputs/eval_results.json`: 1,019 test windows, persistence only. Fixed-hour lead labels in that artifact are deliberately not used. Legacy learned evaluations differ in metric implementation, checkpoint provenance and scope; consolidated learned-model skill is unestablished.
- `engineering_report_v2/outputs/profile_results_t4.json`: saved T4 architecture-workload measurements, not trained-checkpoint service latency. Current `code/nowcast/profile.py` uses random inputs and new models, with a different schema. No inference precision or exact saved-harness reproducibility is asserted.
- `presentation/assets/figures/cell_13_out_1.png`: source of the copied raw RGB archive illustration; raw/segmented samples were not timestamp-joined.

No new training, evaluation, profiling, service integration or scientific validation is performed for this deck. Operational feed → inference → forecaster review remains proposed and unvalidated.
