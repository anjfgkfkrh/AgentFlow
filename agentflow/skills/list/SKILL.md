---
name: list
description: Show the flows, roles, methods, runtimes, settings, seat models, and audit rate in effect for this project, and which level each comes from.
---

# agentflow:list

Plugin root: `${CLAUDE_PLUGIN_ROOT}` if set; otherwise two folders above this file. Read plugin files with a shell `cat`, one file per call. Talk to the person in their language.
If `<root>/runtimes/<your harness>-main.md` exists, read it before anything else.

Run `python3 <root>/scripts/check_blocks.py list <project>` (the project root is the current folder unless told otherwise).
Show the output in the person's language, grouped as: blocks by level (project, user, base), overridden ones, ones left out with `disabled`, settings, seat models, audit rate, roles without a `when:` line (`!` ... `no when:`, which the main cannot weigh when building a route), and other check errors (lines starting with `!`).
Show `stale` lines as the original having changed (`changed`), being gone (`gone`), or unknown (`unknown`: an override with no `based-on:` line, or an original that cannot be read). For `changed`, look at the difference between the current original and the override and ask whether to merge; after either answer, and for `gone`, update its `based-on:` line (`<root>/authoring.md`).
If the `api-cost-limit` value is `none`, show it as "api-cost-limit not set (asked before the first paid call)".
If `audit-rate` is 0, tell them in one line how to turn it on: ask for it in words, such as `/agentflow:add check one in ten skipped reviews`.
Also tell them in one line that the `check` seat may use another company's model.
