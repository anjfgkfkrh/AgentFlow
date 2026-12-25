# Feature
when: something is to be built or changed, and there is a requirements document, it needs several tasks, or it cannot be said in one or two sentences
not-when: one task that can be said in one or two sentences (use small-change); something does not work as defined (use bug)

Input: a requirements document, or the person's request when it is enough to split the work into tasks.

## steps
1. think: plan
   - gaps → decide: the missing requirements, then plan again
2. decide: the task list
3. branch
4. for each task: build: implement → check: review
   - send-back → build: implement again
   - send-back (second time for the same task) → think: diagnose
   - reject → think: diagnose
   - blocked → think: diagnose
5. decide: the result
6. think: docs-check
   - needs-person → decide: the differences it lists, then go on
7. think: lessons
8. merge

## methods
- plan: `task-briefs`
- implement: `from-brief`
- review: `one-task`
- diagnose: `sort-the-cause`
- docs-check: `project-docs`
- lessons: `many-tasks`

## notes
**Rows.** Create `work/<name>/FLOW.md` before step 1, also when you do everything yourself. Every step with a seat gets
a row and a seat record, whoever does it: a restart reads from them how far the work is. Your own get the seat the flow
names, `main` under `session`, for code the `base`, and your `methods:` lines in the record, not under `## decided`.

**Before the plan is known.** Show what only the plan can tell as a guess, in the proposal and under `## route`, one line each:
`- <n> tasks — (guess, check at plan: PLAN.md)`, `- no risky path — (guess, check at plan: the scopes in the briefs)`,
`- without critique — (guess, check at plan: <what would call for it>)`, the same for stage-review with triage.
They are checked when plan answers `planned`; after `gaps` they still wait. If one breaks, put the new route in the
same message as step 2. Only adding critique is asked before that, on its own, because its result changes the list.

**Step 2.** Show the tasks, the open choices, every known issue the plan names, each requirement under `## left out` in
`PLAN.md`, and each command and host the briefs ask for (say so if there are none): they go beyond the default
permissions, so the person gives them. After the yes, write under `## decided` that the list of row `<no>` (the plan's) is
approved; a later plan row needs a new yes. Add one line for each approved command and host, as the brief has it; it holds
for every brief of this work. Take refused ones out of the briefs. Add one line for each left-out requirement, by name:
later checks take one that is not named there as an open question. If they want another list, plan again with their words,
then step 2 again. If the requirements document is not committed, ask here whether to commit it, and do it after step 3.

**Step 4: the next step.** The tasks are in `PLAN.md`; where each stands is only in the `task` and `result` columns.
- First finish the task of the last row: its review, or where its result leads. Then take the first task in the order
  of `PLAN.md` that is not finished and whose `after` tasks are. None left: go on after step 4.
- A task is finished when its last row is `review: pass`, or the `send-back` of a review of several tasks that does not
  name it (`implement: done` if the route has no review per task). In a new round (step 5) only its newer rows count.
- One task per handover and row, built and checked before the next starts, with its brief and its earlier records.
- Count a `send-back` only if the review's record has no line `send-back-kind: reason only`. The second counted one
  and every later one go to diagnose, also after an earlier diagnosis.

**After diagnose.** The step to try again is implement, or review if what came back was `review: blocked`.
- `retry`: hand that step to a new child, with the brief as diagnose corrected it, without asking. Do so also if you
  built the task yourself: fresh eyes are the point.
- `raise`: propose the next rung of that step's seat, for this task only, with the reason from the record. After the
  yes, hand it over. If there is no next rung, ask the person what to do.
- `ask-person`: show the question and the recommendation. Then hand the step over as for `retry`. If the tasks
  are to be split differently, plan again, then step 2.
- Every `blocked` of implement or review comes here, also a repeated one; diagnose decides when the person is needed.
- What the person answers about a task, also to a `question` of implement or review, goes under `## decided` in `FLOW.md`
  and into its brief, since the maker reads only the brief. Do it before you hand the step back, and correct the line of
  the brief that gave way, or the next check stops at the same contradiction. A command or host they allow goes under `## commands needed` or `## hosts needed` there.

**One review for several tasks.** With few tasks and no risky path, you can propose one `check: review` after the last
task instead of one per task, with the reason (before the plan, a guess as above). The `task` cell names them all
(`T01-T03`). Hand over all their briefs and records and the `base` of the first row among them. On `send-back`, each task
it names gets a new implement row. When all of those have ended, review the same set again from the same `base`.
Counting and diagnose work per task, as in step 4. In a new round (step 5) the set is the tasks of that round.

**If critique is added**, `check: critique` comes once, after step 1. `none` → step 2. `found` → plan again: hand over
the record and ask it to write, for each point, whether it accepts it and why under `## decisions` in `PLAN.md`. Then
step 2, showing every point, the declined ones too, and its questions. Propose it again only for a plan made anew.

**If stage-review and triage are added**, `check: stage-review` and then `think: triage` come once, after step 4.
- stage-review: `none` → step 5, `found` → triage. Write the person's answers to triage under `## decided`.
- triage: `none` → step 5. `fix-now` → `build: implement` for each brief in `work/<name>/F01/`, `F02/` and so on, one
  row each, recommending `bug-fix` too. `still-reproduces` there means that the change is undone and the problem is in
  `docs/KNOWN_ISSUES.md`: go to the next one without asking.
- When each has ended with `done` or `still-reproduces`: one review for all of them, then step 5. Ask it to rerun every
  reproduction test the fixes left and the project's full checks. Skip it only if `git diff <base>` is empty and
  `git status --porcelain` lists nothing outside `work/`.

**Step 5.** Show each task with its result and record, what the reviews left unverified, every `needs a real run` from
the records of triage and the fixes, and the numbers added to `docs/KNOWN_ISSUES.md`. Anything beyond the tasks: plan adds
a task, then step 2. A change they want in a task starts a new round for it: write the change into its brief, then
`- after <no>: new round for <task> — <change>` under `## decided`, with the last row as `<no>`. Implement and review it
again as in step 4, then step 5 again. Only its rows after `<no>` count now, for send-backs too, and the first of them
has the `base` of the review: name that commit in the review's handover.

**Steps 6 and 7.** If one seat had both and stopped at `needs-person`, lessons get a new row. Put the person's answers
into the documents yourself. If the code is what is wrong, treat it as a change wanted at step 5.

If the work is already on a working branch, drop `branch` and `merge`.
