# SOURCE CODE #27: facts and what is simulated
| On screen / in the voice | Source | Note |
|---|---|---|
| Army ants can get stuck walking in a circle until they die of exhaustion | Delsuc 2003, PLoS Biology 1(2) e37, doi 10.1371/journal.pbio.0000037 (citing Schneirla 1944, 1971) | "Many will walk until they die": some circles do break up, as in the 1921 story |
| It starts when a group loses the main scent trail | same | our film shows one way: the front bends back onto its own trail |
| They are almost blind | arXiv 2112.15560 calls Eciton burchellii foragers "virtually blind"; Beebe also calls them blind | |
| Giant circle in a 1921 book: 1,200 feet around, about 2.5 hours a lap | William Beebe, Edge of the Jungle (1921), pp. 291-294, Project Gutenberg 25888 | 1,200 ft = 365.8 m. We read the page itself. The book is from 1921; he does not give the year he saw it |
| Longer than three football fields | 365.8 / 105 m = 3.48 pitches; 365.8 / 91.4 m = 4.0 American fields | true for both kinds of football |
| Still going the next day; one worn-out ant straggled off, several followed its scent, the rest left | same pages | "tired" = Beebe's "half dead". On the second morning only a thin line was left |
| Chance to turn left = L² / (L² + R²) | rule used in our own simulation, same family as Deneubourg's choice function (Goss et al. 1989, doi 10.1007/BF00462870; that work is on Argentine ants, not army ants) | we also add a tiny constant k = 0.02 to L and R |
| Smell on the path x1.0 to x1.5 | measured in our simulation, first lap after the circle closes | it levels off later, because scent also fades |

## What is real and what is ours
- Simulation: 600 ants (big swirl), 136 (path that bends back; a few that got lost are not drawn), 55 (thin tired circle). Each ant only feels scent on its left, ahead and right, keeps a little space and turns with its neighbours.
- Chosen by us: the front ant's bend, which ant steps out, how fast scent fades. The followers are not scripted.
- In the last scene the ant that steps out of the big swirl, and the few behind it, are drawn by hand.
- Ants are our own 3D model, simplified, not a scan of one species. Speeds are changed to fit the film. Notebook ants are not to scale.
- Ground texture: AI-generated image. Everything else on screen: our code.
