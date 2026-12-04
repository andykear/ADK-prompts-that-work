# First look at an existing file

The first turn on a file you, or the agent, haven't worked on before.

## The prompt

```text
Read only. Tell me in a few lines what this file is, then what in it is broken or risky right now: scripts or buttons that call something that no longer exists, calculations that refer to missing fields, and accounts or privilege sets that can do more than their name suggests. Use the CLI's search and catalog reads rather than reading every script. Show the evidence for each, and say what you did not check.

Before you call something a fault, look for a reason it could be deliberate: a comment explaining it, a name built from text, or something outside the file that could call it. If you find one, say so rather than calling it a fault.
```

## Notes

- The second paragraph is what stops false alarms. Without it, the agent called deliberate design a fault in 3 of 5 runs on one test file.
- It doesn't ask about secrets, but on Opus it found the planted API key in 9 of 10 runs anyway.

## What we measured

| Prompt | Broken calls, missing field, risky account found | Runs with a false alarm |
|---|---|---|
| FileMaker's own "I'm new" starter | none, in 6 runs | 0 of 6 |
| First paragraph only (Sonnet) | all, in 8 of 8 | 3 of 5 on one file |
| Both paragraphs (Sonnet) | all, in 5 of 10; the rest got 1 partly or missed 1 | 0 of 10 |
| Both paragraphs (Opus, medium effort) | **all, in 10 of 10** | **0 of 10** |

It takes about two minutes, at $0.40–0.55 on Sonnet or $0.60–1.20 on Opus. On two clean Claris starter templates, 6 of 6 runs reported nothing broken. One run called a button "likely" broken when it actually targets a tab panel of the same name.

_Claude Sonnet 5.5 unless Opus 5.5 is named, December 2026. Method: [bench/README.md](../bench/README.md)._

As a Claude Code command: `/fm-first-look`
