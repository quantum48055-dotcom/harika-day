# chars/
Character factory (P1, loops 4–11): skeleton JSON → Skin modifier → armature → auto weights.

- `skeletons/<name>.json`: joints (pos, Skin radius, parent) + mirror list + optional `head_ball`
  (big round toon head joined to the body and weighted to the head bone).
- `factory.py`: `xvfb-run -a python3 chars/factory.py harika --turnaround` builds the body
  (Skin + Subsurf, scaled to height_m), Skin "Create Armature" (bones named after joints),
  bone-heat auto weights with a nearest-bone fallback, a deform check, and a 4-view turnaround.
  Writes `out/<name>_report.json` and `out/<name>_turnaround.png`.
- `proxies.py`: loop-3 gray proxies still used by shots until the factory characters replace them.
- Planned: faces.py (eyes, blinks, visemes, look-at), outfits.py, rigs.py (IK, tail chains).
