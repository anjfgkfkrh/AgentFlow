---
name: add
description: Add or change an agentflow block (flow, role, method, runtime) or a setting, at project, user, or base level. Settings can be asked for in plain words, such as "don't ask about merge", "spend up to 2 dollars", or "review with another model".
argument-hint: <what to add or change>
---

# agentflow:add

Plugin root: `${CLAUDE_PLUGIN_ROOT}` if set; otherwise two folders above this file. Read plugin files with a shell `cat`, one file per call. Talk to the person in their language.
If `<root>/runtimes/<your harness>-main.md` exists, read it before anything else.

Read `<root>/authoring.md` with `cat` and follow it to add or change what the person asked for: $ARGUMENTS (if empty, ask).
