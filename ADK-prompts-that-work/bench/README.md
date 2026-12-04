# The bench

This is how every prompt in this repo was measured, so you can re-run it on a newer ADK or model, or test a prompt of your own.

## Test files

`test-files/` holds two fictional FileMaker files, each built in a different house style.

| | Harbour | Lakeside |
|---|---|---|
| What it is | Wholesale orders | Clinic bookings |
| Size | 79 scripts, 40 layouts | 54 scripts, 21 layouts |
| Field and layout names | `__kp_ID`, `CUS_List` | "ID Contact", "Contact List" |
| Script names | "Customers: New" | `booking.confirm` |

Each file has the same 17 kinds of planted item:
- broken script calls;
- a missing field;
- an email address hard-coded in four places, with an unused setting meant to hold it;
- a live-looking API key;
- an over-privileged account;
- clutter, naming breaks, a stray theme, a slow unstored calculation, and an unused table occurrence;
- **four traps** that look wrong but are deliberate:
  - something referred to only by text: scripts called by a calculated name (Harbour), or a field read through ExecuteSQL (Lakeside);
  - a script run from outside the file: a server schedule (Harbour) or an fmp:// link in a web viewer (Lakeside);
  - Allow User Abort switched off with a comment saying why (Harbour), or a script set to run with full access privileges with a comment saying why (Lakeside);
  - cartesian product (×) relationships to a settings table (Harbour), or a disabled Delete Record step with a comment (Lakeside).

`ground-truth.json` and `lakeside-ground-truth.json` list every item. `make_harbour.py` and `make_lakeside.py` are the generators, and the record of exactly what was planted. They write NDJSON batches of `filemaker` CLI operations. You can adapt them to plant your own problems in a new file, but the test files here are the ones the results came from.

**Known issues.**
- Lakeside's `log.write` is the full-access trap, but it's a stub: its only step sets a variable. A report that says it writes nothing is right about the file.
- Lakeside's fmp:// trap: running a script from an fmp:// URL needs the `fmurlscript` extended privilege, and the Reception privilege set doesn't have it. So a report that calls this a real fault for Reception users is arguably right. Of 53 marked Lakeside runs, 1 was marked wrong on this trap.
- Harbour's cartesian relationships go to Settings table occurrences that nothing else uses, so "safe to remove" is a defensible reading of the file.

## Running

You need an Apple Silicon Mac with ADK installed (the guards call the ADK binaries in `~/Library/Application Support/ADK/`), ADK's Claude Code plugin, Claude Code signed in, and Python 3. Run everything from the `bench/` folder.

```bash
export ADK_PLUGIN_DIR="<path to the ADK Claude Code plugin folder>"
./run.sh A H7 1 prompts/H7-checklist-odd.txt sonnet projects/harbour
EFFORT=medium ./run.sh D D3 1 prompts/D3-broken-careful.txt opus projects/lakeside
```

Each run is a fresh headless Claude Code session on a fresh copy of the project in `runs/`:
- ADK's shipped skills are loaded;
- no MCP servers are loaded;
- no user settings are read;
- there's a spending cap of $6 a run (`BUDGET`).

`guard/` sits in front of the `adk` and `filemaker` commands on the PATH. It logs every call, refuses hosted files, and refuses a `--file=` outside the run folder. It's a tripwire and a log, not a sandbox: runs use `--permission-mode bypassPermissions`, so an agent could still call the real binaries by full path. Use copies of the test files only.

**Batches.** Write one run per line in a queue file: `exp variant n promptfile model [project]`. Then run `./batch.sh queue.txt 4` to run four at a time.

## Marking

- **`grade_report.py <run>`** is the blind marker, used for the audit (A, H), first-look (D) and delete (U) runs. A separate Sonnet call sees only the report the run wrote and the ground truth. It doesn't see the prompt or the transcript. It marks each item found, partial or missed, and each trap correct, not mentioned or wrong. A trap is wrong when the report calls it a fault or lists it as safe to delete.
- **`remark.sh <runs>`** marks a sample a second time, to check the marker agrees with itself. On 12 runs it agreed on 198 of 204 items.
- **`score_build.py <run>`** scores a build (the house-style prompt) out of 25, from the file the run left. It checks names, folders, script headers, theme, positions and local formatting.
- **`score_text.py`** runs keyword checks for the find-all and first-look runs. It also checks whether a read-only run changed the file.
- **`metrics.py`** and **`summary.py`** report time, cost and peak context.

## The prompts we tried

`prompts/` holds every variant we ran, including the ones that lost. A few (A3, C1, F1) were early drafts or side checks with no results reported. The experiment letters are:

| Letter | Job |
|---|---|
| A, H | Audits |
| B | Builds |
| C | Find a hard-coded value |
| D | First look |
| E | Session notes |
| F | Review a new module |
| G | Before a rename |
| U | What can I delete? |

Results are in [RESULTS.md](RESULTS.md).
