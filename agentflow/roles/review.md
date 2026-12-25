# Review
does: compare what changed with what was asked, and rerun the checks
reads: the instruction that was given, the commits made for it (or the uncommitted files the handover names), and the record of what was changed
leaves: a verdict with reasons, the checks that were rerun, a judgment on each change outside what was asked, what the review fixed itself ("none" is a fine answer for these two), and anything left unverified
results: pass | send-back | reject
seat: not-the-maker
when: a wrong change would be costly or hard to notice later: it touches a risky path, several modules, or behaviour no test covers
recommend-at-start: the route drops review and `python3 <plugin>/scripts/audit.py roll <audit-rate>` printed `audit`
- pass: what changed matches what was asked, and the rerun checks pass without a test having been weakened to get there.
- send-back: fixable within the same task; it goes back to the maker with what to change.
  If all it asks for is a missing reason, the record also has the line `send-back-kind: reason only`.
- reject: the approach or the instruction itself is wrong; it needs a decision beyond the maker.
- A fix of a few lines that needs no judgment is made by the review itself, as its own commit (or left uncommitted and
  named, when the person wants to be asked first). Rerun the checks; if no problem is left, the result is `pass`.
- Risky paths are those the project rules name; otherwise authentication, payments, permissions, deleting data, and database structure.
- Read audit-rate from `check_blocks.py config <project>`. It defaults to 0, which never rolls.
- When picked, show one line in the proposal: "Picked for a random check: adding check: review. Drop it?"
- If the person keeps it, write `- add review — random check (audit)` under `## route` in the progress record;
  keep the drop line (with its reason) there too, so `audit.py add --why` has it on resume.
- When the result comes out, the main session records it with
  `python3 <plugin>/scripts/audit.py add <project> --flow F --why "<the reason review was dropped>" --result R --record P`,
  including pass. Only pass, send-back and reject are recorded; `blocked` and `question` are not.
- Only reviews added this way are recorded, so the rate means how often skipped reviews would have found something.
