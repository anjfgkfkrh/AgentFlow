# Lessons from several tasks
when: the work had several tasks, or a task was sent back, rejected or blocked; not for a single bug fix

Write lessons in the language of `docs/LESSONS.md`. Keep its section names; other steps read them by name. If it is
missing and there is something to keep, create it with three sections: work, models, environment and tools,
in the language of the other documents in `docs/`.
An uncommitted change in it or in `docs/DECISIONS.md` that neither the handover nor a record names may be the
person's: leave it and answer `question`.

## Read
Every record under `work/<name>/`, including blocked and sent-back rounds and what a review fixed itself; the
diagnosis and review lines under `## known traps` in the briefs; `PLAN.md` and the rows of `FLOW.md`.
A trap that a brief copied from `docs/LESSONS.md` is not evidence: counting it would let a lesson confirm itself.

## Check the existing lessons first
Compare each line with what happened. For a task whose brief carried the lesson, count only what really happened.
- Something else in the records supports it: add that evidence.
- The records contradict it, for instance the same trap was hit again by a task that had the line: replace it with a
  corrected line and keep the old one in your record.
- A line marked `(guess)`, or the same mark in the document's language: take the mark off when the records confirm
  it; delete the line when they show it was wrong.
- Nothing touched it: leave it. A task that passed after starting higher because of a lesson does not show that the
  lower model fails.

## Add new ones
One line each, with its evidence and today's date, in the form the file already uses, else
`- <lesson> — evidence: <name>/<file> (<date>)`. Cite records inside the archive (the handover gives `<name>`).
- Keep only what would help other work; generalise it, or leave out a fact about one file or one test.
- Start what the records do not confirm with `(guess)`.
- A lesson about models says what kind of work passed on which rung with which model, and what failed before it.

## Keep it short
- Over 50 lines starting with `- `: take out those whose newest date is oldest, until 50 are left.
- Move the lines of `docs/DECISIONS.md` marked `→ superseded` (or `→ 대체됨`), with the lines indented under them, out
  of that file. Change nothing else in it.

Copy every line you take out of either file, with the reason, into your seat record: the record goes to the archive,
so the line can still be found. Commit the documents you changed, by path, or leave them uncommitted and name them
when the person wants to be asked first.
