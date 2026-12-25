# Plan gaps
when: a written plan with briefs exists

The plan is `work/<name>/PLAN.md`, and each task's brief is `work/<name>/<task>/brief.md`. Read the requirements first,
then the plan, then every brief, so that you know what was asked before you see how it was split.

## What to look for
- **Gap:** something the requirements ask for that is in no task's goal or `## done when`. One under
  `## left out` in `PLAN.md` is settled only if the requirements themselves put it outside this work, or a line under
  `## decided` in `FLOW.md` names that requirement. Otherwise the planner left it out on its own: write it as a question
  for the person, with the planner's reason.
- **Conflict:** two briefs with overlapping `## scope` and no good reason under `## decisions`; a task placed before one
  it needs; a later task that expects something else than an earlier one leaves (names, data, behaviour).
- **Cannot be confirmed:** a line under `## done when` that no command or look can settle.
- **Does not fit:** something under `## decided` or `## decisions` that disagrees with the code as it is now or with the
  requirements.
- **Ambiguous:** the requirements can be read in two ways and the plan picked one without saying so. Do not guess the
  answer; write it as a question for the person. An open choice the plan already puts to the person is fine.

## How to write it
At most ten points in all, the most important first, because the person reads every one of them.
```text
1. [gap | conflict | cannot be confirmed | does not fit] <task or PLAN> — <one line> (evidence: <file>: <section>)

questions for the person:
- <question, with the two readings> (evidence: <file>: <section>)
```
Write "none" under a part that is empty. Check each point against the file it cites before you write it. Leave out
one you cannot cite evidence for: checking a wrong point costs the planner as much as a right one.

## What to leave out
A new plan, requirements nobody asked for, remarks on wording or format, and severity.
