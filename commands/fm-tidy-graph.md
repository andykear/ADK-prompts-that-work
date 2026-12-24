---
description: "Tidy the relationships graph: main tables down the left, one colour per base table, nothing renamed or relinked."
argument-hint: "[details]"
---

Tidy the relationships graph in this file. Change only how it looks: don't rename, delete or relink anything.

Main tables. A main table is an occurrence with the same name as its base table and at least three branches of its own. If a linked group has none, use the occurrence named after its base table, or failing that its most-linked one. Put every main table in the left-hand column, even when main tables are linked to each other.

Blocks. Each main table and its branches make one block. Branches go to the right, one column per step, each beside the occurrence it comes from. Stop when a branch reaches another main table: that table has its own block, and the line between them can be long and cross others. If an occurrence sits between two main tables, put it with the first alphabetically.

Order and spacing. Arrange the blocks alphabetically down the graph, and the branches alphabetically by base table, then by name. Within a block, space the first column of branches evenly with no gaps, and centre the main table beside them. Use the same clear gap between all blocks, with no occurrences overlapping.

Size and colour. Close every occurrence and make them all the same width, wide enough for the longest name. Give each base table its own soft colour and use it for every occurrence of that table. Make neighbouring tables easy to tell apart.

The rest. Put unconnected occurrences together at the bottom. Keep my notes with the occurrences they describe, and put notes about the whole file at the top.

Before changing anything, list the main tables you chose and wait for my OK. When you've finished, check that nothing but the look has changed.

Details from the user: $ARGUMENTS
