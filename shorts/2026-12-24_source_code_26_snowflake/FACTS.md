# SC#26 facts (checked 24 Dec 2026)
- Water molecules in ordinary ice sit in a six-sided lattice: Libbrecht (Caltech), https://www.its.caltech.edu/~atomic/snowcrystals/primer/primer-old.htm ; PBS NewsHour interview.
- A snow crystal starts as a tiny cloud droplet that freezes, then grows from water vapour (same primer: "not frozen raindrops").
- Corners stick out into moister air, so they grow faster (branching instability): Libbrecht, arXiv 1910.06389.
- Shape depends on temperature and humidity (Nakaya diagram): plates near -2 C, needles near -5 C, thin plates and stars near -15 C.
- Six arms match because they share the same changing conditions; each flake falls its own way, so flakes differ (Physics Today 71(2), 34).
- Growth picture: our own code of the published 2D model, J. Gravner and D. Griffeath, "Modeling snow crystal growth II", 2008: spreading, freezing, attachment, melting. One hero run: 14,970 steps, 43,627 ice cells.
- Dots = cells of the hex lattice. Rings = lines of equal freezing time. Colours = which setting ("weather") was on when the cell froze. Blue net = the vapour u saved from the same run, height = amount. Thin lines = paths down the vapour gradient; the dots moving on them are an illustration, not real speed.
- Code on screen is shortened: the real run also freezes part of the vapour directly, melts a little, and has extra rules for cells with 3 or more ice neighbours. beta is the real value used at that step (2.0, 1.9, 1.3, 2.4, 1.4, 2.0, 1.4).
- r(theta + 60) = r(theta): the model starts from a six-sided seed and has no randomness, so the arms match exactly. Real flakes match only roughly.
- 12 flakes on the page of figures, each from a different run.
- Equation: du/dt = D * laplacian(u), diffusion of water vapour.
- Everything on screen is drawn by code. No AI images. Music: ElevenLabs Music (AI).
## Added in v3 (24 Dec, trend research)
- "A letter from the sky": Ukichiro Nakaya's phrase. Cambridge obituary (J. Glaciology) and Nikon application note; Asia Research News words it "letters sent from heaven". First artificial snow crystal 12 March 1936, Hokkaido.
- "Now AI is learning to read them / from its shape, it estimates the weather it passed through": Nicolaou, ... Lamb, JGR: Machine Learning and Computation 3(5), 2026, doi 10.1029/2026JH001443, summary at arm.gov/research/highlights/1666. A diffusion model gives several plausible histories of temperature, pressure and humidity, about 8 hours back; ~25,000 images from one NASA campaign (2002); tested on the same day's data. These were ice crystals photographed in clouds, not snowflakes on the ground. So: "learning", "estimates".
- The frame jumping over the figures is an illustration; no AI model runs in this film.
- News this week, not used on screen: Hokkaido University, Communications Engineering, 21 Dec 2026: patterns also come from structures inside and behind the crystal.
- The golden page is our own design, not a historical document.
- Voice (Daniel, eleven_v4, one take, 345 credits): nine lines. "If one lands on you tonight, look closely" is an invitation, not a claim.
