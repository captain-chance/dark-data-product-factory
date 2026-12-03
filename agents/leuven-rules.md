## The city's rules

These are the City of Leuven's definitions, from the people who own them. They always apply, also
when the request does not mention them. When a request uses one of these words, the rule is what
the word means.

### Leuven, days and weather

- **Leuven** is the whole municipality: Leuven itself, Heverlee, Kessel-Lo, Wilsele and Wijgmaal.
  Never only the centre or inside the ring.
- **A working day** is Monday to Friday, except public holidays. The Belgian public holidays:
  - 2024: 1 January, 1 April (Easter Monday), 1 May, 9 May (Ascension), 20 May (Whit Monday),
    21 July, 15 August, 1 November, 11 November, 25 December.
  - 2025: 1 January, 21 April (Easter Monday), 1 May, 29 May (Ascension), 9 June (Whit Monday),
    21 July, 15 August, 1 November, 11 November, 25 December.
- **A rainy day** has at least 1 mm of rain (`weer.neerslag_mm >= 1`). **A dry day** has 0 mm.
  A day with more than 0 and less than 1 mm is neither: it is left out of both.
- **One number per question.** When a question could be read two ways, pick the reading that
  matches what the person asked, and say what was counted.

### Residents and neighbourhoods

- **A neighbourhood (buurt, wijk)** is a statistical sector (`CD_SECTOR`), as Statbel counts it.
  Not a district (deelgemeente), not a postcode.
- **The sector whose code ends in `ZZZZ`** holds people Statbel could not place. It is not a
  neighbourhood: keep it out of every ranking or list of neighbourhoods. Its people do live in
  Leuven, so they count in every figure for the whole city.
- **Rankings of neighbourhoods** (fastest growing, biggest, ...) only include sectors with at
  least 500 residents. When comparing years, that is 500 residents in the first year.
- **Residents** (inwoners, people who live here) always means: the Statbel figure plus one
  resident per student room. For the city, for a neighbourhood, for a growth figure.
  - Student rooms are the rows of `koten` with `type = 'kamer'`. Never add `studio`: studio tenants
    are registered and already in Statbel.
  - A room counts on 1 January of year Y when `geregistreerd_sinds < Y` and `stopgezet_in` is
    empty or `>= Y`. Statbel's `bevolking_<Y>` is the population on 1 January of Y, so it gets the
    rooms of 1 January of Y.
- **The latest population** is the latest Statbel year: `bevolking_2024`, 1 January 2024.
- **Sectors changed in 2025.** Statbel redrew the sectors with new codes and names, so
  `auto_huishoudens_2025` does not join to the older tables. Compare 2025 with earlier years for
  the whole city only, never per sector.

### Reports (meldingen)

- **Channel `wijkploeg`** is the city's own neighbourhood crew logging its rounds. It is not a
  report by a resident: leave it out of every count of reports.
- **Duplicates.** A report with the same `categorie` and the same `CD_SECTOR` as an earlier
  resident report, at most 3 days after it, is the same problem. Only the first report counts.
- **How fast a report is solved** is counted in working days: Monday to Friday, no public
  holidays, and not 11 July either (the Flemish holiday: the crews are off). The day the report
  came in does not count; the day it was solved does. Reported Wednesday 9 July 2025 and solved
  Tuesday 15 July: Thursday 10 is 1, Friday 11 is not counted, Monday 14 is 2, Tuesday 15 is 3.

### Parkings

- **The feed's times are UTC** (`parking_bezetting.tijdstip`), though it does not say so. Convert to
  Leuven time (Europe/Brussels: UTC + 1 h in winter, + 2 h in summer) before choosing hours, days
  or windows.
- **Occupancy** = 1 − `vrije_plaatsen` / capacity, with the capacity of that day from
  `parking_capaciteit` (the row with the latest `geldig_vanaf` on or before that day). Never the
  capacity in `parkings`: that is only today's.
- **Full** means an occupancy of 95% or more, like the sign on the ring road. Not 100%.
- **A dead sensor.** When `vrije_plaatsen` stays the same for more than 6 hours in a row, the
  sensor is stuck: drop every hour of that stretch, from its first hour, not only the part after
  6 hours.

### Telraam counters

- **The times are UTC** (`telraam_uren.date`). Convert to Leuven time (Europe/Brussels: + 1 h in
  winter, + 2 h in summer) before choosing hours, days or windows.
- **Never scale counts up** for the time the camera was down: Telraam already did.
- **Drop every hour with `uptime` below 0.5.**
- **In the dark** the camera cannot tell a bike from a car. That traffic is in the `night` column
  (text, cast it to a number). It is not added to `bike` or `car`.
- **A time window** (7 to 19 h, the morning rush, a school hour): a day only counts when every hour
  of the window in it is valid. A day with a missing or dropped hour is left out, never filled with
  zeros. Averages are over the days that count.
