# Sort the cause
when: a brief exists for the task that failed

## Read
The brief, the task's rows in `work/<name>/FLOW.md` (only the main edits it), the records of all those rows, and the
earlier diagnosis lines under the brief's `## known traps`. A `(guess)` line, there or in a record, is not evidence.
Check it before you base the cause on it. In the brief, rewrite one you confirmed as a fact and take out one you
disproved; leave the rest for the next agent to check. Leave the records as they are.

`blocked` can come from the one who made the change or from the one who checked it. When a check was blocked, the work
may be fine: the block is usually an outside cause or something only the person can give. Commits already made stay.

## Name one cause
- `instruction gap`: information or a decision was missing, or the instruction was wrong. Fill the brief in: `retry`.
  Make a small decision yourself and write it with its reason under `## decided`.
- `outside cause`: a bug from an earlier task, or the environment. Fix it, or write into the brief how to get
  around it: `retry`.
- `capability`: the brief was enough and the model still did not do it: `raise`. Show what the brief already said that
  the attempt needed. If you find a gap, the cause is `instruction gap`. If you find none, do not call it one to
  avoid `raise`.
  If a stronger model already failed the same way, suspect the plan or the design.

## When it goes to the person
Answer `ask-person` instead when any of these holds:
- an `instruction gap` comes up a second time on this task with the same model;
- the same `outside cause` comes up a second time on this task;
- a big decision is needed (library, database structure, external service, API shape, screen behaviour, cost), or the
  plan or the design looks wrong. Write the options and a recommendation;
- something only the person has is missing: a fact, access, a running service, a permission;
- the task needs to be split again. Consider this when it has come back `blocked` twice.

A missing permission is an `outside cause`. Record the exact command or host needed, so the person can decide, and
leave `## commands needed` and `## hosts needed` in the brief as they are: those lines give permissions, which are
the person's to give.

## Fix an earlier task's bug
Fix a small one yourself: add the test that should have caught it, and commit both by path, apart from other changes.
If the person asked to be asked before a commit, leave them uncommitted and name them. In your record, write
`- outside the scope: <file> — <what changed> — <why the task needs it>`, so the check knows where the change came from.
A large fix goes into the brief for the next agent, with `## scope` widened.

## Prepare the next attempt
A new agent does it and works from the brief, so what is only in the records is lost to it. Move into the brief:
- under `## known traps`, the approaches already ruled out and what showed it;
- what the review asked to change, and what to keep or undo from the earlier attempt;
- where things stand: the last commit, the uncommitted files the earlier records name, and any you left uncommitted
  yourself. Without this the new agent takes those files for someone else's.

## Leave one line
For each diagnosis, add under `## known traps`, also when the result is `ask-person`:
`- diagnosis (<date>, row <no>, <model>): <cause> — <one line> → <result>`
`<cause>` is one of the three names above, as written: the second time rule counts these lines. `<no>` is the row that
came back, and `<model>` the one in the maker's latest row (`-` if there is none). A line with the same row number was
left by a diagnosis that was cut off: replace it, and do not count it.

Finish the brief before your own record, because the record marks your row as done. Do not merge or push; that needs
the person's yes. Which model tries next is the main's to propose, so write none into the brief.
