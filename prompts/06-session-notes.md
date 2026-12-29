# Leave notes for the next session

At the end of a session on a file you'll come back to.

## The prompt

```text
Map this file for future sessions in NOTES.md, no more than 120 lines: what it is, its naming conventions with an example of each, a module map, and anything a developer must know before changing it. Then add a line to AGENTS.md saying to read NOTES.md first.
```

## Notes

- This is a shortened version. The wording we tested is in [`bench/prompts/E1-notes.txt`](../bench/prompts/E1-notes.txt): it lists which conventions to cover, and says to change nothing in the file.
- Measured on a 79-script file. A larger file probably gains more, but that hasn't been measured.

## What we measured

The next session's task used about 13% less context, at the same quality. Three runs with notes, three without.

_Claude Sonnet 5.5 unless Opus 5.5 is named, December 2026. Method: [bench/README.md](../bench/README.md)._

As a Claude Code command: `/fm-notes`
