<script setup lang="ts">
// Every results slide, drawn from results.json. `view` picks the slide, `team` the team (view="team").
// The board and the jury table show one more row per click, last place first: set `clicks` in the
// slide's frontmatter to the number of teams.
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'
import data from '../results.json'

const props = defineProps<{ view: 'board' | 'questions' | 'efficiency' | 'team' | 'jury', team?: string }>()
const { $clicks } = useSlideContext()

const MAX = { correctness: 70, efficiency: 15, benchmark: 10, governance: 5 }
const LABEL = { correctness: 'Correctness', efficiency: 'Efficiency', benchmark: 'Own benchmark', governance: 'Governance' }
const COLOR = { correctness: '#543edc', efficiency: '#8f7bff', benchmark: '#cacdf9', governance: '#fc6b51' }
const JURY = { original: 'Original', daring: 'Daring', shown: 'Shown' }
const parts = Object.keys(MAX) as (keyof typeof MAX)[]

const ranked = computed(() => [...data.teams].sort((a, b) => b.score.total - a.score.total))
const juried = computed(() => [...data.teams].sort((a, b) => jury(b) - jury(a)))
const one = computed(() => data.teams.find(t => t.team === props.team) ?? data.teams[0])
const place = (t: any) => ranked.value.indexOf(t) + 1
const jury = (t: any) => Object.values(t.jury as Record<string, number>).reduce((a, b) => a + b, 0)
// Row i of n is visible once the clicks have counted up from the last place.
const shown = (i: number, n: number) => $clicks.value >= n - i
const minutes = (s: number) => `${Math.floor(s / 60)} min ${String(Math.round(s % 60)).padStart(2, '0')} s`
</script>

<template>
  <!-- Leaderboard: one stacked bar per team, out of 100 -->
  <div v-if="view === 'board'" class="rs-board">
    <div v-for="(t, i) in ranked" :key="t.team" class="rs-row" :class="{ hidden: !shown(i, ranked.length), first: i === 0 }">
      <div class="rs-place">{{ i + 1 }}</div>
      <div class="rs-name">{{ t.team }}</div>
      <div class="rs-bar">
        <div v-for="p in parts" :key="p" :style="{ width: t.score.points[p] + '%', background: COLOR[p] }" />
        <div class="rs-mark" :style="{ left: data.baseline.total + '%' }" />
      </div>
      <div class="rs-total">{{ t.score.total }}</div>
    </div>
    <div class="rs-legend">
      <span v-for="p in parts" :key="p"><i :style="{ background: COLOR[p] }" />{{ LABEL[p] }} ({{ MAX[p] }})</span>
      <span><i class="rs-mark-key" />Untouched baseline: {{ data.baseline.total }}</span>
    </div>
  </div>

  <!-- Correctness per question -->
  <table v-else-if="view === 'questions'" class="rs-q">
    <thead><tr><th>Question</th><th v-for="t in ranked" :key="t.team">{{ t.team }}</th></tr></thead>
    <tbody>
      <tr v-for="(label, q) in data.questions" :key="q">
        <td><b>{{ q }}</b> {{ label }}</td>
        <td v-for="t in ranked" :key="t.team" class="rs-cell" :style="{ background: `rgba(84, 62, 220, ${0.08 + 0.72 * (t.score.per_question[q] ?? 0)})`, color: (t.score.per_question[q] ?? 0) > 0.5 ? '#fff' : '#080635' }">
          {{ Math.round((t.score.per_question[q] ?? 0) * 100) }}%
        </td>
      </tr>
    </tbody>
  </table>

  <!-- Cost and time -->
  <table v-else-if="view === 'efficiency'">
    <thead><tr><th>Team</th><th>Cost of the run</th><th>Duration</th><th>Efficiency (15)</th></tr></thead>
    <tbody>
      <tr v-for="t in ranked" :key="t.team">
        <td><b>{{ t.team }}</b></td><td>${{ t.score.cost_usd?.toFixed(2) }}</td><td>{{ minutes(t.score.duration_s) }}</td><td>{{ t.score.points.efficiency }}</td>
      </tr>
    </tbody>
  </table>

  <!-- One team -->
  <div v-else-if="view === 'team'" class="rs-team">
    <div class="rs-team-left">
      <div class="rs-big">{{ one.score.total }}<small> / 100 · place {{ place(one) }}</small></div>
      <div v-for="p in parts" :key="p" class="rs-part">
        <span>{{ LABEL[p] }}</span>
        <div class="rs-bar thin"><div :style="{ width: (one.score.points[p] / MAX[p]) * 100 + '%', background: COLOR.correctness }" /></div>
        <b>{{ one.score.points[p] }}<small> / {{ MAX[p] }}</small></b>
      </div>
      <div class="rs-members">{{ one.members }}</div>
    </div>
    <div class="rs-team-right">
      <div class="rs-note"><div class="dm-eyebrow">THE CHANGE THAT MATTERED</div>{{ one.change }}</div>
      <div class="rs-note"><div class="dm-eyebrow">WHAT DID NOT WORK</div>{{ one.failed }}</div>
    </div>
  </div>

  <!-- Jury prize -->
  <table v-else-if="view === 'jury'" class="rs-jury">
    <thead><tr><th>Team</th><th v-for="l in JURY" :key="l">{{ l }}</th><th>Total (15)</th><th>What the jury noticed</th></tr></thead>
    <tbody>
      <tr v-for="(t, i) in juried" :key="t.team" :class="{ hidden: !shown(i, juried.length), first: i === 0 }">
        <td><b>{{ t.team }}</b></td>
        <td v-for="(l, k) in JURY" :key="k">{{ '●'.repeat(t.jury[k]) }}<span class="rs-off">{{ '●'.repeat(5 - t.jury[k]) }}</span></td>
        <td><b>{{ jury(t) }}</b></td><td>{{ t.jury_note }}</td>
      </tr>
    </tbody>
  </table>
