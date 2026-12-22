# Delimitation Bill 2026 Explained Simply (2 Dec 2026)

YouTube: https://youtube.com/shorts/S53EHgpuuQw · 74 s · EXPLAINER (AI narration)

A neutral, data-only explainer of India's Delimitation Bill (Constitution 132nd Amendment, Nov 2026): how Lok Sabha seats were split on the 1971 census, why the split was frozen, what the bill changes (every state ×1.5, state shares frozen until 2051, one-third of seats for women for 15 years), both stated views in equal cards, the status ladder (passed Lok Sabha 1 Dec 2026, not law yet) and what citizens can do.

## The maths
- New seats per state: `s_new = ceil(1.5 · s_old)` (PRS: odd counts round up, e.g. 25 → 38).
- Share of state i: `share_i = s_i / Σ s`. Multiplying every `s_i` by the same 1.5 leaves every share unchanged (up to the rounding of odd counts) — "same slice, bigger pie".
- Seats by population would instead set `s_i ∝ population_i`, which changes the shares.

## How it is drawn
- `map3d.py`: 3D extruded map of India with moderngl (EGL, llvmpipe). Each state is a prism whose height = its seats; earcut triangulation of the state polygons.
- `ui.py`: text, pills, parliament hemicycle (543 → ×1.5 seats), icons drawn in code.
- `render.py`: timeline driven by the narration word times (`timeline.json`); `python3 render.py 0 74` renders frames, `--sheet` makes a contact sheet.
- `frame0.py`, `thumb.py`: opening frame and cover.

## Data and sources
- State boundaries: [datameet/maps](https://github.com/datameet/maps) (`states_simpl.json` is a simplified copy), CC BY 2.5 IN, Survey of India based.
- PRS Legislative Research, "Delimitation Bills of November 2026: Issues for Consideration".
- Census of India 1971 (54.8 crore) and 2011 (121.1 crore).
- Lok Sabha votes: 17 Apr 2026 (131st Amendment, 298–230, defeated) and 1 Dec 2026 (132nd Amendment, 363–166). See `FACTS.md`.

Music: AI-generated (ElevenLabs Music). Narration: AI voice (ElevenLabs).
