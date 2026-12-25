# Claude Code
when: the main or a child runs in Claude Code

## Plugin root
Use `${CLAUDE_PLUGIN_ROOT}`. Read plugin files with Bash `cat`, not the Read tool:
they are outside the project, so Read asks for permission.

## Starting a child
This is for a child as a subagent (`subagent.md`).
Use the Agent tool with `subagent_type: general-purpose` and `model: <haiku|sonnet|opus>`.
- Pass the candidate's effort as `effort`. When it is `기본` (the models.json marker for "the harness default"),
  leave `effort` unset.
- Begin the handover text with "Read the files with Bash cat".

## Starting a child in a terminal
This is the start command for Launch in `herdr.md`. `<settings file>` is the path `permissions.py build … claude` prints;
`<uuid>` is the session id that `sessions.py mark claude` prints after the tab:
```
claude --session-id <uuid> --model <model> [--effort <effort>] --permission-mode auto --settings <settings file> "<handover>"
```
- Leave `--effort` out when the candidate's effort is `기본`.
- `--permission-mode auto` lets ordinary work run without asking; the settings file adds what the child's roles allow and
  forbid.
- Begin the handover text with "Read the files with Bash cat", as for a subagent, and add the `Result file:` line.

## Starting a child without a terminal
This is the start command for Launch in `headless.md`, which adds the handover at the end:
```
claude -p --session-id <uuid> --model <model> [--effort <effort>] --permission-mode auto --settings <settings file>
```
The rest is as in a terminal, but leave out the `Result file:` line. To resume, use the same command with
`--resume <uuid>` in place of `--session-id <uuid>`, after running `permissions.py build` again.

## Model names
Use `sonnet`, `opus`, `haiku` from `models.json` as they are. A subagent cannot run models of other providers
(`codex`, `agy:`).
- Start them with `herdr` or `tmux`, when its `when:` holds, or else with `headless`, and read the doc of their harness: `codex.md`
  or `agy.md`.
- If a seat has only such candidates and their CLI is not installed or not signed in, tell the person and propose a Claude
  candidate of the same seat, or that the main does the step itself. Either is a re-route: show it and get approval.

## Project rules file
`CLAUDE.md`, and the `@AGENTS.md` import inside it. If it has a part between `agentflow:start` and `agentflow:end` marks,
add to the handover: `Skip that part of CLAUDE.md: it is about commands that no longer exist.`

## Permissions
- A subagent uses the main session's permissions as they are.
- Any other child gets its own, built from its roles and briefs with `permissions.py build` (Launch in the runtime doc).
  Commands it needs go under `## commands needed` in its brief, before you build.

## Resuming a session
Resume the main session with `claude --resume <id>`.
A finished subagent can get a follow-up with the SendMessage tool (by its agent id from the Agent result)
when that tool is available; use it to send back to the same child so it keeps its context.
A person still cannot enter a subagent's conversation.

A child that was not a subagent and has ended: run `permissions.py build` again with the same roles and briefs, then, in the
project folder, `claude --resume <uuid> --model <model> --permission-mode auto --settings <settings file>`.
Give the options again, and leave `--session-id` out: it is for a new session. No new `mark` or `record`.

## Session ledger
A subagent leaves no session file of its own, so nothing is written with `sessions.py`.
For any other child use `sessions.py mark claude`, with no options. It gives the session id before the start, so write
it in `FLOW.md` at once. `record` prints `없음: <uuid>` when the child was started without that `--session-id`.

## Skill presence
If the name is in the skill list the system shows, call it with the Skill tool.
If not, follow the method's `if-missing:`.

## Main model
The main's own model is the session's model, stated in the session's system context. Compare it with a
seat's model by name (`opus`, `sonnet`, `haiku`).
