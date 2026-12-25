# Adding and changing blocks
Read this when the person asks to add, change, or remove a flow, role, method, runtime, or setting.
For a setting, follow Settings at the end instead of the steps here.
`<plugin>` is the folder this file is in, `<project>` the project root.

1. Decide what and where. Levels: project (`<project>/.agentflow/`), user (`$AGENTFLOW_HOME`, default `~/.agentflow`),
   base (the plugin root). If the person did not say, propose project.
   Base blocks are changed in the agentflow repository; the plugin folder is overwritten on update.
2. Look at what exists first: `python3 <plugin>/scripts/check_blocks.py paths <project>`.
   If a block already does the same work, propose adding or overriding a method rather than a new role.
   A role boundary is worth having when one of these holds:
   - another agent can take over (fresh eyes, another model, large context, in parallel)
   - a person's decision comes between
   - other flows use it unchanged (branch, merge)
3. Write it in the block format. Fill the required items and add only the ones needed.
   - A method holds only what holds across projects.
   - What happened in one project goes in `.agentflow/methods/` or `docs/LESSONS.md`.
   - Harness quirks go in `runtimes/`; harness names appear nowhere else.
   - A flow is a base route: `## steps` (with branches), `## notes`, and `## methods` for the methods recommended by default; the seat chooses.
     No tables that pick blocks by task scale: blocks worth adding are found by their `when:` lines.
   - Give every role a `when:` line, and a method its `when:` on line 2. Write them from what a request or a record
     shows, not from what is known only after trying; the main reads only this line when deciding to add or drop the block.
     A method's `when:` line is also what the working agent reads when it takes the work and picks its methods.
   - A flow step that repeats is written `for each <one word>: ...` (one word only).
   - A project block may point to a procedure the project already has by its file path, from the project root, instead of
     copying the text. The original then stays the only copy.
   - A block that overrides one at a lower level carries the line printed by
     `python3 <plugin>/scripts/check_blocks.py based-on <project> <flows|roles|methods|runtimes> <name> [user]`
     (a method's name is `<role>/<method>`; add `user` when writing at the user level). Put it above the first `## `;
     in a method, from line 3 on, since line 2 is `when:`. A `disabled` file has no such line.
     It tells later whether the original changed. After merging the original into the override, or when the person
     keeps the override as it is, print the line again and replace it, so the notice returns only when the original
     changes again. For `gone`, print and replace it too; if no original is left (the command says so), remove the line.
   - Keep each file at 100 lines or fewer; result values are lowercase words joined by `-`.
4. Write the files, then run `python3 <plugin>/scripts/check_blocks.py check <project>` and fix what it reports.
5. Show the written files and the check result and get approval. If declined, revert what was written.
   A child that wrote them cannot show them to the person: it leaves them uncommitted, puts the files and the check
   result in the record, and answers `done`. The main shows them and asks once (Asking before a commit in
   `guide-seats.md`); that yes covers both the blocks and the commit.
   Project blocks are tracked by git: when one is written alongside other work, ask whether to commit it, separately
   from the work in progress.

## By kind
- Remove: a block is left out by a file of the same name at a nearer level whose only content is the line `disabled`.
  When removing a role, find the flows that use it at all three levels and ask whether to change them too.
- Runtime: answer the six questions: launch, send, wait, end, alive, person direct entry.
  Then start one real child once and receive a one-line result. Run a real session only once.
- External skill: for each harness it will run in, check that the skill exists there.
  Where a harness lacks it, write an `if-missing:` line saying what to do instead.

## Settings
The person says what they want in plain words and need not know the files. Find the item from what they said:

| They say | File and key | Value |
|---|---|---|
| "don't ask about merge" | `config.json` `skip-confirm` | list, e.g. `["merge"]` |
| "spend up to $2" | `config.json` `api-cost-limit` | dollars per run of a flow, a number |
| "check one in ten skipped reviews" | `config.json` `audit-rate` | a number from 0 to 1, here `0.1` |
| "start children with X" | `config.json` `runtime` | the name of a runtime that `check_blocks.py paths <project>` lists and whose doc has a Launch section |
| "archive to ..." | `config.json` `archive_root` | a folder path |
| "the default branch is ..." | `config.json` `default_branch` | a branch name |
| "review with another model" | `models.json` `seats.check` | candidates per rung |

1. Pick the level: project unless they said otherwise; user when they say "always" or "in all my projects".
2. Work out the new value from the one in use. The nearest level that has a key or a seat replaces the whole of it, so
   writing only the new part drops the rest.
   - `config.json`: start from `python3 <plugin>/scripts/check_blocks.py config <project>`. If the user level has `["push"]`
     and the project adds merge, the project gets `["merge", "push"]`.
   - `models.json`: start from all lines of `python3 <plugin>/scripts/models.py seat <project> <seat>` and change only the
     rung they named. A line is rung, model, effort, subscription; the subscription is not written to the file.
     If they named no model, ask which one. Read in the harness doc (`check_blocks.py paths <project>`, kind `runtimes`)
     how the model is written and whether a child can be started with it; if not, say so before writing and offer to
     keep one that can be started in the same rung.
   - At the user level, start from the user file's own value, or the plugin's if it has none. Those two commands put the
     project's values first, and one project's settings would spread to all of them.
3. In `models.json`, look at the file you are about to write. It may hold old keys from commands that no longer exist
   (`plan`, `run`, `review`, `diagnose`, `close`, `fix`, `work`, `critique`, `stage-review`). While a file has no `seats`,
   its `plan` counts as `think`, `review` as `check`, and `work.ladder` as `build`.
   - The file exists, at either level, with old keys and no `seats`: write every seat (`think`, `build`, `check`) with the
     value this file gives it now, plus the change. At the user level these are the user file's own values, not the
     project's. Leave out a seat the file has no old key for, unless it is the one being changed. Once the file has
     `seats`, nothing reads the old keys listed above: offer to take them out in the same change. Leave any other key.
   - You are creating a new file: write only the changed seat under `seats`. The other seats come from the next level.
4. Show the file, the value now, and the new value, and get approval before writing. Leave the file's other keys as they are.
   A child asks with one `question` that shows these, asking to write the file and, if it is tracked, to commit it.
5. Run `python3 <plugin>/scripts/check_blocks.py list <project>` and show the new value, its level, and any `!` line.
   It shows only the first `L1` model of a seat; for the rest run `models.py seat` again.
   If a nearer level has the same key or seat, the new value is not used in this project: say so, and which level hides it.
