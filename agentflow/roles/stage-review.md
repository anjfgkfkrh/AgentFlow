# Stage review
does: look at the whole change for problems that no single task shows
reads: the requirements, the plan, and the whole change since the work branched off
leaves: each problem found with its evidence, its impact and the conditions it appears under, and questions for the person
results: found | none
seat: not-the-maker
when: several tasks changed code that works together, or a requirement could have fallen between tasks
why: a check of one task sees only that task's diff, so what goes wrong between tasks passes every check. Drop this role when one agent can build and check the whole work in one go.
- found: there is at least one problem or question. A question alone counts: `none` would hide it from the person.
- none: the requirements, the plan and the whole change were read, and there is nothing to report. If one of them could
  not be read, the result is `blocked`, naming it.
- It gives no pass or fail and no severity. Impact and conditions are facts; when to fix a problem is decided later.
- Leave the code and the documents as they are. Your record is the only file you write.
- If possible, use a model from another provider than the makers'. Models of one provider tend to miss the same things.
