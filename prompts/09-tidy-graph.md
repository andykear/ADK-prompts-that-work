# Tidy the relationships graph

When the graph has grown for years and you can't find anything on it. It changes only how the graph looks, and it works on any graph, anchor-buoy or not.

## The prompt

```text
Tidy the relationships graph in this file. Change only how it looks: don't rename, delete or relink anything.

Main tables. A main table is an occurrence with the same name as its base table and at least three branches of its own. If a linked group has none, use the occurrence named after its base table, or failing that its most-linked one. Put every main table in the left-hand column, even when main tables are linked to each other.

Blocks. Each main table and its branches make one block. Branches go to the right, one column per step, each beside the occurrence it comes from. Stop when a branch reaches another main table: that table has its own block, and the line between them can be long and cross others. If an occurrence sits between two main tables, put it with the first alphabetically.

Order and spacing. Arrange the blocks alphabetically down the graph, and the branches alphabetically by base table, then by name. Within a block, space the first column of branches evenly with no gaps, and centre the main table beside them. Use the same clear gap between all blocks, with no occurrences overlapping.

Size and colour. Close every occurrence and make them all the same width, wide enough for the longest name. Give each base table its own soft colour and use it for every occurrence of that table. Make neighbouring tables easy to tell apart.

The rest. Put unconnected occurrences together at the bottom. Keep my notes with the occurrences they describe, and put notes about the whole file at the top.

Before changing anything, list the main tables you chose and wait for my OK. When you've finished, check that nothing but the look has changed.
```

## Notes

- Try it on a copy first. You can't undo the old layout once it's saved.
- Read the list of main tables before you give the OK, because it decides the whole layout. Two runs on the same file agreed on 31 main tables and differed on two borderline ones.
- The rules are a matter of taste, so change them to suit yours: the order, the colours, or what counts as a main table.
- Every occurrence is closed. If you open one, it will cover the ones below it.
- With around 100 base tables, some colours will look alike. Neighbouring tables should still be easy to tell apart.
- Links between two main tables become long lines down the left. That is the price of having every main table in one column.

## What we measured

We compared it with a plain "Tidy my relationship graph." on a working system with 744 occurrences and 714 relationships, two runs each:

| | Before | Plain prompt | This prompt |
|---|---|---|---|
| Overlapping occurrences | 5 | 0, 0 | 0, 0 |
| Different widths | 6 | 2, 5 | 1, 1 |
| Column positions | 66 | 12, 9 | 4, 7 |
| Base tables using more than one colour | 14 | 14, 14 | 0, 0 |
| Main tables in alphabetical order | no | no | yes |
| Crossing lines (estimated) | 665 | 234, 363 | 366, 360 |
| Time | | about 3 min | 4 to 5 min |

- **The plain prompt is good.** It straightens and closes everything, and keeps your existing order and colours. If that's all you want, use it.
- **This one is for finding things.** Each main table has its own block, in alphabetical order, and each base table keeps one colour across the whole graph.
- **Nothing else changed.** After every run we compared about 6,900 definitions with the original: relationships, fields, value lists, scripts and layouts. All of them matched.
- It also did the job on an anchor-buoy version of the same system, with 1,038 occurrences.
- **Not tested:** the test runs had nobody to answer, so they carried on without waiting for the OK.

Measured in December 2026 with Claude Opus 5.6 and ADK 0.19: five runs on two versions of one system.

As a Claude Code command: `/fm-tidy-graph`
