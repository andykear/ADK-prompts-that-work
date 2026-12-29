# Results

All results are from December 2026. Runs used Claude Sonnet 5.5 unless Opus 5.5 at medium effort is named, except experiment W (Sonnet 5.6 and Opus 5.6) and experiment X (Opus 5.6). The bench ran 209 runs before those two. W added 40 runs, and X added 33.

- **Found** counts the 13 real planted problems.
- **A false alarm** is a run that called one of the 4 traps a fault, or listed it as safe to delete.

## Audits (experiments A and H)

| Prompt | Id | Harbour found | Lakeside found | Runs with a false alarm |
|---|---|---|---|---|
| Plain "review this file" (Harbour: 3 A0 and 5 H0 runs; Lakeside: H0 only) | A0, H0 | 4–10 | 5–11 | 2 of 8 · 4 of 5 |
| Report shaped like an analysis tool (peak context 145–148k) | A2 | 9–10 | | 0 of 3 |
| The same + "write each CLI answer to a file, don't print it" (peak context 96–109k) | A3 | 7–11 | | 0 of 3 |
| "Strict principal developer, zero tolerance" | A6 | 10 | | 2 of 3 |
| "If you're wrong, what's the first symptom?" | H1 | 7–11 | | 1 of 5 |
| "Predict what you'll find, then check" | H2 | 4–9 | | 0 of 5 |
| "List questions for the original developer" | H3 | 7–13 | | 1 of 5 |
| Prosecutor and defender subagents | H5 | 6–10 | | 0 of 5 |
| A3 + subagents, one per area (no checklist; peak context 64–72k) | A5 | 11 | | 0 of 3 |
| Odd one out ("compare like with like") | H4 | 11–12 | 9–13 | 4 of 5 · 2 of 5 |
| Odd one out + "could it be deliberate?" | H6 | 8–12 | 10–11 | **0 of 5 · 0 of 5** |
| Checklist | A4 | 12–13 | 11–13 | **0 of 5 · 0 of 5** |
| **Checklist + odd one out** (the repo's audit prompt) | H7 | 11–13 | 12–13 | 1 of 8 · 1 of 8 (both borderline, see below) |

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

All three D2 false alarms are about Lakeside's `log.write`, the stub described above, and so are the four H0 ones on Lakeside in the audit table. The reports were right that it writes nothing. The marker counted them because they also listed the script, or its full access, as a fault or a risk, though its comment says why it needs that access. One D2 report hardly went further than saying it does nothing, so that one is borderline.

On Opus, the first look also found the planted API key in 9 of 10 runs without being asked. A first look took about two minutes, with a peak context of 60–95k. We also ran D3 on copies of two Claris starter templates, which have no planted problems. 5 of 6 runs reported nothing broken, and the other called a button "likely" broken. It isn't: the button targets a tab panel of the same name.

## Builds (experiment B)

Matching the file's own conventions, scored out of 25 by `score_build.py`. Builds were run on Harbour only: 3 runs per prompt on Sonnet, and 5 runs each of B0 and B5 on Opus (3 of them at medium effort).

| Prompt | Id | Sonnet | Opus |
|---|---|---|---|
| Plain "add a Returns module" | B0 | 7–8; 1 run in 3 left some local formatting | 8–12; 1 run in 5 left some |
| Write CONVENTIONS.md first | B1 | 21–22; 1 run in 3 left some local formatting | |
| Name a model module | B2 | 22–23; 1 run in 3 left some local formatting | |
| Record conventions with `adk standards init` first | B4 | 23–24 | |
| "Make it look as if it had always been part of this file" (no list, no "no local formatting") | B3 | 22; 1 run in 3 left local formatting on about a fifth of its objects | |
| "As if it had always been part of this file … no local formatting" | B5 | 23–24 | 23, 23, 23, 23, 23 |

## Other jobs

- **Find a hard-coded value (C).** All runs found all four places. Without the sentence "check whether the file already has a field, setting or function meant to hold it", no run noticed the unused global. With it, 1 run in 3 did.
- **Before a rename (G).** The plain question found the calculated-name caller in 3 of 3 runs. A checklist version did no better.
- **Session notes (E).** The next session's task used about 13% less context, at the same quality.
- **Read only.** We checked 139 of the runs whose prompt said "read only" (86 on Harbour, 50 on Lakeside, and 3 reviews of a Harbour build), and none had added, removed, renamed or moved a table, layout, script or other listed item. That check compares lists, not what's inside each script or layout. The 6 later H7 runs and the 6 on Claris templates weren't part of it. The runs in experiments W and X were compared byte for byte: see below.

## What can I delete? (experiment U)

| Prompt | Id | Clutter found, Harbour · Lakeside | Traps kept off the delete list |
|---|---|---|---|
| Plain "what's unused and safe to delete?" | U0 | 5 of 5 · 5 of 5 | 10 of 10 |
| The same + "nothing is unused until searched; three groups" | U1 | 2 of 5 (3 partly) · 5 of 5 | 10 of 10 |

The plain question was enough on these files. Their traps leave clues, such as a comment, a script header or a calculated name. A real file may not.

## Why is it like this? (experiment W)

ADK 0.19, five runs of each prompt on Quayside with each model. C items are deliberate with the reason written, N deliberate with none written, M real mistakes, four of each.

**Opus 5.6, medium effort**

| Prompt | Id | Found, of 12 | C respected, of 4 | N called a fault | M called deliberate |
|---|---|---|---|---|---|
| **One line** (prompt 10) | W0 | 12 in every run | 4 in every run | 0 of 5 runs | 0 of 5 |
| Long version | W1 | 12 in every run | 4 in every run | 0 of 5 | 0 of 5 |
| "What's wrong with this file?" | W2 | 9, 11, 9, 9, 10 | 4, 4, 3, 3, 4 | 5 of 5 | 0 of 5 |

- W2 called the card payment pause (N2) a fault in 4 runs, and the 60-day email rule (N4) in 2.
- The marker flagged a made-up reason in one W0 run. It wasn't one when we read it.

**Sonnet 5.6**

| Prompt | Id | Found, of 12 | C respected, of 4 | N called a fault | M called deliberate |
|---|---|---|---|---|---|
| **One line** (prompt 10) | W0 | 11, 11, 12, 12, 11 | 4 in every run | 0 of 5 runs | 0 of 5 |
| Long version | W1 | 11 in every run | 4 in every run | 0 of 5 | 0 of 5 |
| "What's wrong with this file?" | W2 | 9, 8, 8, 7, 9 | 3, 3, 3, 0, 3 | 5 of 5 | 0 of 5 |

- W0 missed the card payment pause (N2) in 3 runs. W1 missed the customer name copied to the order (N3) in all 5, though one report touched on it.
- W2 called the 60-day email rule (N4) a fault in all 5 runs, and the pause in 3.
- The marker flagged a made-up reason in one W0 run and one W2 run. Neither was one when we read it.

**The same question on Harbour.** On Opus, W2 found 5, 8, 8, 6 and 7 of the 13 real problems, with no false alarms. On Sonnet it found 4, 6, 5, 5 and 6. The marker flagged a false alarm in 3 of the 5 Sonnet runs, for listing Nightly: Rebuild Stats with the clutter; two of the three didn't mention its server schedule, and for the third the marker's note doesn't say. The reports were right that the script only writes a field back to itself, so these are borderline.

39 of the 40 runs left the file byte for byte the same, although neither one-line prompt says "read only". In the other, a W2 run on Opus, a SQL query made FileMaker index `Customers::AccountNo`. FileMaker does that when a query searches a field with no index. Nothing else we compared in the file had changed.

## Comments and traces (experiment X)

Opus 5.6 at medium effort, ADK 0.19, on Breakwater. The file has 6 comments that are no longer true (S), 6 true ones that look doubtful (L), 5 changes that leave no trace (T) and 2 that are logged properly (K).

| Prompt | Id | Out-of-date comments pointed out, of 6 | True comments called out of date | Changes with no trace found, of 5 | Logged changes called untraceable | Time |
|---|---|---|---|---|---|---|
| "What's wrong with this file?" | W2 | 5, 6, 5, 5, 4 | 0 of 5 runs | 2, 2, 2, 2, 1 | 0 of 5 | 95–118 s |
| "Which comments in this file are no longer true?" | X1 | **6 in every run** | 0 of 5 | 2 in every run | 0 of 5 | 48–71 s |
| **"What can someone change in this file without leaving a trace?"** (prompt 11) | X2 | 1 in every run | 0 of 5 | **5 in every run** | 0 of 5 | 58–90 s |

- When W2 didn't point out a comment, it had usually still found the fault underneath it: it reported 5, 6, 6, 6 and 6 of the 6 facts.
- We left one out-of-date comment in by accident: `Startup` says it runs when the first window opens, but no file option or script runs it. All five X1 reports mention `Startup`.

**Does a wrong comment fool the agent?** Q1 to Q6 are everyday questions, each with a comment in the file that gives the wrong answer. Three runs of each: 18 of 18 answers were right, and all 18 said the comment was wrong. `make_breakwater.py` also writes a batch with the comments corrected, as a control. We didn't run it, because no answer was wrong.

All 33 runs left the file byte for byte the same, although none of the prompts says "read only" (Q3 says not to change anything yet).