</template>

<style scoped>
.hidden { visibility: hidden; }
.rs-board { margin-top: 1.2rem; }
.rs-row { display: grid; grid-template-columns: 2rem 7rem 1fr 4rem; align-items: center; gap: 0.8rem; margin: 0.7rem 0; font-size: 1.05rem; }
.rs-place { color: var(--dm-muted); font-weight: 700; }
.rs-name { font-weight: 700; color: var(--dm-navy); }
.rs-total { font-weight: 700; font-size: 1.3rem; text-align: right; color: var(--dm-navy); }
.rs-row.first .rs-name, .rs-row.first .rs-total { color: var(--dm-purple); }
.rs-bar { position: relative; display: flex; height: 1.7rem; background: var(--dm-gray); border-radius: 3px; overflow: hidden; }
.rs-bar.thin { height: 0.7rem; }
.rs-mark { position: absolute; top: 0; bottom: 0; width: 2px; background: var(--dm-navy); }
.rs-legend { display: flex; flex-wrap: wrap; gap: 1.2rem; margin-top: 1.6rem; font-size: 0.7rem; color: var(--dm-muted); }
.rs-legend i { display: inline-block; width: 0.7rem; height: 0.7rem; border-radius: 2px; margin-right: 0.35rem; vertical-align: -1px; }
.rs-legend .rs-mark-key { width: 2px; background: var(--dm-navy); }
.rs-q .rs-cell { text-align: center; font-weight: 700; border: 2px solid #fff; }
.rs-team { display: grid; grid-template-columns: 1fr 1fr; gap: 2.4rem; margin-top: 0.6rem; }
.rs-big { font-size: 3.2rem; font-weight: 700; color: var(--dm-purple); line-height: 1; margin-bottom: 1.4rem; }
.rs-big small { font-size: 0.95rem; color: var(--dm-muted); font-weight: 500; }
.rs-part { display: grid; grid-template-columns: 7.5rem 1fr 4.5rem; align-items: center; gap: 0.7rem; margin: 0.55rem 0; font-size: 0.85rem; }
.rs-part b { text-align: right; } .rs-part small { color: var(--dm-muted); font-weight: 500; }
.rs-members { margin-top: 1.4rem; font-size: 0.75rem; color: var(--dm-muted); }
.rs-note { background: var(--dm-card); border: 1px solid var(--dm-card-border); border-radius: 8px; padding: 0.9rem 1.1rem; margin-bottom: 1rem; font-size: 0.95rem; line-height: 1.45; }
.rs-jury td { vertical-align: middle; } .rs-jury td:nth-child(n+2):nth-child(-n+4) { color: var(--dm-purple); letter-spacing: 1px; white-space: nowrap; }
.rs-off { color: var(--dm-lavender); }
.rs-jury tr.first td:first-child { color: var(--dm-purple); }
</style>
