---
theme: ./theme
title: Dark data factory, the results
layout: cover
tag: 'Results'
date: AI Academy
---

# The results

Capstone · AI Engineering Bootcamp

<!--
Template. Every number on these slides comes from results.json: fill that file and the slides follow.
One slide per team: copy the "ALFA" slide and change the team name in two places.
-->

---
layout: default
tag: 'The request'
---

# What the city was asked

<p style="font-size: 1.25rem; line-height: 1.5; max-width: 38rem; color: #080635">{{ request }}</p>

<table style="margin-top: 1.2rem">
  <tbody><tr v-for="(label, q) in questions" :key="q"><td style="width: 4rem"><b>{{ q }}</b></td><td>{{ label }}</td></tr></tbody>
</table>

<script setup>
import { request, questions } from './results.json'
</script>

<!--
Nobody had seen this request before the freeze. Read it out, then the questions.
-->

---
layout: default
tag: 'The score'
---

# Right answers are 70 of the 100 points

<svg class="dg" viewBox="0 0 860 120" style="margin-top: 1.6rem">
  <rect x="0" y="12" width="598" height="34" rx="2" class="dg-block"/>
  <text x="10" y="35" style="font-size: 16px; font-weight: 700; fill: #fff">70</text>
  <text x="0" y="68" class="dg-note" style="font-size: 13px">Correctness: within 0.5% of the right answer</text>
  <rect x="601" y="12" width="127" height="34" rx="2" class="dg-block-soft"/>
  <text x="611" y="35" style="font-size: 16px; font-weight: 700; fill: #080635">15</text>
  <text x="601" y="68" class="dg-note" style="font-size: 13px">Cost and time</text>
  <rect x="731" y="12" width="84" height="34" rx="2" class="dg-block-soft"/>
  <text x="741" y="35" style="font-size: 16px; font-weight: 700; fill: #080635">10</text>
  <text x="731" y="68" class="dg-note" style="font-size: 13px">Own cases</text>
  <rect x="818" y="12" width="40" height="34" rx="2" class="dg-block-soft"/>
  <text x="828" y="35" style="font-size: 16px; font-weight: 700; fill: #080635">5</text>
  <text x="858" y="88" text-anchor="end" class="dg-note" style="font-size: 13px">dbt project</text>
</svg>

One run per team, in the same pipeline, with nobody in the loop. The untouched baseline scores **{{ baseline.total }}**.

<script setup>
import { baseline } from './results.json'
</script>

<!--
A reminder of the rules before the numbers. Efficiency and governance only count as far as the answers are right.
-->

---
layout: default
tag: 'The answers'
---

# Which questions did the factories get right?

<Results view="questions" />

<!--
Per question, the share of its values within 0.5% of the right answer. Say which rule from the interviews each question needed.
-->

---
layout: default
tag: 'The run'
---

# What a run cost

<Results view="efficiency" />

<!--
Cost as OpenRouter measured it on the team's key, duration as GitHub measured it. Full marks at one cent and three minutes.
-->

---
layout: section
---

# The leaderboard

---
layout: default
tag: 'The leaderboard'
clicks: 3
---

# The leaderboard

<Results view="board" />

<!--
Set `clicks` to the number of teams. Each click shows one more team, last place first.
-->

---
layout: default
tag: 'ALFA'
---

# ALFA

<Results view="team" team="ALFA" />

<!--
The team tells its three-minute story on this slide: the change that mattered most, and one thing that did not work.
-->

---
layout: default
tag: 'BRAVO'
---

# BRAVO

<Results view="team" team="BRAVO" />

---
layout: default
tag: 'CHARLIE'
---

# CHARLIE

<Results view="team" team="CHARLIE" />

---
layout: section
---

# The jury prize

For the most original factory. Not part of the 100 points.

---
layout: default
tag: 'The jury prize'
---

# What the jury looked for

| | 1 | 5 |
|---|---|---|
| **Original** | Did what the README suggests | An idea no other team had |
| **Daring** | Edited the instructions | Changed how the line works: a tool, a station, work taken out of the model |
| **Shown** | "We think it helped" | A number or a trace that shows what it did |

Scored by the facilitators during the stories, 1 to 5 each. A factory can win this and lose the leaderboard.

---
layout: default
tag: 'The jury prize'
clicks: 3
---

# The jury prize

<Results view="jury" />

<!--
Set `clicks` to the number of teams. Last place first.
-->

---
layout: default
tag: 'Retro'
---

# What we saw

- One thing most teams did that worked.
- One thing most teams tried that did not.
- How well did your own benchmark predict your final score?

<!--
Fill these in during the final, from the diffs and the traces. The third one is a question to the room.
-->

---
layout: end
---

# Thank you
