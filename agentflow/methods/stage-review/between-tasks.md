# Between tasks
when: every task passed its own check

Each task was already checked on its own, so do not repeat that. Look for what shows only when they are seen together.

## Find the whole change
1. The base is the commit after `start:` in the second line of `work/<name>/FLOW.md`. Without one, use what
   `git merge-base <default branch> HEAD` prints. The default branch is `default_branch` in
   `check_blocks.py config <project>`, else `main` or `master`.
2. Before you read any change, run `git status --porcelain -- . ':(exclude)work' ':(exclude).agentflow'` (without
   agentflow's own files) and sort the uncommitted files. Those the handover or a record in `work/<name>/` names belong
   to this work. The others may be the person's: list them in your record and leave their uncommitted content unread. If
   you need the code of one that is also in the commits, read it with `git show HEAD:<file>`.
3. Read the commits: `git diff <base>..HEAD -- . ':(exclude)work' ':(exclude).agentflow'`. If that is long, run it with
   `--stat` first and then read it file by file.
4. Read the uncommitted files that belong to this work: `git diff HEAD -- <file>…`, and new files as they are.
5. If 3 and 4 give nothing, the base is wrong; it does not mean that nothing changed. Answer `question` and ask for it.

## What to look for
- **Between tasks:** one task's change does not fit what another expects (names, interfaces, data, behaviour); the same
  thing was built twice; edits to the same place break each other.
- **Missing requirement:** the requirements ask for it, and the whole change neither builds it nor tests it. One
  under `## left out` in `PLAN.md` is settled only if a line under `## decided` in `FLOW.md` names that requirement, or
  the requirements themselves put it outside this work. Otherwise write it as a question for the person. An approval of
  the task list as a whole is not enough: the item may have been added to `## left out` afterwards.
- **Bug:** a real defect in the changed code, such as a limit value, error handling or lost data. Only one you can show
  with a line of code or a way to reproduce it.
- **Ambiguous:** the requirements can be read in two ways and the code picked one. Do not guess the answer; write it as
  a question for the person. If `## decided` in `FLOW.md` or a brief shows that the person chose, it is settled.

## How to write it
At most ten problems, the most important first. Keep the numbers and the three parts: whoever confirms the problems
refers to them by number and copies impact and conditions.
```text
1. [between tasks | missing requirement | bug] <file:line or task> — <one line> (evidence: <file:line or section>)
   impact: <what the user cannot do, or gets wrong>
   conditions: <the input or environment it appears under>

questions for the person:
- <question, with the two readings and which one the code follows> (evidence: <section>)
```
Write "none" under a part that is empty. Read the code around each problem before you write it down: a diff alone
hides what the rest of the file already handles.

## What to leave out
Code for the fix, requirements nobody asked for, remarks on style, names or format, guesses without evidence, and
severity or when to fix it.
