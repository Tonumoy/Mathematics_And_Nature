# FIX CHAIN #8 · How Did a Tree Become a Cancer Drug? 🌲💊

YouTube Short: https://youtube.com/shorts/2M4xcmEW8ms · Instagram: https://www.instagram.com/reel/Dg-M6BETXIj/ · 58 s · 15 Dec 2026

Taxol (paclitaxel), a cancer drug, was first found in Pacific yew bark. Each fix made a new problem:

1. **Bark** — 10 kg of bark gives about 1 g of taxol, so one patient needed 3 to 6 old trees, and peeling the bark kills the tree.
2. **Needles** — they grow back; chemists turn a needle molecule (10-deacetylbaccatin III) into taxol, but it takes many slow, costly steps.
3. **Recipe** — a 2026 study moved 20+ yew genes into *Nicotiana benthamiana*, a fast-growing tobacco relative, whose leaves made taxol at about bark levels. Still a lab test, not a medicine yet.

The bark maths on screen:

    1 patient ≈ 2 g taxol,  yield 0.01%  →  2 g ÷ 0.0001 = 20 kg of bark

The molecule is real open data: PubChem CID 36314 (C47H51NO14, 113 atoms), posed in 3D with RDKit (ETKDG + MMFF) and drawn by our code.

| File | What it does |
|---|---|
| `edit.py` | final cut: one AI-made photoreal still per spoken line (slow push-ins, crossfades), plus our own overlays; renders 1080×1920 at 30 fps |
| `comp.py` | overlay kit: captions, bark maths card, fix-chain step rail, HUD, molecule panel from `taxol3d.json` |
| `tl.py` | timeline: voice word times → on-screen beats |
| `gl.py`, `scene.glsl`, `r3d.py` | first-cut GLSL yew/tobacco scene (v1, kept for reference) |
| `mix.py` | voice + music + SFX mix, sidechain ducking, two-pass loudnorm to −14 LUFS |
| `thumb.py`, `thumb2.py` | cover |
| `build2.sh` | render + mux |
| `FACTS.md` | every number with its source |
| `SEO.md` | title, description, tags, captions |

Images are AI-generated illustrations, not footage of these events. Voice and music: ElevenLabs. Image files and audio stems are not in the repo.

Source: Liang, Fan … Kampranis, "Complete biosynthesis and production of paclitaxel in a plant host", *Nature Chemical Biology* (2026), doi:10.1038/s41589-026-02376-x.
