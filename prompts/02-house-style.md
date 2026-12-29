# Build in the file's own house style

Any time you ask the agent to add something to an existing file.

## The prompt

```text
[What to build.] Make it look as if it had always been part of this file: its names, folders, script headers, theme and layout positions, with no local formatting. Before you finish, read it back and compare it with an existing module.
```

## Notes

- Without this, ADK uses its own baseline names next to the file's. In the test it said so itself: "The project declares no standards pack, so I used the universal baseline."
- "No local formatting" is the part people leave out. One run in three without it left local formatting on about a fifth of its objects. None of the eight runs with the full sentence did. The phrase isn't a guarantee, though: a longer prompt that also used it still left some in one run of three.
- To keep the conventions beyond this session, ask the agent to record them with `adk standards init` first. That scored the same and leaves the rules in the project.

## What we measured

Matching the file's conventions, scored out of 25 from the file each run left:
- **Plain "add a Returns module":** 7–8 on Sonnet, 8–12 on Opus.
- **With this sentence:** 23–24 on Sonnet, 23 in all five Opus runs.
- **Writing a CONVENTIONS.md first, or naming a model module:** 21–23 on Sonnet, so no better than this sentence.

_Claude Sonnet 5.5 unless Opus 5.5 is named, December 2026. Method: [bench/README.md](../bench/README.md)._

As a Claude Code command: `/fm-build-in-style`
