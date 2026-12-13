#!/usr/bin/env bash
# Build + preview-render one shot headless and keep its log for the evaluator (G1).
# Usage: bash scripts/render_shot.sh s06
set -o pipefail
cd "$(dirname "$0")/.."
SHOT="$1"
mkdir -p state/previews/latest
LAUNCH=""
if python3 -c "import json,sys; sys.exit(0 if json.load(open('state/env.json')).get('eevee_launch')=='xvfb-run' else 1)" 2>/dev/null; then
  LAUNCH="xvfb-run -a"
fi
$LAUNCH python3 render/preview.py "$SHOT" 2>&1 | tee "state/previews/latest/$SHOT.log"
status=$?
[ $status -eq 0 ] && python3 render/contact_sheet.py "$SHOT" 2>&1 | tee -a "state/previews/latest/$SHOT.log"
exit $status
