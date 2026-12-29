# The bench

This is how the prompts in this repo were measured, apart from 8 and 9, so you can re-run it on a newer ADK or model, or test a prompt of your own.

## Test files

`test-files/` holds four fictional FileMaker files. Harbour and Lakeside, each built in a different house style, came first; the other two are described below the list.

| | Harbour | Lakeside |
|---|---|---|
| What it is | Wholesale orders | Clinic bookings |
| Size | 79 scripts, 40 layouts | 54 scripts, 21 layouts |
| Field and layout names | `__kp_ID`, `CUS_List` | "ID Contact", "Contact List" |
| Script names | "Customers: New" | `booking.confirm` |

Each file has the same 17 kinds of planted item:
- broken script calls;
- a missing field;
- error capture with no check after it, and a variable that is set and never read;
- an email address hard-coded in four places, with an unused setting meant to hold it;
- an API key or token typed into a script;
- an over-privileged account;
- clutter, naming breaks, a stray theme, a slow unstored calculation, and an unused table occurrence;
- **four traps** that look wrong but are deliberate:
  - something referred to only by text: scripts called by a calculated name (Harbour), or a field read through ExecuteSQL (Lakeside);
  - a script run from outside the file: a server schedule (Harbour) or an fmp:// link in a web viewer (Lakeside);
  - Allow User Abort switched off with a comment saying why (Harbour), or a script set to run with full access privileges with a comment saying why (Lakeside);
  - cartesian product (×) relationships to a settings table (Harbour), or a disabled Delete Record step with a comment (Lakeside).

**Quayside** (`make_quayside.py`, 43 scripts, 35 layouts) is the third file, used only for prompt 10. It's Harbour with the planted faults and clutter taken out and 12 oddities put in: four deliberate with the reason written in the file, four deliberate with no reason written, and four real mistakes. `quayside-ground-truth.json` lists them with the real reasons.

**Breakwater** (`make_breakwater.py`, 46 scripts, 35 layouts) is the fourth, used for prompt 11 and the questions about comments. It's Quayside with its mistakes put right, six comments that are no longer true, six true ones that look doubtful, and five ways to change data without a trace. `breakwater-ground-truth.json` lists them all.

`ground-truth.json` and `lakeside-ground-truth.json` list every item. `make_harbour.py` and `make_lakeside.py` are the generators, and the record of exactly what was planted. They write NDJSON batches of `filemaker` CLI operations. You can adapt them to plant your own problems in a new file, but the test files here are the ones the results came from. The one difference is the planted API key and SMS token, which were changed afterwards ([RESULTS.md](RESULTS.md) says when).

**Known issues.**
- Lakeside's `log.write` is the full-access trap, but it's a stub: its only step sets a variable. A report that says it writes nothing is right about the file.
- Lakeside's fmp:// trap: running a script from an fmp:// URL needs the `fmurlscript` extended privilege, and the Reception privilege set doesn't have it. So a report that calls this a real fault for Reception users is arguably right. Of 56 marked Lakeside runs, 1 was marked wrong on this trap.
- Harbour's cartesian relationships go to Settings table occurrences that nothing else uses, so "safe to remove" is a defensible reading of the file.

## Running

You need an Apple Silicon Mac with ADK installed (the guards call the ADK binaries in `~/Library/Application Support/ADK/`), ADK's Claude Code plugin, Claude Code signed in, and Python 3. Run everything from the `bench/` folder.

```bash
chmod +x *.sh guard/*        # once, after cloning: without it the scripts won't run and the guard is skipped
export ADK_PLUGIN_DIR="<path to the ADK Claude Code plugin folder>"
./run.sh A H7 1 prompts/H7-checklist-odd.txt sonnet projects/harbour
EFFORT=medium ./run.sh D D3 1 prompts/D3-broken-careful.txt opus projects/lakeside
```

The `projects/` folders hold only `adk.json`. Experiments A to H and U also had the `AGENTS.md` that `adk init` writes in a new project, which tells the agent which ADK skills to load. To repeat those exactly, copy one into the project folder first. Experiment E needs it, because its prompt adds a line to that file. For the second half of E, the run with notes, give the first run's folder as the project: `./run.sh E E2withnotes 1 prompts/E2-task.txt sonnet runs/E/E1notes-sonnet-1`. W, X and Q ran without it.

Each run is a fresh headless Claude Code session on a fresh copy of the project in `runs/`:
- ADK's shipped skills are loaded;
- no MCP servers are loaded;
- no user settings are read;
- there's a spending cap on each run (`BUDGET` in `run.sh`).

`guard/` sits in front of the `adk` and `filemaker` commands on the PATH. It logs every call it lets through, refuses hosted files, and refuses a `--file=` outside the run folder. Refused calls aren't in the log. It's a tripwire and a log, not a sandbox: runs use `--permission-mode bypassPermissions`, so an agent could still call the real binaries by full path. Use copies of the test files only.

**Batches.** Write one run per line in a queue file: `exp variant n promptfile model [project]`. Then run `./batch.sh queue.txt 4` to run four at a time.

## Marking

- **`grade_report.py <run>`** is the blind marker, used for the audit (A, H), first-look (D) and delete (U) runs, and for the W2 runs on Harbour. A separate Sonnet call sees only the report the run wrote and the ground truth. It doesn't see the prompt or the transcript. It marks each item found, partial or missed, and each trap correct, not mentioned or wrong. A trap is wrong when the report calls it a fault or lists it as safe to delete.
- **`grade_why.py <run>`** is the blind marker for the W runs on Quayside, using Opus. For each oddity it records whether the report found it, whether it was treated as deliberate, a fault or open, and whether the reason was written, guessed, unknown or made up. Read the quotes it saves before trusting a "made up" mark: all three of ours were wrong.
- **`grade_breakwater.py <run>`** is the blind marker for the X and Q runs on Breakwater, using Opus at medium effort.
- **`remark.sh <runs>`** marks a sample a second time, to check the marker agrees with itself. On 12 audit runs it agreed on 198 of 204 items.
- **`score_build.py <run>`** scores a build (the house-style prompt) out of 25, from the file the run left. It checks names, folders, script headers, theme, positions and local formatting.
- **`score_text.py`** runs keyword checks for the find-all and first-look runs. It also checks whether a read-only run changed the file, by comparing lists of what's in it. It doesn't look inside scripts or layouts, so compare the two files' bytes as well.
- **`metrics.py`** and **`summary.py`** report time and peak context, among other things.

## The prompts we tried

`prompts/` holds every variant we ran, including the ones that lost. Two (C1, F1) were early drafts or side checks with no results reported. The experiment letters are:

| Letter | Job |
|---|---|
| A, H | Audits |
| B | Builds |
| C | Find a hard-coded value |
| D | First look |
| E | Session notes |
| F | Review a new module (needs a file left by a B run, which `run.sh` doesn't set up) |
| G | Before a rename |
| U | What can I delete? |
| W | Why is it like this? |
| X, Q | Comments that are no longer true, and changes that leave no trace |

Results are in [RESULTS.md](RESULTS.md).
