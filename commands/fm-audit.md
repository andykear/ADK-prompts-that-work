---
description: "Full health audit. A thorough read-only review, written to a report you can keep."
argument-hint: "[details]"
---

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

Details from the user: $ARGUMENTS

If a detail in square brackets above is still missing and the task needs it, ask for it before starting.
