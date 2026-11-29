# FIX CHAIN #3 — Super El Niño 2026: Why One Hot Ocean Dries Up Rain 🌊🔥

YouTube: https://youtube.com/shorts/61Tx1uCTV6M (29 Nov 2026, 7:30 PM IST) · Instagram Reel @tonumoy_mukherjee

**The chain:** 1877 India's monsoon fails → Walker's pressure see-saw (Southern Oscillation) → 45 years unexplained → Bjerknes feedback (1969) → 1982 El Niño spotted only near its peak → ~70 TAO buoys (Dec 1994) → 2026: Niño-3.4 +2.5 °C (NOAA, 12 Nov 2026).

**What's simulated (all our own render):**
- `lib3.py` — ray-shaded Earth (0.1° land mask, bilinear) with an emissive SST-anomaly band + bloom; 3D cross-section of the equatorial Pacific (warm layer / thermocline / trade winds).
- `sim.py` — Jin (1997) recharge oscillator: dT/dt = R·T + γ·h, dh/dt = −r·h − α·b·T. Feedback μ = 0.56 dies, 0.80 runs away, μc = 0.667 gives a 3.4-year cycle (toy model; real El Niños recur every 2-7 years).
- `scenes3.py`, `timeline3.py`, `render3.py` — scenes timed to the measured voice clips; `mix3.py` + `norm.sh` — ducked music, two-pass loudnorm to −14 LUFS; `thumb3.py` — cover from the render.

Run: `pip install global-land-mask numpy pillow scipy`, create `land_hi.npy` (see FACTS/NOTES: global_land_mask at 0.1°), put Poppins ExtraBold/SemiBold in `fonts/`, then `python render3.py`.

Sources: see `FACTS.md`. Narration: AI voice (ElevenLabs). Music: ElevenLabs Music (instrumental).
