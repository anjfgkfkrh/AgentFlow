# Docs check
does: bring the project documents in line with what changed since the commit they were last checked against
reads: the changes since that commit, the decisions left in records and commit messages, and the current documents
leaves: documents that match the code as it is now, the new base commit, and the differences the person has to settle
results: synced | needs-person
seat: think
when: behaviour or decisions that the project documents describe have changed
recommend-at-start: docs/ describes the project, and code changed since the commit in .agentflow/docs-base (or that commit is unknown)
- synced: every difference found is fixed in the documents. With a known base, look at every change since that commit,
  whoever made it, not only this work's.
- needs-person: the code and a document differ and no record says which one is intended. Leave that part as it is and
  list it; fix the rest. Picking a side would turn a possible bug into the specification.
- The base commit is one line in `.agentflow/docs-base`: the `HEAD` when the check **started**, so take it before
  editing or committing anything. Write it at the end, also with `needs-person` (the differences are listed), but not
  when you stop with `question` or `blocked`. It is local: do not stage it (`guide-records.md`, Files kept out of git).
- When the base is unknown, compare what the documents say with the current code, not only this work's changes.

## Whether to recommend it (the main, before proposing a route)
Run these in the project root, in order, and stop at the first line that settles it.
1. No `docs/` describing the project: do not recommend.
2. `.agentflow/docs-base` is missing or empty: recommend, "documentation base unknown".
3. `git merge-base --is-ancestor <hash> HEAD` fails, with any exit code but 0 (after a rebase or a squash, or a
   commit made on another computer): recommend, "documentation base unknown".
4. `git log --oneline <hash>..HEAD -- . ':(exclude)docs' ':(exclude)work' ':(exclude).agentflow'`
   prints lines: recommend, and say how many commits. It prints nothing: do not recommend.

The person answers one of three:
- add the step. When the base is unknown, the proposal says so and asks how to check: **from this work on** (at the yes,
  write the commit the work starts from, the current `HEAD`, to `.agentflow/docs-base`, so only this work's changes are
  compared), or a **full check** of the documents against the code (leave the file as it is). If the step goes first,
  there are no changes of this work yet: offer only the full check;
- the documents are **matching now**: write the current `HEAD` to `.agentflow/docs-base`;
- not this time: leave the file as it is.

Where the step goes: first, when the route's planning reads `docs/`; otherwise right before the merge, or last when
there is none. When the route already has it, there is nothing to recommend; but if 2 or 3 holds,
the proposal still says that the base is unknown and asks how to check, as above.
