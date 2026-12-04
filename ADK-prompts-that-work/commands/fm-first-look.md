---
description: "First look at an existing file. The first turn on a file you, or the agent, haven't worked on before."
argument-hint: "[details]"
---

Read only. Tell me in a few lines what this file is, then what in it is broken or risky right now: scripts or buttons that call something that no longer exists, calculations that refer to missing fields, and accounts or privilege sets that can do more than their name suggests. Use the CLI's search and catalog reads rather than reading every script. Show the evidence for each, and say what you did not check.

Before you call something a fault, look for a reason it could be deliberate: a comment explaining it, a name built from text, or something outside the file that could call it. If you find one, say so rather than calling it a fault.

Details from the user: $ARGUMENTS

If a detail in square brackets above is still missing and the task needs it, ask for it before starting.
