# Herdr
when: HC_TERMINAL_ID is set, and the child runs in another harness than the main or the person wants to watch the children

A child is an interactive session in its own Herdr terminal, driven with `hc`. The person can watch it and step in. Its answer
comes back in a file, so the same steps work for every harness. The harness doc of the **child** (e.g. `codex.md`) gives the
start command, the model names and anything that differs from this doc.
- `<t>`: the terminal name, `<name>-<no>` from `work/<name>/` and the row number in `FLOW.md`, in lowercase, at most 32
  characters of `a-z 0-9 - _`. Replace other characters with `-` and shorten `<name>`, not `-<no>`. If the name is only digits,
  starts with `-`, or looks like a terminal address (`t1`), put `af-` in front. Example: `login-bug-02`.
  If a live terminal already has the name, add a letter to `<name>`.
  Always write `<t>` in an `hc` command: without it, `hc` may pick another terminal.
- `<result file>`: `<record path>.result`, as an absolute path, e.g. `<project>/work/login-bug/02-build.md.result`.
- Write `<plugin>` and `<project>` out as real absolute paths, in the handover too: other harnesses expand no variables.

## Launch
1. Read the harness doc of the child. If `models.py seat` gave a name the harness does not know, such as `codex`,
   `python3 <plugin>/scripts/models.py model-id <project> <model>` prints the one to pass.
2. Build the child's permissions:
   `python3 <plugin>/scripts/permissions.py build <project> <role[,role…]> <claude|agy|codex> [--brief <brief>]…`
   - List every role the child takes, and one `--brief <project>/work/<name>/<task>/brief.md` for each brief you hand
     over. A child that checks gets the briefs of all it checks, so it can run the same commands.
   - Before the build, ask the person about each command or host in these briefs that `## decided` in `FLOW.md` does not
     list as approved; write it there after a yes, or take it out of the brief.
   - It prints one path, which the start command needs. If it fails (`권한 오류: …`, "permission error"), do not start
     the child: show that line to the person. Only the person edits permission files.
   - Children with the same harness and roles share this output, and each build replaces it. Until such a child has ended,
     do not build for the same harness and roles with other briefs: run those children one after the other.
3. `python3 <plugin>/scripts/sessions.py mark <claude|agy|codex>`, with the options the harness doc adds. It prints
   `<mark file>`, for some harnesses followed by a tab and the session id to start with.
4. Write the handover (`guide-seats.md`). Begin it with a line that names the row, e.g. `login-bug 02 check`, and add the
   line `Result file: <result file>`. Then, in one shell call:
```sh
rm -f "<result file>"
HANDOVER=$(cat <<'END_OF_HANDOVER'
<handover text>
END_OF_HANDOVER
)
hc run --bg --name <t> --cwd "<project>" env PATH="$PATH" <start command from the harness doc> "$HANDOVER"
```
   - The quoted heredoc keeps backticks, `$` and quotes in the text from being run by your shell. `"$HANDOVER"` goes where
     the harness doc shows the handover. The start command may begin with `NAME=value`.
   - Keep `env PATH="$PATH"` for every harness: the Herdr server lacks the person's PATH (e.g. a `node` installed with nvm).
   - A folder the harness has not seen before opens a trust window. The person answers it, in the terminal.
   - Do not add `--outlive-parent`: the child should end with you, so that no old child is left editing the same files.
5. In the `session` cell of the row in `FLOW.md` write `<t>`, `<mark file>`, and the session id if `mark` gave one.

**Session ledger.** After the child's first result, and before you end it, run
`python3 <plugin>/scripts/sessions.py record <mark file> --project <project> --stage <name> --name <t> --cwd <project>`.
Once per launch, not per follow-up; if it or `mark` fails, go on and say so at the end. Then, in the `session` cell, replace the
deleted `<mark file>` with the session id, if it is not there yet. `record` prints `<id>\t<title>` for each session it added;
the title is the first line of its first message. Take an id, even a single one, only if your handover begins with that title
and no other title fits: the person or another child may have opened it. (Another child's `record` may have printed yours.)
Otherwise write no id, do not resume or send to that session (`hc send <t>` is fine), and ask the person if it matters.

## Send
For an answer to a `question` or work sent back to the same child: `rm -f "<result file>"`, then
`hc send <t> "$TEXT" --wait`, with `TEXT` set by a quoted heredoc as above. Then go on as in Wait.
- Put the record path and the `Result file:` line in the text. A new row in `FLOW.md` has a new record, so a new
  result file too. The terminal keeps its name; write that name in the new row.
- If `--wait` runs out of time, answers `not_started`, or is cut off by your shell, the text has most likely arrived.
  Do not send it again, or the child does the work twice: use `hc wait <t>`, and `hc read <t>` if nothing seems to start.
- If `hc send` refuses because the child is blocked, go to Wait. Never use `--force`: the text could answer a
  permission window, and permissions are the person's.

## Wait
If the harness doc gives another way to wait, use that instead. Otherwise run `hc wait <t>`. It returns when the child stops,
but also after 180 seconds or when a message reaches you. If your shell tool stops commands earlier than that, add
`--timeout <seconds>` below its limit. A note from `hc` about the child is not a result.
After each return look at `hc get <t> --json` and take the first line that holds:
1. `status.state` is `working`: wait again.
2. The result file exists: read it (Result).
3. `status.state` is `blocked`. If its `kind` is `question`, it is a choice window of the child's own: show the person the
   question and the options as they stand. They answer there or tell you; then, if the same window is still open, press the keys
   it names for that option (`hc keys <t> 2`). Otherwise, or if unsure, it is a permission or trust window: tell the person
   which terminal; do not answer it yourself. Wait again after they have answered.
4. `state` is `finished`, or `status.state` is `error`: go to 7.
5. `turn` is 0: still starting. Pause 10 seconds and wait again. After about a minute of this, show the person the screen
   (`hc read <t>`), since a trust window is not always reported as `blocked`.
6. You have not asked in this turn yet: send once, as in Send but keeping the text to this line: "Write your final answer, one line, to `<result file>`."
7. The seat record was written in this turn: use its first line as the result.
8. Otherwise show the person the screen (`hc read <t>`) and ask how to go on. A `finished` child was cut off (`guide-records.md`, Resuming).

## End
Only you end a child, with `hc kill <t> >/dev/null` (it prints the whole handover back), and only terminals this flow started: others may be the person's work.
- A child that made something stays until the check of that work gives its result, because a `send-back` or a question from
  the check goes to it. End it when the check passes, the work moves to another child, or, with no check, its own result is in.
- If one check covers the work of several makers, end each, after `record`, when it gives a result other than `question`.
  A later `send-back` goes to a new child, or, if it asks only for a reason, to that session resumed (harness doc).
- Any other child, such as one that checked, ends when it gives a result other than `question`.

## Alive
`hc get <t> --json`: `state` is `live` or `finished`; an unknown terminal is gone too. After a restart, a `live` child may
have stopped long ago, so go through the list in Wait. End it before you hand its work to a new child.

## Person direct entry
The person opens that terminal, or runs `hc attach <t>` (ctrl+\ leaves it running), and talks to the child, which then writes
its record and the result file as usual. If it has ended, see "Resuming a session" in the harness doc.

## Result
`<record path>.result` holds the child's final answer in one line. Read it, then delete it. Malformed: ask again (Wait 6).
