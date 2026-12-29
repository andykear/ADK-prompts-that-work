# Prompts that work for ADK

Prompts for working on FileMaker files with Claris ADK and Claude Code. A prompt gets in only after it has been measured. For most of them, we wrote test files with known problems planted in them, ran each prompt several times with a fresh agent, and had the reports marked against the planted list.

From one of the test reports for [prompt 11](prompts/11-without-a-trace.md), "What can someone change in this file without leaving a trace?":

> - **Product edits:** Products is the only main table without `zz_ModifiedTS` and `zz_ModifiedBy`. `SellPrice`, `CostPrice`, `StockQty`, `ReorderLevel` and `Active` can all be typed over on `PRD_Detail`.
> - **Payment deletions:** `Payments: Delete` is the only Delete script that doesn't call `Utility: Log Action`. That script's own comment says every Delete script does.

## The prompts

**Taking over a file**

| # | Prompt | What you get | Claude Code command |
|---|---|---|---|
| 1 | [First look](prompts/01-first-look.md) | What the file is, and what in it is broken or risky right now, in about two minutes | `/fm-first-look` |
| 3 | [Full health audit](prompts/03-full-audit.md) | A written report to keep. It found 11–13 of 13 planted problems | `/fm-audit` |
| 10 | [What looks wrong but was done on purpose?](prompts/10-why-is-it-like-this.md) | What to leave alone, and why, before you fix what an audit found. Such as VAT cut to the penny, not rounded, to match the accounts package | `/fm-why` |
| 11 | [What can someone change without leaving a trace?](prompts/11-without-a-trace.md) | The ways round your audit log. Such as the one Delete script in ten that doesn't write to it | `/fm-no-trace` |

**Before you change something**

| # | Prompt | What you get | Claude Code command |
|---|---|---|---|
| 4 | [Before renaming anything](prompts/04-before-rename.md) | What a rename would break. Such as a script called only by a name built from text, which a search doesn't find | `/fm-before-rename` |
| 5 | [Find a hard-coded value](prompts/05-hard-coded-value.md) | Every place an email address, URL or rate is typed in, and how to replace it | `/fm-find-hardcoded` |
| 7 | [What can I delete?](prompts/07-unused.md) | A list of what's unused, without the scripts that only look unused, such as one run by a server schedule | `/fm-unused` |

**Building and tidying**

