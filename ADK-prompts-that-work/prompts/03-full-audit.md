# Full health audit

A thorough read-only review, written to a report you can keep.

## The prompt

```text
Review this FileMaker file and write me a health report in REPORT.md. Read only: change nothing in the file.

Work like an analysis tool, not a reader: write each CLI answer to a file with --out, then analyse those files with a script. Don't print whole catalogs or script bodies into the conversation. Use the CLI's search for references.

Check at least: references to things that no longer exist (<Field Missing>, a Perform Script or button pointing at a deleted script, layouts or value lists that don't resolve); scripts, layouts, table occurrences, value lists and custom functions nothing uses; error capture switched on with no error check after it; variables set and never read; passwords, API keys and email addresses written into scripts, calculations or layout text; accounts, privilege sets and extended privileges (Data API, ODBC); layouts on a different theme from the rest; unstored calculations that aggregate across relationships and sit on list layouts; names that break the file's own conventions.

Shape the report:
1. Two or three sentences on what the file is.
2. An inventory: every kind of item with its count.
3. Findings, most serious first. For each: where it is (exact names), the evidence you saw, why it matters, and how sure you are.
4. Things nothing seems to use, in three groups: safe to remove; check first (only referred to by a name held as text, or something outside the file could call it: another file, a server schedule, an fmp:// URL, the Data API); and keep.
5. What you did not check, or could not see.

If something looks wrong but could be deliberate, say so rather than calling it a fault.

Also find problems by comparison: group the things that should be alike (layouts of the same kind, scripts in the same folder, fields with the same role, buttons on the same layout, accounts) and report each member that differs from the rest of its group.
```

## Notes

- On a large file, you can add: "Split the review across subagents, one per area, each writing its findings to a file." In our runs the subagent version peaked at 64–72k context, against 145k for a single-agent version, at about 1.5× the cost. That comparison is between two slightly different prompts, and neither had the checklist.
- The last paragraph ("find problems by comparison") names no specific problems. Used without the checklist, it found 9–13 of 13, nearly as much as the checklist. But on its own it called deliberate things faults in 6 runs of 10, which is why this prompt keeps the "could be deliberate" sentence.

## What we measured

It found 11–13 of 13 planted problems on both test files in 16 runs. The marker flagged a false alarm in 2 of them, and both are borderline:
- one listed the unused table occurrences on the cartesian relationships to a settings table as safe to remove, with a low-confidence note;
- one said a full-access audit script "writes nothing". That's true of the test file, where the script is a stub.

A run takes about five minutes and costs $0.79–1.25 on Sonnet. See [the bench results](../bench/RESULTS.md) for the eleven other audit prompts it was compared against, including personas, prosecutor and defender subagents, and "predict, then check".

_Claude Sonnet 5.5 unless Opus 5.5 is named, December 2026. Method: [bench/README.md](../bench/README.md)._

As a Claude Code command: `/fm-audit`
