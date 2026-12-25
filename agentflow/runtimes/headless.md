# Headless
when: no other runtime can start the child, or their `when:` lines do not hold

A child is one run of its harness without a terminal: it takes the handover, works, prints its answer and ends. To say
more, you resume its session in a new run. Nobody can watch it or answer a permission window; what it is not allowed to
do comes back as `blocked`. The harness doc of the **child** (e.g. `codex.md`) gives the start command and model names.
- `<rec>`: the record path of the row, `<project>/work/<name>/<no>-<seat>.md`, as an absolute path. The files of the run
  lie next to it: `<rec>.handover`, `.pid`, `.out`, `.err` and `.exit`.
- Write `<plugin>` and `<project>` out as real absolute paths, in the handover too: other harnesses expand no variables.

**If your own shell runs in a sandbox**, ask to run `headless.py start`, `status` and `stop` outside it, each as a
command on its own, with no pipe, `&&` or heredoc: rules that allow a command match only then. A child started inside
would die with the sandbox or lack network, and from inside you cannot see a living child.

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
     the child: show that line to the person. The child runs outside your sandbox and nobody watches it, so these
     permissions are its only fence. Only the person edits permission files.
   - Children with the same harness and roles share this output, and each build replaces it. Until such a child has
     ended, do not build for the same harness and roles with other briefs: run those children one after the other.
3. `python3 <plugin>/scripts/sessions.py mark <claude|agy|codex>`, with the options the harness doc adds. It prints
   `<mark file>`, for some harnesses followed by a tab and the session id to start with.
4. Write the handover (`guide-seats.md`) to `<rec>.handover`, with your file tool or a quoted heredoc (`<<'END'`) in a call of
   its own. Begin it with a line that names the row (`login-bug 02 check`), not with `-`. Instead of `Result file:` add:
   `End your last answer with the result line, alone on the last line: that line is all the main reads.`
5. Start it, with the command from "Starting a child without a terminal" in the harness doc:
```
python3 <plugin>/scripts/headless.py start <rec> --cwd <project> --handover <rec>.handover -- <start command>
```
   - The script adds the handover text as the last argument, as it is, and runs the command without a shell. So
     `NAME=value` works only in front of the command, and `$…`, pipes and redirections do not work at all.
   - It prints the process number and returns at once; the child goes on.
   - `not started: …` with `running` or `not-seen`: this record already has a child. Go to Wait; do not start another.
6. In the `session` cell of the row in `FLOW.md` write the process number, `<mark file>`, and the session id if `mark` gave one.

**Session ledger.** When the child has ended, however it ended, run
`python3 <plugin>/scripts/sessions.py record <mark file> --project <project> --stage <name> --name <name>-<no> --cwd <project>`.
Once per launch, not per follow-up; if it fails, go on and say so at the end. Then replace the `session` cell with the session
id. If `mark` gave one, it is that. `record` prints `<id>\t<title>` for each session it added; the title is the first line of
its first message. Take an id, even a single one, only if your handover begins with that title and no other title fits: the
person or another child may have opened it. (Another child's `record` may have printed yours.) Otherwise write no id, do not
resume or send to that session, and ask the person if it matters.
Do not run two agy children at the same time: all their conversations lie in one folder.

## Send
Nothing can be sent while the child runs. For an answer to a `question` or work sent back, wait until it has ended, then
add a new row in `FLOW.md`: its new record is the new `<rec>`. Write the text and the new record path to
`<rec>.handover`, with the line from Launch 4. Run `permissions.py build` again with the same roles and briefs, since
another child may have replaced its output, and start as in Launch 5 with the resume command from the harness doc.
The child remembers the earlier run. No new `mark` or `record`.
Write the child's session id in the new row's `session` cell.

## Wait
Run `python3 <plugin>/scripts/headless.py status <rec>`, pause (e.g. `sleep 60`, below the time limit of your shell
tool), and look again. Make these separate calls. It prints:
- `running`: wait again. After an hour, show the person the end of `<rec>.err` and ask how to go on.
- `exited <code>` or `exited stopped`: it ended; this is true wherever you ran it. Do the session ledger (Launch) if this
  launch is not in it yet, since resuming needs the session id, then go to Result.
- `not-seen`: no sign of an end, and the process is not visible from here. That does **not** mean it is gone. Look once
  more from outside the sandbox. Only if it says `not-seen` there too was the child cut off: `guide-records.md`, Resuming 4.

## End
A child ends by itself when it has answered. To cut one short, run `python3 <plugin>/scripts/headless.py stop <rec>`, only
for children this flow started. `stopped`: it is gone; unless its record is there, write `interrupted` as the result.
Then do the session ledger (Launch) if this launch is not in it yet, and delete the five files next to `<rec>`, as in Result.
`already-ended`: go to Result.
`left running: <pid> <command>`, next to `stopped`: something the child started in a process group of its own still runs.
It may be a service other sessions use, or a command still changing the project. Show it to the person, who decides
whether to end it, and hand the work over again only after that.
`not-ours`: the process is not visible or the number now belongs to another program, so nothing was stopped; look from
outside the sandbox, and do not `kill` the number yourself. If it stays `not-ours` there while `status` says `running`,
tell the person, and do not hand the work over again while it runs.

## Alive
`status`, as in Wait. After a restart, do this before you hand the work over again: the child may have outlived you.

## Person direct entry
Not while it runs. After it has ended, give the person the command under "Resuming a session" in the harness doc, to run
in their own terminal. When they are done, the child writes its record as usual: read its first line as the result.

## Result
`python3 <plugin>/scripts/headless.py result <rec>` prints the last line of the child's output if it has the form
`<role>: <result>`, alone or with ` — ` or ` - ` and a detail after it. Check that the role doc knows this result. If the
command fails or the result is unknown:
1. The seat record was written in this run: use its first line.
2. `<rec>.err` names a cause that asking cannot change (not signed in, no quota, a refused
   folder; a refused permission: take it as blocked): show it to the person.
3. Otherwise ask once: resume the session on the same `<rec>`, with only "Write your final answer, one line:
   `<role>: <result> — <record path or commit>`." as the handover.
4. Still nothing: show the person the end of `<rec>.err` and ask how to go on.

Once the result is in `FLOW.md` and the session is in the ledger, delete the five files next to `<rec>`, not the record.
