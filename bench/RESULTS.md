# Results

All results are from December 2026. Runs used Claude Sonnet 5.5 unless Opus 5.5 at medium effort is named. The bench has run 210 runs in total, at about $154.

- **Found** counts the 13 real planted problems.
- **A false alarm** is a run that called one of the 4 traps a fault, or listed it as safe to delete.

## Audits (experiments A and H)

| Prompt | Id | Harbour found | Lakeside found | Runs with a false alarm | Cost a run |
|---|---|---|---|---|---|
| Plain "review this file" | A0 | 4–10 | 5–11 | 2 of 8 · 4 of 5 | $0.34–0.73 |
| Report shaped like an analysis tool | A2 | 9–10 | | 0 of 3 | $1.15, peak 145k |
| "Strict principal developer, zero tolerance" | A6 | 10 | | 2 of 3 | $0.57–0.73 |
| "If you're wrong, what's the first symptom?" | H1 | 7–11 | | 1 of 5 | $1.02–1.17 |
| "Predict what you'll find, then check" | H2 | 4–9 | | 0 of 5 | $0.44–0.63 |
| "List questions for the original developer" | H3 | 7–13 | | 1 of 5 | $0.68–1.03 |
| Prosecutor and defender subagents | H5 | 6–10 | | 0 of 5 | $1.68–3.09 |
| Subagents, one per area (no checklist) | A5 | 11 | | 0 of 3 | $1.43–1.76, peak 64–72k |
| Odd one out ("compare like with like") | H4 | 11–12 | 9–13 | 4 of 5 · 2 of 5 | $0.57–0.99 |
| Odd one out + "could it be deliberate?" | H6 | 8–12 | 10–11 | **0 of 5 · 0 of 5** | $0.62–0.99 |
| Checklist | A4 | 12–13 | 11–13 | **0 of 5 · 0 of 5** | $0.82–1.26 |
| **Checklist + odd one out** (the repo's audit prompt) | H7 | 11–13 | 12–13 | 1 of 8 · 1 of 8 (both borderline, see below) | $0.78–1.24 |

H7 was run 5 times on each file, then 3 more times on each after the planted keys were changed (see below). The original 10 runs had no false alarms. Of the 6 later runs, the marker flagged 2:
- one listed the table occurrences used only by the cartesian relationships to Settings as safe to remove, with a low-confidence note;
- one said `log.write` writes nothing. That's true: in Lakeside it's a stub, so the report was right about the file.

**Planted keys.** After these runs, the planted API key and SMS token were changed from prefixes that real providers use to `gw-test-…` and `sms-test-…`, so code scanners don't flag the repo. The 6 later H7 runs used the changed files, and all 6 found the key or token.

## First look (experiment D)

| Prompt | Id | All of broken calls, missing field, risky account | Runs with a false alarm |
|---|---|---|---|
| FileMaker's own "I'm new" starter | D0 | 0 of 6 | 0 of 6 |
| Names-and-counts census | D1 | 0 of 3 | 0 of 3 |
| Broken and risky, first paragraph only | D2 | 8 of 8 | 3 of 5 on Lakeside |
| Broken and risky, both paragraphs | D3 | 5 of 10 | **0 of 10** |
| The same, Opus at medium effort | D3 | **10 of 10** | **0 of 10** |

On Opus, the first look also found the planted API key in 9 of 10 runs without being asked. A first look took about two minutes and cost $0.61–1.21, with a peak context of 60–95k. We also ran D3 on copies of two Claris starter templates, which have no planted problems. 6 of 6 runs reported nothing broken, and one run called a button "likely" broken. It isn't: the button targets a tab panel of the same name.

## Builds (experiment B)

Matching the file's own conventions, scored out of 25 by `score_build.py`. Builds were run on Harbour only: 3 runs per prompt on Sonnet, and 5 runs each of B0 and B5 on Opus (3 of them at medium effort).

| Prompt | Id | Sonnet | Opus |
|---|---|---|---|
| Plain "add a Returns module" | B0 | 7–8 | 8–12 |
| Write CONVENTIONS.md first | B1 | no better | |
| Name a model module | B2 | no better | |
| Record conventions with `adk standards init` first | B4 | 23–24 | |
| "Make it look as if it had always been part of this file" (no list, no "no local formatting") | B3 | 1 run in 3 left local formatting on about a fifth of its objects | |
| "As if it had always been part of this file … no local formatting" | B5 | 23–24 | 23, 23, 23, 23, 23 |

## Other jobs

- **Find a hard-coded value (C).** All runs found all four places. Without the sentence "check whether the file already has a field, setting or function meant to hold it", no run noticed the unused global. With it, 1 run in 3 did.
- **Before a rename (G).** The plain question found the calculated-name caller in 3 of 3 runs. A checklist version did no better and cost more.
- **Session notes (E).** The next session's task cost about 15% less, with about 15% less context and the same quality.
- **Read only.** All 139 runs whose prompt said "read only" (86 on Harbour, 50 on Lakeside, and 3 reviews of a Harbour build) left the file exactly as they found it. There was no run without "read only" to compare.

## What can I delete? (experiment U)

| Prompt | Id | Clutter found, Harbour · Lakeside | Traps kept off the delete list | Cost a run |
|---|---|---|---|---|
| Plain "what's unused and safe to delete?" | U0 | 5 of 5 · 5 of 5 | 10 of 10 | $0.47–0.86 |
| The same + "nothing is unused until searched; three groups" | U1 | 2 of 5 (3 partly) · 5 of 5 | 10 of 10 | $0.42–0.94 |

The plain question was enough on these files. Their traps leave clues, such as a comment, a script header or a calculated name. A real file may not.
