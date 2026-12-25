# One task
when: what is checked is one task of a plan, with a brief

The maker's record is a claim. The diff and the checks you run yourself are the evidence.

## Find the whole change
1. The base is the one the handover names, else the `base` commit in the first row of this task in `work/<name>/FLOW.md`,
   the folder your record goes in. Read that file; only the main edits it. Take the first row, also when the task came
   back and has newer rows: a later base would hide the earlier attempts. If that row is only for a check (the main made
   the change itself, which has no row), its base is too late: answer `question` and ask for the right one. If both
   the diff and the status in 2 are empty, the base is wrong; it does not mean that nothing changed.
2. `git diff <base>` shows committed and uncommitted changes together; `git status --porcelain` adds new files that are
   not committed. Leave out agentflow's own records under `work/`.
3. Read the records of all rows of this task (`work/<name>/<no>-<seat>.md`). A reason may be in an earlier one.
   What the main did itself is under `## decided` in `FLOW.md` or in the commit message.
4. An uncommitted file that neither the handover nor a record names may be the person's. List it and leave it alone; do
   not ask the maker to undo it. If the change does not work without it, the maker forgot it: `send-back`.

## Changes outside the scope
List the changed files that `## scope` in the brief does not cover, and deleted files that are not under
`## files to delete`. Leave out the ones that may be the person's (4 above). Judge each of the rest:
- **No record and no line in the brief gives a reason:** `send-back`, asking for the reason or for the change to be
  undone. Ask for facts: what made it necessary, and what fails without it. If this is all you ask for, put the line
  `send-back-kind: reason only` in your record, so it is not counted as a failed try. Ask once per file: if an
  earlier review already asked, judge with what is there.
- **The task needed it:** accept it and record why.
- **Not needed:** `send-back`. Name the files and say to undo only the maker's change in them, back to the base.
  If the record says a tool changed the file and it had no changes before the task, you can put it back yourself. Look
  at its diff first: an uncommitted edit cannot be recovered. If it holds anything but the tool's change, list it and
  leave it. Record it as something you fixed yourself; nothing is left to send back for that file.
- **Needed, but it changes the design** (an interface, the data structure, an external service): `reject`. The maker
  cannot settle that alone.

## Check the work
- Rerun every check under `## done when` yourself and compare the numbers with the maker's record. List a check you could
  not run as unverified; if the verdict depends on it, answer `blocked`.
- A failing check or a condition that is not met is never a `pass`, also when another part of the brief is the reason. If
  both parts can be met, it is a small fix (below) or `send-back`. If one has to give way, answer `question` and quote
  both lines. `reject` is for an instruction that is itself wrong.
- Was a test expectation changed, or a test removed or skipped, to make a check pass? It is fine only when the brief
  asks for it.
- Were the project's rules and what the brief lists under `## decided` followed?
- Does the maker's record match the diff? Record each decision you find in the diff that the maker's record leaves out,
  and each one you made yourself. The step that updates the project documents reads them.

## A small fix
Make a small fix yourself when it is a few lines and needs no judgment, such as putting back a changed expected value.
Commit it on its own, by path, or leave it uncommitted if the person wants to be asked first. Then rerun the checks under
`## done when`. If nothing is left, the verdict is `pass`; if something is, `send-back`. Record the files, what you fixed
and why either way.

## Before you write the record
The record means this review is finished, so do these first.
- On `pass`, compare the next brief (the next unfinished task in `PLAN.md`) with what this task left: names, paths,
  behaviour, files accepted outside the scope. Correct the brief where it no longer fits, and record what you changed.
- Whatever the verdict, put a concern about another unfinished task under `## known traps` in its brief:
  `- review of <task> (<date>): <one line>`. If you did not confirm it, start the line with `(guess)`, so that its maker
  checks it instead of trusting it. Skip a line that is already there from a review that was cut off.
  If you confirmed it, also correct the sections it makes wrong (`## scope`, `## files to delete`, `## where to look`,
  `## done when`), so that the brief does not say two things, and record what you changed.
- Leave `## commands needed` and `## hosts needed` in a brief as they are: they give permissions, which are the person's
  to give. Record what is missing.
- Leave `PLAN.md` and the project documents in `docs/` as they are.
