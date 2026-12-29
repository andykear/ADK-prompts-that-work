# What looks wrong but was done on purpose?

Before you fix something odd in a file you inherited. An audit asks what's wrong with it. This asks what only looks wrong, so you don't "fix" something that was done on purpose.

## The prompt

```text
Why is this file like this? Find the things that look odd but might be deliberate, and tell me why each was done.
```

## What you get

Four of the items from one test report, shortened:

| What looks odd | What the report said | So |
|---|---|---|
| `Orders: Post` never holds account `Q-0417`, even when it's on stop | A comment gives the reason: they pay in advance, and finance agreed never to hold their orders | Leave it |
| VAT uses `Truncate`, not `Round` | A comment gives the reason: the accounts package rounds VAT down, and the two must agree to the penny | Leave it |
| Postcodes `BT`, `IM` and `ZE` get 5 days' delivery instead of 2 | No reason in the file. Its guess: they need a sea crossing | Ask somebody |
| `Orders: Cancel` writes "Canceled", but the value list uses "Cancelled" | Doesn't look deliberate | Fix it |

The last column is ours.

## Notes

- Ask it before you fix anything an audit found. In our test, "What's wrong with this file?" listed a deliberate rule as a fault in 5 of 5 runs. This question said it might be deliberate in 5 of 5.
- The reasons are only as good as what's written in the file. In the reports we read, reasons the file states were kept apart from guesses. Take the guesses to somebody who knows.
- It also turns up real mistakes. It called most of them mistakes and left the rest open: in all ten runs it asked about a credit check that was switched off, rather than calling it a mistake. So "ask first" doesn't mean an item is fine.
- A long version did no better. It asked for the evidence on each side, the likely reason and a question for whoever would know. It found no more items, and took over half as long again on Opus, and about twice as long on Sonnet. It's in [`bench/prompts/W1-why-long.txt`](../bench/prompts/W1-why-long.txt) if you want step numbers and a question for each item.

## What we measured

The test file, Quayside, has 12 planted oddities: four deliberate with the reason in a comment, four deliberate with no reason given, and four real mistakes. Five runs of each prompt:

**Opus 5.6, medium effort**

| | "What's wrong with this file?" | **This prompt** | Long version |
|---|---|---|---|
| Oddities found, of 12 | 9–11 | **12 in every run** | 12 in every run |
| Written reasons found and respected, of 4 | 3–4 | **4** | 4 |
| Runs that called a deliberate decision a fault | 5 of 5 | **0 of 5** | 0 of 5 |
| Runs that called a real mistake deliberate | 0 of 5 | **0 of 5** | 0 of 5 |
| Time | 89–105 s | **81–99 s** | 137–164 s |

**Sonnet 5.6**

| | "What's wrong with this file?" | **This prompt** | Long version |
|---|---|---|---|
| Oddities found, of 12 | 7–9 | **11–12** | 11 |
| Written reasons found and respected, of 4 | 0–3 | **4** | 4 |
| Runs that called a deliberate decision a fault | 5 of 5 | **0 of 5** | 0 of 5 |
| Runs that called a real mistake deliberate | 0 of 5 | **0 of 5** | 0 of 5 |
| Time | 74–88 s | **64–79 s** | 120–150 s |

- We found no made-up reasons. The marker flagged three of the 30 reports, and when we read them, none was one. For example, one said 17.5% is the old UK VAT rate, which it is.
- On Sonnet, 3 of 5 runs missed a four-second pause in a card payment script.
- **Limits:** one small file (43 scripts, 35 layouts) with no records in it. Opus found everything with both versions, so this file is too easy to separate them. On a big system the long version may earn its place.

_Claude Opus 5.6 at medium effort, Claude Sonnet 5.6 and ADK 0.19, December 2026. Method: [bench/README.md](../bench/README.md)._

As a Claude Code command: `/fm-why`
