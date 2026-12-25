# Records and resuming
Read this when you create `work/` or `.agentflow/` files, pick up unfinished work, or archive it at the end.

## Files kept out of git
Files agentflow makes to run are not tracked, so "finished" is judged by **whether a file exists**, not by a commit.
The first time you create a file under `work/` or `.agentflow/`, check the project `.gitignore`.
If these lines are missing, ask the person whether to add them (`.gitignore` is a project file):
```text
work/
.agentflow/*
!.agentflow/flows/
!.agentflow/roles/
!.agentflow/methods/
!.agentflow/runtimes/
```
Blocks the project made stay tracked so they are shared. Ignoring `.agentflow/` as a whole would make that impossible.
Even without these lines, stage only the files of the change, by path: untracked records in `work/` are not unclean.

**Leftovers.** Earlier versions had other commands (`/agentflow:plan`, `run`, `close`, `fix`), which no longer exist. They
left a part between `agentflow:start` and `agentflow:end` comments in a project rules file (do not follow it), and tracked
settings: `models.json`, `config.json`, `agents-sync.md` and `permissions/` in `git ls-files .agentflow`. If you see either,
ask once, with the proposal, naming the files, whether to clean up: take that part out, add the lines above, commit any
change in those files, then untrack them (`git rm --cached`). Write the answer under decided. They stay in use, but merging
that commit deletes them from disk: after the merge, put them back with
`git restore --source=<the commit before> -- <files>`, and tell the person that other checkouts lose them on a pull. Leave
tracked files under `work/` alone. A folder there with a `PLAN.md` but no `FLOW.md` is an unfinished old stage: say so.

## Two things every flow keeps
1. Code changes are committed.
2. Work that spans several agents or sessions has a progress record.

Work the main finishes alone in one session needs no `work/` folder. Put what would be recorded
(cause, what changed, how it was checked) in the commit message, or in the end summary when there is no commit.

## Progress record `work/<name>/FLOW.md`
Start it from the `flow` template (`check_blocks.py paths <project>`, kind `templates`).
- Choosing `<name>`: if `work/` or the archive (see After the end) already has `<name>/`, pick another, since
  lessons cite that path before the folder is moved there.
- Add a row each time you hand work over. A re-handover is a new row. Earlier rows stay as they are.
- `base`: for rows that change code, the `HEAD` at handover. The **first** such row of a task (of its newest round, if
  the flow starts new rounds) holds the commit that the check of that task and any rollback start from.
- `session`: the child's session id, process number or terminal name (the runtime doc says which), used to see whether it is still alive.
- `## route`: the flow choice (`as saved`, always), added and dropped blocks and every other reason shown in the
  proposal, each with its label (`guide.md`, Start 3 and 6); the main re-checks them after every step and on resuming.
- `## checks`: after each result, one `seen` line, and a `holds` or `broken` line for each reason a fact speaks against
  (`guide.md`, Re-routing). `<no>` is the row, or the step name for a step the main did itself (its `methods:` lines go
  under `## decided` as `<step>: methods: …`).
- `## decided`: an answer to a `decide` step or to a question about a result names the row it follows (`after <no>`,
  or `after start`), since the same step can come twice.
- When the flow ends, add `end: <date>` as the last line. Without it the flow is unfinished; with it but the
  folder still in `work/`, the archive was cut off.
- Only the main edits this file.

## Seat record `work/<name>/<no>-<seat>.md`
Written by the seat from the `seat-record` template, one per handover, with a section per role it handled
and the result line as its first line.
- It is written last, under a temporary name, then renamed. So **if the file exists, that row is finished.**
- Instructions read several times (such as a task brief) go in `work/<name>/<task>/`.

## Resuming
Read `## route` and the last lines of `## checks` before going on; a `broken` one not yet re-routed is re-routed
first (`guide.md`, Re-routing). A `FLOW.md` with `end:` still in `work/`: do After the end, from the step not yet
done. Otherwise start from the last row of the table in `FLOW.md`:
1. The result is filled in: if `## checks` has no lines for it yet, check the reasons for it (`guide.md`,
   Re-routing) first; then find the next step in the flow and go on (for steps without a row, see below). In a
   repeated step (`for each task`), the next task is the first one in `PLAN.md` (known issues: in `input:`) that the `task`
   column does not show as finished; the flow's `## notes` say what counts as finished.
2. The result is empty but `work/<name>/<no>-<seat>.md` exists (the same form of path in a repeated step): copy its
   first line into the result, check the reasons for it (`guide.md`, Re-routing), then do 1.
3. No record, and the child in `session` is alive: wait. How to check is in the runtime doc.
4. No child either, or `session` says `main`: it was cut off. Write `interrupted` as the result and hand the work over
   again in a new row. Commits already made stay; the new seat continues from them.
5. Uncommitted code changes stay as they are. If they clearly come from the cut-off seat, the new seat takes them
   over: name them in the handover. If that is unclear, ask the person.

Steps without a row: a line in `## checks` is no evidence that one is done.
- `decide`: when it is the next step after the last row, it is done only if `## decided` holds the answer to this
  occurrence of it. An answer that names an earlier row settled an earlier one. If unsure, ask again: a repeated
  question costs less than a skipped decision.
- `branch`: look in git. The working branch is checked out.
- `merge`: look in git. The default branch contains the working branch's last commit, or a squash commit whose message
  names it: `git log --oneline --grep=<full hash> <default branch>`. The remote, if there is one, has it too. If neither
  is there but the default branch has commits newer than `start:`, one of them may be a squash without that line: show
  them and ask the person whether the work is already in.

## After the end
`work/<name>/` always moves to the archive, whether or not the route has a step for it: lessons and decisions need
records to point to. Start only after the `end:` line is written.
1. The archive is `archive_root` in `check_blocks.py config <project>`, else `../<project name>-archive`, next to the
   project. If it is missing, create it and `git init` it.
2. Copy `work/<name>/` to `<archive>/<name>/`. If `<archive>/<name>/` already exists, copy again only when its
   `FLOW.md` has the same first two lines as this one (a cut-off run of this flow); otherwise stop and tell the
   person. Check that both have the same number of files; if they differ, stop and tell the person.
3. Add this line to `<archive>/INDEX.md` unless it is there, then commit in the archive repository:
   ``- `<name>/` (<date>) — <goal>``
4. Only then remove `work/<name>/` from the project. It is untracked, so no `git rm` is needed.
5. Lessons and decisions cite records as `<name>/<file>` inside the archive (from its root), not `work/` or an
   absolute path, so the citation survives moving the archive or reading it on another computer; this holds for
   those written before the move too, and the handover gives `<name>` (`guide-seats.md`). The commit that closes
   the work (e.g. the merge, before `end:`) also carries a short summary, citing records the same way.
