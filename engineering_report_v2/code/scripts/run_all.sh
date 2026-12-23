#!/usr/bin/env bash
# Full pipeline. CPU steps run anywhere; the training steps need a GPU to be
# meaningful (a batch takes ~150-230 s on CPU, minutes-to-hours on a T4).
set -euo pipefail
cd "$(dirname "$0")/../.."          # engineering_report_v2/
PY="${PY:-.venv/bin/python}"
DEVICE="${DEVICE:-auto}"
# nowcast lives in code/; make it importable for `python -m nowcast.*`
export PYTHONPATH="$PWD/code${PYTHONPATH:+:$PYTHONPATH}"

echo "== 1/4  dataset audit =="
"$PY" code/scripts/audit_dataset.py

echo "== 2/4  self-checks =="
"$PY" code/tests/test_nowcast.py

echo "== 3/4  profile (latency + memory) =="
"$PY" -m nowcast.profile --device "$DEVICE" || echo "  (skipped: profiling needs a runnable device)"

echo "== 4/4  evaluate (requires trained checkpoints in outputs/) =="
if [[ -f outputs/convlstm.pth && -f outputs/prednet.pth ]]; then
  "$PY" -m nowcast.evaluate --full --device "$DEVICE"
else
  echo "  no checkpoints in outputs/ — train first:"
  echo "    $PY -m nowcast.train --model convlstm --epochs 5"
  echo "    $PY -m nowcast.train --model prednet  --epochs 10"
fi

echo
echo "outputs/ now holds:"
ls -1 outputs/ 2>/dev/null || echo "  (empty)"
