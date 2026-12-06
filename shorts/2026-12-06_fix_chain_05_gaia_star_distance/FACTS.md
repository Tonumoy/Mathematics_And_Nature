# FC#5 FACTS (checked 6 Dec 2026, primary sources)
- Gaia DR4 published 2 Dec 2026: 2,825,836,030 sources; 2,000,033,276 high-quality (gaia_source); 66 months of data; ~1.5 trillion observations. ESA Cosmos "Gaia DR4: Stars" https://www.cosmos.esa.int/web/gaia/dr4-stars
- "Two billion stars amounts to about 1 percent of the stars populating the Milky Way." ESA Gaia factsheet https://www.esa.int/esaSC/SEMBF8XLDMD_1_spk.html (also DR4 Stars page: >2 billion, ~1%).
- Gaia launched 19 Dec 2013 (ESA factsheet). Precision goal ~10 microarcsec for G 6-12, met (DR4 Stars page).
- Hipparcos: launched Aug 1989, ran Nov 1989-Mar 1993, catalogue 118,218 stars. ESA Hipparcos overview https://www.esa.int/Science_Exploration/Space_Science/Hipparcos_overview
- ESA analogy: Gaia ~ "diameter of a human hair at 1000 km"; Hipparcos ~ "a human hair at 20 km" (ESA factsheet). Script uses ONE scale (coin) instead, computed below.
- Bessel 1838: 61 Cygni parallax 0.314 +/- 0.020 arcsec (modern Gaia 0.28615). arXiv 2009.11913 "The First Stellar Parallaxes Revisited".
- COMPUTED (2 cm coin, 206,265 arcsec/rad): Jan->Jul jump of 61 Cyg = 2p = 0.628" -> coin at 6.6 km ("6 kilometres" = under, OK); Hipparcos ~1 mas -> coin at 4,125 km ("4,000 km"); Gaia ~10 microarcsec -> coin at 412,500 km ~ Earth-Moon distance 384,400 km ("coin on the Moon"). Hipparcos ~1 mas cross-checks ESA hair-at-20 km (0.7 mas).
- Jan vs Jul = opposite sides of Earth's orbit (baseline 2 AU). Twinkle = air turbulence (seeing ~1 arcsec on the ground).
- "Took centuries": Copernicus 1543 heliocentric -> parallax predicted -> first measured 1838.
- PICTURE: the spiral is OUR OWN 3D model of a Milky Way-like barred spiral (4 arms, bar), not Gaia's map; on screen/description say "model". Real Gaia stars (TAP query, gaiadr3/dr4 gaia_source) to be rendered for the final 1% bubble if the browser is allowed on gea.esac.esa.int.

## Build changes 6 Dec (independent review)
- Hipparcos link + 'December 2nd' line cut for length (74 s -> 59 s). 'see that coin on the Moon' re-voiced as 'measure a jump as small as a coin on the Moon' (Gaia's ~10 microarcsec is position/jump precision, not resolving a coin). Bessel card: 'Gaia 0.286 arcsec' without a year (value from a Gaia release cited in arXiv 2009.11913). 1% shown as '1 in 100 stars' spread across the disk, not a local bubble. On-screen label 'our 3D model of the galaxy' inside the safe box.
