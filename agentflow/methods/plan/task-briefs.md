# Task briefs
when: the requirements are to be split into tasks that other agents build

Write `work/<name>/PLAN.md` from the `plan` template and `work/<name>/<task>/brief.md` from the `brief` template
(`check_blocks.py paths <project>`, kind `templates`). Tasks are named `T01`, `T02` and so on.

## Split
1. One task is one change that can be checked. Order the tasks by what each needs first.
2. Make two or more pieces one task when their scopes overlap, none touches a risky path, and nothing new has to be
   decided between them. Each handover costs time and loses knowledge.
3. If tasks with overlapping scope stay separate, write the reason under `## decisions`.
4. Risky paths are those the project rules name; otherwise authentication, payments, permissions, deleting data, and database structure.

## Read before writing a brief
Read `docs/LESSONS.md` and `docs/KNOWN_ISSUES.md`, where they exist.
- Copy each lesson that applies into that task's `## known traps` as written; the implementer does not read that file.
- Show each known issue that overlaps the work, with its number, under `## decisions`, so the person decides whether
  to include it. Show one with a "recommended" line (`- 권장:`) separately, even when it does not overlap: it was put off
  with the advice to fix it soon.
- If a lesson says a similar task failed with a model on a lower rung, recommend a starting rung under
  `## decisions`. The person decides.

## Write each brief
The implementer works from the brief and the places it points to.
- Copy in the requirements the task needs, and name their source section under `## where to look`.
- Point to files and function or section names, not line numbers, which move.
- Give each thing already decided its reason and, in one line, the alternative dropped.
- `## scope`: name the folder when a new file is likely there, so existing files do not just keep growing.
- `## files to delete`: exact paths.
- `## done when`: only how to confirm the work, by a command or a look. Rules and exact wording go under `## decided` and
  nowhere else; a condition points to them ("the help text is the one under decided"). Said in two places, they drift apart.
- `## checkpoints`: by file or test; a small task has one.
- `## commands needed` and `## hosts needed`: only what the task needs beyond what the permission files allow.
  What those files deny cannot be listed.
- Leave out background, past history and what the code already shows.
- Start a line you have not confirmed with `(guess)`. Not in the two permission sections, which are read by a script.
- Last, read `## done when` against `## decided`, also in a brief added later: every condition has to be able to hold
  with what is decided there.
