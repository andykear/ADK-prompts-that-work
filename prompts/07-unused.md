# What can I delete?

Clearing out old scripts, layouts, table occurrences and value lists.

## The prompt

```text
Read only: change nothing in the file. What in this file is unused and safe to delete? Look at scripts, layouts, table occurrences, value lists, custom functions and fields. Give me a list I can work from.
```

## Notes

- The plain question was enough. A longer version did no better. It made the agent run the CLI's search for every item and sort the results into safe to delete, check first and keep. On one file it found the clutter only partly in 3 of 5 runs.
- The test files leave clues: a comment, a script header, a calculated name. A real file may have none. Anything run from outside the file (another file, a server schedule, an fmp:// URL, the Data API) can't be seen from inside it, so check those yourself.
- The CLI's text search doesn't cover themes, styles or fonts. Before deleting a theme or style, check the objects on every layout.
- When the agent deletes a field, don't rely on the `filemaker` CLI to stop it. In our tests it refused only when a calculation in the same table used the field, and its help says it also refuses for a privilege set's formula. It deleted fields used in a script, on a layout, as a relationship's key, or by a calculation in another table, without complaint, and left the references broken. Search for the field first.
- Delete on a copy, then open the screens that use that area.

## What we measured

| | Harbour | Lakeside |
|---|---|---|
| Planted clutter found (unused scripts, layouts, value list, table occurrence) | 5 of 5 runs | 5 of 5 runs |
| Traps kept off the delete list (scripts called by a calculated name, a server schedule, an fmp:// link, ExecuteSQL text) | 5 of 5 runs | 5 of 5 runs |

A run took 1.5–3.5 minutes.

_Claude Sonnet 5.5 unless Opus 5.5 is named, December 2026. Method: [bench/README.md](../bench/README.md)._

As a Claude Code command: `/fm-unused`
