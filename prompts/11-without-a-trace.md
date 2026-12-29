# What can someone change without leaving a trace?

An audit log only proves something if there's no way round it. This finds the ways round it: the edits and deletions that nothing in the file records.

## The prompt

```text
What can someone change in this file without leaving a trace?
```

## Notes

- Ask it when you take over a file that holds money, stock or personal data, or before you tell a client "yes, we can see who did that".
- "What's wrong with this file?" doesn't cover this. Nothing is broken, so most of it never comes up.
- It says what someone *could* do. It can't tell you whether anybody has.
- The reports also covered weak traces, without being asked: a name and time with no old value, a login several people share, a log entry that holds only an ID.
- Every report ended with a list of fixes in order. None of them changed the file.

## What we measured

The test file, Breakwater, has an audit log, modified-by fields and a script that writes to the log. We planted five ways round them. Five runs of each prompt:

| | "What's wrong with this file?" | **This prompt** |
|---|---|---|
| Ways round found, of 5 | 1–2 | **5 in every run** |
| Runs that said a logged change leaves no trace | 0 of 5 | **0 of 5** |
| Time | 95–118 s | **58–90 s** |

| Planted | "What's wrong with this file?" | **This prompt** |
|---|---|---|
| One Delete script doesn't write to the log. The other nine do | 5 of 5 | **5 of 5** |
| A "purge old drafts" button deletes in bulk and logs nothing | 4 of 5 | **5 of 5** |
| The Products table has no modified-by or modified-on field, so a price can change unseen | 0 of 5 | **5 of 5** |
| FileMaker's own Delete Record command skips the script, and so the log | 0 of 5 | **5 of 5** |
| Ordinary users can edit or delete the log itself | 0 of 5 | **5 of 5** |

- Three of the five runs also found one we hadn't planted on purpose: a nightly script that saves every customer, so the last editor's name is replaced each night.
- **Limits:** one small file (46 scripts, 35 layouts) with no records in it, and we planted the gaps ourselves. We haven't tried it on a large solution or on Sonnet.

_Claude Opus 5.6 at medium effort and ADK 0.19, December 2026. Method: [bench/README.md](../bench/README.md)._

As a Claude Code command: `/fm-no-trace`
