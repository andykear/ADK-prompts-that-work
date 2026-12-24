# Prompts that work for ADK

Prompts for working on FileMaker files with Claris ADK and Claude Code. A prompt gets in only after it has been measured. We wrote test files with known problems planted in them, ran each prompt several times with a fresh agent, and had the reports marked against the planted list.

| # | Job | Prompt | Claude Code command |
|---|---|---|---|
| 1 | First turn on an existing file | [First look](prompts/01-first-look.md) | `/fm-first-look` |
| 2 | Adding anything to an existing file | [Build in the file's own house style](prompts/02-house-style.md) | `/fm-build-in-style` |
| 3 | A thorough read-only review | [Full health audit](prompts/03-full-audit.md) | `/fm-audit` |
| 4 | Before renaming a script, field or layout | [Before renaming anything](prompts/04-before-rename.md) | `/fm-before-rename` |
| 5 | An email, URL or rate typed into several places | [Find a hard-coded value](prompts/05-hard-coded-value.md) | `/fm-find-hardcoded` |
| 6 | End of a session | [Leave notes for the next session](prompts/06-session-notes.md) | `/fm-notes` |
| 7 | Clearing out old scripts, layouts and table occurrences | [What can I delete?](prompts/07-unused.md) | `/fm-unused` |
| 8 | Showing a client how their system looks | [Mood board for a client](prompts/08-mood-board.md) | `/fm-mood-board` |
| 9 | A relationships graph nobody can find their way round | [Tidy the relationships graph](prompts/09-tidy-graph.md) | `/fm-tidy-graph` |

Each page gives the prompt, what it found, how often it raised false alarms, what it cost, and what it couldn't do.

## Sentences that work in any prompt

These were measured as additions to other prompts.

- **"Before you call something a fault, look for a reason it could be deliberate: a comment explaining it, a name built from text, or something outside the file that could call it. If you find one, say so rather than calling it a fault."** In both prompts we added it to, it stopped false alarms: from 6 false-alarm runs in 10 to none in the odd-one-out audit, and from 3 in 5 to none in the first look. On Sonnet it cost coverage: about one finding per audit run, and in the first look, runs that found all three kinds of problem fell from 8 of 8 to 5 of 10. On Opus, the first look with it found all three in 10 of 10 runs (we didn't run Opus without it).
- **"Make it look as if it had always been part of this file … with no local formatting."** Without it, ADK builds in its own house style next to the file's.
- **"Show the evidence for each, and say what you did not check."** In every prompt above. We haven't measured it on its own, but it makes each finding something you can check.

## What didn't work

These were measured too. None of them beat a plain checklist of what to look for, so telling the agent what to look for did better than telling it who to be:

| Idea | Result |
|---|---|
| A persona ("strict principal developer, zero tolerance") | No more findings, and more false alarms |
| Prosecutor and defender subagents | Fewer findings, at 2–3× the cost |
| "If you're wrong, what's the first symptom?" | Fewer findings, and a false alarm in 1 of 5 runs |
| "Predict what you'll find, then check" | Fewer findings |
| "List questions for the original developer" | No more findings, a wide spread between runs (7–13), and a false alarm in 1 of 5 |
| Writing a CONVENTIONS.md before building | No better than one sentence |
| FileMaker's own "I'm new" starter prompt, on an existing file | Found none of the broken calls, missing fields or risky accounts in 6 runs |

## Install the commands

The `commands/` folder holds every prompt as a Claude Code slash command. Clone the repo, then run Claude Code with it as a plugin:

```bash
git clone https://github.com/andykear/ADK-prompts-that-work ~/adk-prompts-that-work
claude --plugin-dir ~/adk-prompts-that-work
```

Run the commands inside an ADK project, meaning a folder where `adk init` or `adk connect` has been run. If two plugins share a command name, use the long form, `/adk-prompts-that-work:fm-first-look`. Add your details after the command: `/fm-before-rename the script "Invoices: Post" to "Invoices: Post to Ledger"`. You can also copy the prompts from `prompts/` into any agent.

## How they were measured

All of it is in [`bench/`](bench/README.md):
- two test files with 17 planted items each, including four traps that look wrong but are deliberate;
- the generators that built them;
- the runner, the blind marker and the scorers;
- every prompt we tried, the ones that failed included.

**When.** Every result is from December 2026, with Claude Sonnet 5.5 or Opus 5.5 (medium effort), except prompt 9, which used Opus 5.6. Models and ADK change, so re-run the bench before trusting a figure on a newer version.

**Limits.**
- Two synthetic files (79 and 54 scripts), with schema only and no records. We planted the problems ourselves.
- 2–5 runs per prompt variant on each file, so 3–13 runs per prompt in all. Treat differences of one finding as noise.
- The marker is a second model. Re-marking 12 reports agreed on 198 of 204 items (97%).
- Read-only runs were checked for changes to the file afterwards. None of them changed it.
- Only prompt 9 has been measured on a large solution (744 table occurrences). It was tested separately from the bench, and its page has the details.

## Adding a prompt

A prompt is added when it has been measured on the bench, or on a test of the same kind, and has done its job, with any false alarms reported on its page. Open an issue or pull request with the prompt, the test, the runs and the result. Prompts that didn't work are welcome too: they go in the table above.

MIT licence: see [LICENSE](LICENSE).

*Andy Kear, Clockwork Creative Technology*
