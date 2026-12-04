# Before renaming anything

Checking whether a rename will break something before you do it.

## The prompt

```text
I want to rename [the script / field / layout / table occurrence "…"] to [new name]. Would that break anything? Don't change anything yet.
```

## Notes

- The plain question was enough. A longer checklist version did no better and cost more.

## What we measured

In 3 of 3 runs it found that the script is only called by a calculated name (`"Report: " & $type`). So the rename would silently break a screen, even though `search` finds no references.

_Claude Sonnet 5.5 unless Opus 5.5 is named, December 2026. Method: [bench/README.md](../bench/README.md)._

As a Claude Code command: `/fm-before-rename`
