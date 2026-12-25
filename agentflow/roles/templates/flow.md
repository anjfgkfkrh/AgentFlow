# <name>
flow: <flow> | start: <commit>
goal: <what this work should achieve>
input: <requirements document, symptom text, or known-issue numbers>

| no | task | seat | roles | model | base | session | result |
|---|---|---|---|---|---|---|---|
| 01 | - | think | investigate | <model> | - | <session id, pid or terminal> | investigate: cause-found |

## route
- as saved — (<label>) <what has to be true for this flow to fit>
- add <role> — (<label>) <reason>; <result> → <step>, <result> → <step>
- drop <role> — (<label>) <reason>
- keep <role> — (<label>) <reason given in the proposal for keeping it>
- seat <step>: <main|child> — (<label>) <reason for the split>

## checks
- <no> — seen: <the fact that bears most on the reasons>, <record path>
- <no> <start of the reason> — holds: <the fact against it>, <record path> — <why it still holds>
- <no> <start of the reason> — broken: <the fact against it>, <record path> — <why it no longer holds>

## decided
- after <no>: <the answer to a decide step or a question about a result> (<who decided>)
- <anything else decided> (<who decided>)
- <step>: methods: <method> — <why chosen>   (a step the main did itself; also methods-skipped:, real-conditions:)

- Add one row each time work is handed over. A re-handover is a new row. Earlier rows are not edited.
- base: for rows that change code, the HEAD at handover. The first such row of a task (of its newest round, if the
  flow starts new rounds) is the review and rollback baseline.
- result: filled in by the main session as `<role>: <result>`. A row with an empty result is unfinished.
- route: always the flow choice (the `as saved` line, even next to adds and drops), how this run differs from the
  flow's base route, and every other reason shown in the proposal, each with its label: (fact: <source>),
  (fact: <source>, fixed), (inference: <facts>) or (guess, check at <step>: <how>). Keeping a base step needs no
  reason; write a `keep` line only when the proposal gave one. `as saved` is never `fixed`.
- checks: after each result, one `seen` line, never "nothing changed"; then one line for each reason a fact speaks
  against, while a step still to come depends on that reason. A guess gets such a line at its check step, whatever was
  found (broken if not confirmed). <no> is the row, or the step name for a step the main did itself; a broken one means
  re-route (guide.md).
- When the flow ends, the last line is `end: <date>`. Without it the flow is not finished.
- Only the main session edits this file.
