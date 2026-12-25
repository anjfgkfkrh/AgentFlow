# From a brief
when: the work comes as a written brief

The brief and the places it points to are the instruction. Follow what `## decided` says.
If two parts of the brief disagree and both can be met, meet both and record how. If one has to give way, answer
`question` and quote both lines: do not pick one yourself.

## While you work
1. Run `git status --porcelain` before the first change. Files it already lists are someone else's work, unless the
   handover or an earlier record of this task names them. If you have to change one of those files, answer `question`
   first: a commit by path takes the whole file, their edits too.
2. Take each checkpoint in order. Run its check and the `## done when` checks that can hold by then; after the last
   one, all of them. When they pass, commit the files you changed, by path: `git add -- <path>` for a new file, then
   `git commit -m "<message>" -- <path>…`. That keeps other people's edits out of the commit.
   If the handover says the person wants to be asked before a commit, commit nothing and list the files in the record.
3. Change only what `## scope` covers, and leave `PLAN.md` and the folders of other tasks alone. If the task cannot be
   done without a change outside the scope, make it, commit it with the rest, and note it at once, before it is forgotten:
   `- outside the scope: <file> — <what changed> — <why the task needs it>`
4. After each check, build or formatter, run `git status --porcelain` again. If the tool changed a file outside the scope
   that the task does not need, note it the same way, say whether step 1 already listed it, and leave it uncommitted.
   Do not revert it: that could erase work that was already there.
5. Delete only the files under `## files to delete`, and files you made yourself.
6. A `(guess)` line under `## known traps` is not a fact. Check it before you rely on it, and record whether it held.
7. Leave the project documents in `docs/` as they are, unless changing them is the task. They are brought up to date
   once for all tasks; what you record is what that step reads.
8. Do not merge or push. That needs the person's yes.

## When a check fails
Fix it yourself when all of these hold:
- the error is in what you changed for this task;
- the message shows the cause;
- the fix changes no existing test expectation and no interface, unless the brief asks for that change;
- it is fixed within two tries.

Otherwise stop and answer `blocked`. Do the same when a bug from an earlier task is in the way, or the brief does not
match the code. Write facts only: how to reproduce it, the output as printed, what you tried and what each try showed.
Add where things stand: checkpoints done, last commit, files left uncommitted.
Keep a guess apart from the facts: start it with `(guess)` and say how to check it. Leave out one you cannot say that for.

## What to record
- Each check: the command and the numbers it printed, copied as they are. The review compares them with its own run.
- The `outside the scope` lines, and every decision the brief did not make, with its reason.
- What you found: traps, and bugs that were there before you.
- What the next tasks need to know: names, paths or behaviour that came out differently from the plan.

## When the task comes back
The review's record says what to do; the brief still holds. Change only what it names, rerun all `## done when` checks,
and add a new commit (or leave it uncommitted, as in 2).
- To undo a change, take out your own edits, not the whole file if it also holds someone else's.
- If it asks for a reason, answer with facts: what made the change necessary, and what fails without it. When nothing
  else is asked, there is nothing to commit; the result is still `done`.