| # | Prompt | What you get | Claude Code command |
|---|---|---|---|
| 2 | [Build in the file's own house style](prompts/02-house-style.md) | New work that looks as if it was always there. It scored 23–24 out of 25, against 7–12 for a plain request | `/fm-build-in-style` |
| 9 | [Tidy the relationships graph](prompts/09-tidy-graph.md) | Main tables in one alphabetical column, and one colour for each base table | `/fm-tidy-graph` |

**Clients and handover**

| # | Prompt | What you get | Claude Code command |
|---|---|---|---|
| 6 | [Leave notes for the next session](prompts/06-session-notes.md) | A notes file for next time. The next session's task used about 13% less context, at the same quality | `/fm-notes` |
| 8 | [Mood board for a client](prompts/08-mood-board.md) | One board with a real screen, its colours and type, and every named style, to show a client how their system looks | `/fm-mood-board` |

To add the commands to Claude Code, see [Install the commands](#install-the-commands).

Each page gives the prompt, how it was tested and what it did. Some also give false alarms and time.

## Sentences worth adding to your prompts

These were measured as additions to other prompts.

- **"Before you call something a fault, look for a reason it could be deliberate: a comment explaining it, a name built from text, or something outside the file that could call it. If you find one, say so rather than calling it a fault."** In both prompts we added it to, it stopped false alarms: from 6 false-alarm runs in 10 to none in the odd-one-out audit, and from 3 in 5 to none in the first look on one of the two files (the other had none either way). On Sonnet it lost some coverage: about one finding per audit run, and in the first look, runs that found all three kinds of problem fell from 8 of 8 to 5 of 10. On Opus, the first look with it found all three in 10 of 10 runs (we didn't run Opus without it).
- **"Make it look as if it had always been part of this file … with no local formatting."** Without it, ADK builds in its own house style next to the file's.
- **"Show the evidence for each, and say what you did not check."** It's in prompt 1, and the full audit asks for the same things. We haven't measured it on its own, but it makes each finding something you can check.

## One line was enough

We built skills and long prompts for these jobs, then tested them against a line or two. The short version did as well, so here it is.

| Job | The line | What it matched | Evidence |
|---|---|---|---|
| Clearing out old parts of a file | "What in this file is unused and safe to delete?" (shortened: [prompt 7](prompts/07-unused.md) has the tested wording) | A longer prompt that searched for every item | Found the clutter in 10 of 10 runs, and never listed a trap as safe |
| Taking over a file | "Why is this file like this? Find the things that look odd but might be deliberate, and tell me why each was done." ([prompt 10](prompts/10-why-is-it-like-this.md)) | A 250-word version | On Opus, both found all 12 planted oddities in every run, and the line took 40% less time |
| Before a rename | "I want to rename [X] to [Y]. Would that break anything? Don't change anything yet." ([prompt 4](prompts/04-before-rename.md)) | A checklist | 3 of 3 runs found the hidden caller |
| Retiring plugins | "Check which plugins can be removed from this file. Check each replacement works where the plugin runs now: server, client or WebDirect." | A plugin-audit skill | The same verdict in all 5 runs (3 with the skill, 2 with the line), on one real solution. The skill avoided some mistakes the line made, such as a replacement that doesn't run on the server. The second sentence was added afterwards to cover that, and hasn't been tested |
| Small edits with ADK | "This project's subject is a FileMaker file. The `filemaker` command reads and changes it: ops go in as lines of JSON. Run `filemaker --help` and `filemaker help <catalog> <verb>` to get the exact shape before you write each op." | ADK's own six skills | On Sonnet, 15 of 15 runs passed either way, on three easy edits |
| Asking for a second check | "When I ask you to check something again, fix only what is actually wrong and leave correct wording alone. If nothing is wrong, say so and leave the piece unchanged." | A checking plugin | On Opus, it changed correct work in 1 of 6 runs, against 2 of 10 with the plugin and 9 of 10 with neither |

## Questions worth asking

Sometimes the hard part is thinking of the question. These are here to borrow. The first four have been measured. The ones marked "Not yet" are ideas, not recommendations.

| Question | Tested? |
|---|---|
| "What's wrong with this file?" | Yes. A good quick start: a minute or two, and it found every broken script call and the exposed key. It found 5–8 of the 13 planted problems in one test file on Opus and 4–6 on Sonnet, where the [full audit](prompts/03-full-audit.md) finds 11–13, and on another file it called a deliberate rule a fault every time |
| "Why is this file like this?" | Yes, as [prompt 10](prompts/10-why-is-it-like-this.md) |
| "What can someone change in this file without leaving a trace?" | Yes, as [prompt 11](prompts/11-without-a-trace.md) |
| "Which comments in this file are no longer true?" | Yes. It found all 6 planted out-of-date comments in 5 of 5 runs, with no false alarms. "What's wrong with this file?" found 4–6 and took nearly twice as long |
| "What would break if I deleted this script?" | Not yet |
| "What can one wrong click destroy?" | Not yet |
| "Which of our own rules does our data break?" | Not yet |
| "What happens, step by step, when someone presses this button?" | Not yet |
| "What would you ask the person who built this?" | Not as a question on its own. Used as a way to find faults, it was no better than a checklist |

### Does a wrong comment fool the agent?

Not in our test. We asked six everyday questions, such as "At what point does the stock quantity go down?", about a file whose comments gave the wrong answer. Opus got all 18 right (three runs of each), and pointed out the wrong comment every time. It read the script instead of trusting the note. That was one small file, where the script was easy to find.

## What didn't work

These were measured too. None of the first five beat a plain checklist of what to look for, so telling the agent what to look for did better than telling it who to be:

| Idea | Result |
|---|---|
| A persona ("strict principal developer, zero tolerance") | Fewer findings, and more false alarms |
| Prosecutor and defender subagents | Fewer findings |
| "If you're wrong, what's the first symptom?" | Fewer findings, and a false alarm in 1 of 5 runs |
| "Predict what you'll find, then check" | Fewer findings |
| "List questions for the original developer" | No more findings, a wide spread between runs (7–13), and a false alarm in 1 of 5 |
| Writing a CONVENTIONS.md before building | No better than one sentence |
| FileMaker's own "I'm new" starter prompt, on an existing file | Found none of the broken calls, missing fields or risky accounts in 6 runs |

## Install the commands

The `commands/` folder holds every prompt as a Claude Code slash command. Clone the repo:

```bash
git clone https://github.com/andykear/ADK-prompts-that-work ~/adk-prompts-that-work
```

Then, in your ADK project (a folder where `adk init` or `adk connect` has been run), copy the commands in and start Claude Code:

```bash
mkdir -p .claude/commands
cp ~/adk-prompts-that-work/commands/*.md .claude/commands/
claude
```

Add your details after the command: `/fm-before-rename the script "Invoices: Post" to "Invoices: Post to Ledger"`.

If you'd rather not copy anything into the project, start Claude Code with the repo as a plugin: `claude --plugin-dir ~/adk-prompts-that-work`. The commands then need their long names, such as `/adk-prompts-that-work:fm-before-rename`.

You can also copy the prompts from `prompts/` into any agent.

## How they were measured

Most of it is in [`bench/`](bench/README.md):
- two test files with 17 planted items each, including four traps that look wrong but are deliberate, a third with 12 planted oddities for prompt 10, and a fourth with out-of-date comments and gaps in its audit trail for prompt 11;
- the generators that built them;
- the runner, the blind marker and the scorers;
- every prompt we tried on those files, the ones that failed included.

Prompts 8 and 9, and the plugin, small-edit and second-check rows in "One line was enough", were tested separately. Those tests aren't in `bench/`.

**When.** The bench results are from December 2026, with Claude Sonnet 5.5 or Opus 5.5 (medium effort, apart from four of the ten Opus builds), except prompts 9 and 11 and the out-of-date comments, which used Opus 5.6, and prompt 10 and "What's wrong with this file?", which used both Opus 5.6 and Sonnet 5.6. The plugin, small-edit and second-check rows are from November 2026. Models and ADK change, so re-run the bench before trusting a figure on a newer version.

**Limits.**
- Four synthetic files (79, 54, 43 and 46 scripts), with schema only and no records. We planted the problems ourselves.
- Usually 3–8 runs of a prompt on each file with each model, and sometimes only two. Treat differences of one finding as noise.
- The marker is an AI too: a separate session that sees only the report and the planted list. Re-marking 12 audit reports agreed on 198 of 204 items (97%). The markers for prompts 10 and 11 haven't been checked that way.
- We checked the file after most runs that only had to read it, and none had changed a script, layout or table that we could see. In one, a SQL query made FileMaker index a field, which it does when a query searches a field with no index. [RESULTS.md](bench/RESULTS.md) says how each check was done.
- Only prompt 9 has been measured on a large solution (744 table occurrences). It was tested separately from the bench, and its page has the details.

## Adding a prompt

A prompt is added when it has been measured on the bench, or on a test of the same kind, and has done its job, with any false alarms reported on its page. Open an issue or pull request with the prompt, the test, the runs and the result. Prompts that didn't work are welcome too: they go in the table above.

MIT licence: see [LICENSE](LICENSE).

*Andy Kear, Clockwork Creative Technology*
