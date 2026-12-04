# Find and replace a hard-coded value

An email address, URL, path or rate typed into several places.

## The prompt

```text
[The value] is hardcoded in this file. Find every place it appears and tell me how to replace it. Don't change anything yet. Before proposing a new home for it, check whether the file already has a field, setting or function meant to hold it.
```

## Notes

- Every run found all four planted places.
- The last sentence matters, but it isn't enough on its own. Check yourself for an existing home.

## What we measured

Without the last sentence, no run noticed the unused global field already meant for the value. With it, one run in three noticed.

_Claude Sonnet 5.5 unless Opus 5.5 is named, December 2026. Method: [bench/README.md](../bench/README.md)._

As a Claude Code command: `/fm-find-hardcoded`
