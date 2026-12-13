#!/usr/bin/env bash
# Harika's Day bootstrap: Blender (bpy), Eevee headless probe, ffmpeg, numpy/scipy.
# Writes tool versions + probe result to state/env.json. Target: < 5 min.
# Usage: bash scripts/bootstrap.sh
set -u
cd "$(dirname "$0")/.."
REPO_ROOT="$(pwd)"
BPY_VERSION="${BPY_VERSION:-5.3.1}"
LOG="/tmp/harika_bootstrap.log"
: > "$LOG"
t0=$(date +%s)

note() { echo "[bootstrap] $*" | tee -a "$LOG"; }

# 1. Blender. Official Linux build first; it is blocked on the loop machines, so fall back
#    to the pip bpy wheel (same Blender, runs as a Python module).
BLENDER_MODE="none"
if command -v blender >/dev/null 2>&1; then
  BLENDER_MODE="system-blender"
elif python3 -c "import bpy" >/dev/null 2>&1; then
  BLENDER_MODE="pip-bpy"
else
  if timeout 20 curl -sfI https://download.blender.org/release/ >/dev/null 2>&1; then
    note "download.blender.org reachable (official build not wired yet; using pip bpy anyway)"
  else
    note "download.blender.org unreachable -> pip bpy==$BPY_VERSION"
  fi
  if pip install --quiet --break-system-packages "bpy==$BPY_VERSION" >>"$LOG" 2>&1 \
     || pip install --quiet "bpy==$BPY_VERSION" >>"$LOG" 2>&1; then
    BLENDER_MODE="pip-bpy"
  fi
fi
note "blender mode: $BLENDER_MODE"

# 2. Python audio deps.
python3 -c "import numpy, scipy, PIL" >/dev/null 2>&1 || \
  pip install --quiet --break-system-packages numpy scipy pillow >>"$LOG" 2>&1 || \
  pip install --quiet numpy scipy pillow >>"$LOG" 2>&1

# 3. ffmpeg.
command -v ffmpeg >/dev/null 2>&1 || { (apt-get install -y -qq ffmpeg >>"$LOG" 2>&1) || note "ffmpeg missing"; }

# 4. Eevee headless probe: plain (EGL), then xvfb-run + Mesa, else Cycles CPU proxy.
PREVIEW_ENGINE="none"
EEVEE_LAUNCH=""
mkdir -p /tmp/harika_probe
if [ "$BLENDER_MODE" != "none" ]; then
  if timeout 120 python3 render/probe_eevee.py eevee /tmp/harika_probe/egl.png >>"$LOG" 2>&1 \
     && [ -s /tmp/harika_probe/egl.png ]; then
    PREVIEW_ENGINE="eevee"; EEVEE_LAUNCH="direct"
  elif command -v xvfb-run >/dev/null 2>&1 && \
       timeout 180 xvfb-run -a python3 render/probe_eevee.py eevee /tmp/harika_probe/xvfb.png >>"$LOG" 2>&1 \
       && [ -s /tmp/harika_probe/xvfb.png ]; then
    PREVIEW_ENGINE="eevee"; EEVEE_LAUNCH="xvfb-run"
  elif timeout 120 python3 render/probe_eevee.py cycles /tmp/harika_probe/cycles.png >>"$LOG" 2>&1 \
       && [ -s /tmp/harika_probe/cycles.png ]; then
    PREVIEW_ENGINE="cycles-proxy"; EEVEE_LAUNCH=""
  fi
fi
note "preview engine: $PREVIEW_ENGINE ${EEVEE_LAUNCH:+(launch: $EEVEE_LAUNCH)}"

t1=$(date +%s)
python3 - "$BLENDER_MODE" "$PREVIEW_ENGINE" "$EEVEE_LAUNCH" "$((t1 - t0))" <<'PY'
import json, platform, subprocess, sys, datetime
mode, engine, launch, secs = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])

def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception as exc:
        return f"unavailable ({exc.__class__.__name__})"

env = {
    "date_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    "python": platform.python_version(),
    "blender_mode": mode,
    "blender_version": run(["python3", "-c", "import bpy; print(bpy.app.version_string)"]),
    "preview_engine": engine,
    "eevee_launch": launch,
    "ffmpeg": run(["ffmpeg", "-version"]).splitlines()[0] if run(["ffmpeg", "-version"]) else "missing",
    "numpy": run(["python3", "-c", "import numpy; print(numpy.__version__)"]),
    "scipy": run(["python3", "-c", "import scipy; print(scipy.__version__)"]),
    "bootstrap_s": secs,
}
with open("state/env.json", "w") as fh:
    json.dump(env, fh, indent=2)
    fh.write("\n")
print(json.dumps(env, indent=2))
PY
[ "$BLENDER_MODE" != "none" ] && [ "$PREVIEW_ENGINE" != "none" ]
