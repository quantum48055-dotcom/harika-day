# Blockers

| loop | blocker | alternative tried | fallback in use |
|---|---|---|---|
| 1 | download.blender.org blocked | pip bpy==5.3.1 | pip bpy (Blender 5.3.1 as a Python module) |
| 1 | Eevee headless: libEGL.so.1 missing | xvfb-run -a + Mesa | Eevee works under xvfb-run (Cycles CPU proxy not needed) |
| 1 | git tags + loop-NN branches refused by proxy (known from sibling runs) | — | kept loops recorded as SHAs in STATE.json kept_commits; push main only |
| 1 | Playwright browser download blocked (known from sibling runs) | — | static checks only |
