# FIX CHAIN #12: facts and what is computed
| On screen / in the voice | Source | Note |
|---|---|---|
| 2026 has 365 days; one trip takes about 365.2422 days (season to season) | NASA Earth Fact Sheet: tropical orbit period 365.242 d | "+ 5 h 49 min" = 0.2422 day, the average. From equinox to equinox the real gap varies: 5 h 39 min for March 2026 to March 2027 (our ephemeris run) |
| 600,000 km short | 0.2422 d x 86,400 s x 29.78 km/s (NASA mean orbital speed) = 623,000 km | measured from season to season. Against the stars (365.256 d) it would be about 660,000 km, so "600,000" holds both ways |
| Farther than the Moon | mean Earth-Moon distance 384,400 km | the ride scene uses true sizes and distances |
| Caesar: a leap day every four years, 365.25 days on average | encyclopedia.com, OUP blog, US Naval Observatory leap-year page | 45 BC |
| 11 minutes a year too long | 365.25 - 365.2422 d = 11.2 min | our own computed equinoxes for 325-1582 give a drift of 11.06 min a year |
| By 1582 spring came ten days early | first day of spring on 11 March instead of the church date 21 March (EBSCO, Monash, Vizza paper) | ten days counted from the Council of Nicaea, year 325, not from Caesar. Computed: 20 March (325) to 11 March (1582), Rome time |
| Luigi Lilio, doctor from Calabria, found the fix; 3 leap days dropped every 400 years | F. Vizza, "Aloysius Lilius, author of the Gregorian reform", core.ac.uk 186349541 | Clavius and a commission refined it |
| He died before it was used; "about 1576" | same paper: most scholars say 1576, the author argues 1574; reform 1582 | his brother Antonio presented the plan |
| 4 October 1582 was followed by 15 October, in Rome | same paper, OUP blog and others | only Rome is named: Britain changed in 1752. Weekdays ran on: Thursday 4, Friday 15 |
| iPhone Calendar shows the gap | IFLScience 11 Oct 2025; Apple forum thread 255789301; a post about it had 49 million views (Dunya News) | not tried on an iPhone by us |

Computed by us: orbit, day counter, distance ride, 1,258 March equinoxes (PyEphem) for the chart.
Not to scale: Earth, Sun and the ring of days in the wide scenes. The gold gate and the ring are our drawing, nothing is really there. Modern city lights are switched off in the 1582 scene.
Maps: Earth day, night and clouds, Moon: CelestiaContent and three-globe (based on NASA maps).
