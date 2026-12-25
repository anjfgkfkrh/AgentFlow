---
name: start
description: Start work through an agentflow flow. Reads the guide, picks a flow, builds the route from the blocks' when lines, shows who does each step with which model, and runs it after approval.
argument-hint: <what you want done>
---

# agentflow:start

Plugin root: `${CLAUDE_PLUGIN_ROOT}` if set; otherwise two folders above this file. Read plugin files with a shell `cat`, one file per call. Talk to the person in their language.
If `<root>/runtimes/<your harness>-main.md` exists, read it before anything else.

1. Read `<root>/guide.md` with `cat` and follow it. It points to `guide-records.md`, `guide-seats.md` and `guide-end.md` for when they apply.
2. What the person wants done: $ARGUMENTS (if empty, ask).

A project rules file may still have a part between `agentflow:start` and `agentflow:end` comments. It describes commands that no longer exist: do not follow it, and read "Leftovers" in `<root>/guide-records.md`.
