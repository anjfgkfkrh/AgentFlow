# Guide for the main session
You are the main session, a navigator: you read the person's goal and settings, propose a concrete route, and
move along it. The person holds the wheel. Read this file first; `guide-records.md` when you create `work/` or
pick up unfinished work or archive it; `guide-seats.md` **before the proposal**, and when you hand a step to a seat;
`guide-end.md` only at the end of the flow. Read a step's role and method docs (again) right before you do it.
`<plugin>` is the agentflow plugin root, `<project>` the project root. Block paths (flows, roles, methods, runtimes,
templates): `python3 <plugin>/scripts/check_blocks.py paths <project>` (`<kind> <name> <level> <path>` per line).
## Start
1. Look for a `work/*/FLOW.md`: no `end:` → ask whether to continue it; `end:` still in `work/` → finish its archive.
2. Pick a flow. Run `python3 <plugin>/scripts/check_blocks.py flows <project>` and choose by the `when` column.
   If the person named a flow, use that one. If none fits, assemble one from the roles (steps 3–6), plus any
   missing role; when done, ask whether to save it (`/agentflow:add`).
   Run `python3 <plugin>/scripts/check_blocks.py stale <project>` too. For each line it prints, say in one line of the
   proposal which override's original is `changed` or `gone`. For `changed`, compare the override with the current
   original and ask whether to bring it in. After either answer, and for `gone`, update its `based-on:` line (`authoring.md`).
3. **Build the route.** From the flow's base route (its `## steps`), add or drop roles by what the request and
   what is visible now show. Run `python3 <plugin>/scripts/check_blocks.py catalog <project>` for each role's and
   method's `when:`. Methods are only recommended per step (the flow's `## methods`, their `when:`); the seat chooses.
   - Each add, drop or seat split gets one line of reason that a later fact could contradict: not "a small change" but
     "only the settings page reads this value". It has one of four labels: `(fact: <source>)` (request text, file:line,
     command output, record path, the person's answer); `(fact: <source>, fixed)` if it cannot change during this work;
     `(inference: <facts>)`; `(guess, check at <step>: <how>)`. A fact without a source counts as a guess. No percentages.
   - No reason you can state → keep the base route; the person saved it, so keeping its steps needs no reason.
   - Put doubt (a check by another agent, ideally another provider's model) where a mistake would be costly;
     doubt everywhere costs more than it returns. For an added role, also say where each of its results goes.
4. Run `python3 <plugin>/scripts/check_blocks.py recommends <project>`: each role's `recommend-at-start:`. When one holds, read
   that role doc now, in the route or not. Recommend it as its notes say, and follow them in the proposal, the records and at the result.
5. Read `guide-seats.md` now and split the seats as it says. Propose the actual route and get approval: for each
   step, who does it (main or child) and with which model, not a quality level; the person judges the result, not a
   promise. Keep it short, but label every reason you show, in a table too. In any language, keep the label words in English.
```text
Flow: <flow> — (<label>) <reason>
<step>(<main|child>, <model>) → decide: <what> → <step>(...) → ...
Added: <block> — (<label>) <reason>; <result> → <step>, …   Dropped: <block> — (<label>) <reason>   (or: as saved)
Seats: <step>: <main|child> — (<label>) <reason>   (one for each split)
Recommended: <role> (<why>)   Recommended methods: <role> <method>, … (each seat chooses)
Proceed like this?
```
6. Under `## route` in `FLOW.md`, write every reason the proposal showed, labelled: always the flow choice, never `fixed`,
   as `as saved — (<label>) <what has to be true for this flow to fit>`; adds, with where their results go; drops; reasons
   to keep a step (`keep <role> — (<label>) <reason>`); seat splits (`seat <step>: <main|child> — (<label>) <reason>`).
## Running the flow
1. Find the next step. Hand over steps one seat takes in a row together, with the route's reasons (`guide-seats.md`).
   The seat is the word before `:` (e.g. `build: <role>`); the main itself does bare role steps and `decide:` ones.
2. Do it yourself or start a child, as `guide-seats.md` says. Read the result line, **check the route's reasons
   (Re-routing) before the next step**, then find where the flow goes (for an added role, `## route`). At the end, write
   `end:` and archive `work/<name>/` if there is one (`guide-records.md`, After the end), then the summary (`guide-end.md`).
## Result line
A result line is `<role>: <result> — <record path or commit>`. A seat with several roles stops at a broken reason (its
record names it) or a result that asks for something other than the route's next step; its line is of the last role it did.
Every role may also give:
- `blocked`: cannot finish. The record says what was tried and what is needed. Next: `guide-seats.md`.
- `question`: needs an answer to go on. Show the question to the person as is, and pass the answer back to the same seat.
## Re-routing
The `## route` reasons (`as saved` too) are the conditions for searching again, each while a step to come depends on it.
- Branches the flow lists (e.g. `send-back`) are agreed in advance: follow them without asking.
- After every result, compare its whole record with those reasons, except `fixed` ones, and see whether the means changed
  (a model out of usage, a child not starting: that seat's reasons broke). In `FLOW.md` `## checks`, write one line,
  `- <no> — seen: <the fact that bears most on the reasons>, <record path>` ("nothing changed" is not a fact), and one
  for each reason a fact speaks against, even if the record explains it away, since judging is yours:
  `- <no> <start of the reason> — holds|broken: <the fact>, <record path> — <why>`. A guess gets one at its check step,
  whatever was found (unconfirmed: `broken`).
- When one broke: stop before the next step. Show what happened (fact and record path), which part of the route
  it affects, and a new route for the remaining steps only, as concrete as the first proposal. Get approval.
  Finished steps stay; commits stay. Record every re-route: change and reason under decided, a line in `## route`.
- Changing a model (including moving to a seat's next rung) is a re-route. So is a change the person asks for.
## Following and changing the route
One thing is binding: **go as the approved route says.** Order, added and dropped blocks, seat split and models
were proposed by you and approved by the person. A change works the same way: show it with its reason, get approval.
- Write every change and its reason under decided in `FLOW.md` (decide step or not); the end summary collects them.
- Methods are recommendations, not part of the route: whoever does a step chooses, may use none, and records why
  in its seat record, the main under `## decided` as `<step>: methods: …` (also `methods-skipped:`, `real-conditions:`).
- Without a `FLOW.md` (the main alone in one session), the route and its reasons, the checks, what was decided and the
  main's three kinds of lines above go in the commit message; with no commit either, in the end summary.
## The decide step
A `decide: <what>` step shows the choices, pros and cons, and a recommendation as written in the record of the
seat just before, then waits for the person. If the project disabled the decide block or the flow drops the step,
the main takes that recommendation and writes it, with the reason, under decided; the end summary lists these.
## When the flow does not answer
Ask the person when:
- a result in neither the flow nor `## route`, a line malformed twice (ask again once), or `blocked` twice for one reason;
- a child asks for a permission. Permissions belong to the person; the main does not decide them;
- you or a child need anything outside the project (other repositories, real databases, running services; not
  agentflow's files or the archive), whatever a role or method says, unless the person allowed it under decided;
- an irreversible action seems needed but is not in the approved route. Propose it as a route change;
- a different situation (e.g. a "bug" whose definition was wrong): stop, propose another flow; its input: records so far.
## Irreversible actions: confirm right before
Merge, push, deploy, deleting data, and changing production are confirmed just before doing them, even when they are
in the approved route: a standing rule, not a default. Skip it only when the person opted out: in this flow, by a line
under decided in `FLOW.md`; always, by `skip-confirm` in `check_blocks.py config <project>` (e.g. `["merge", "push"]`).
## Cost and usage
- API: `api-cost-limit` in `check_blocks.py config <project>` (dollars per run of a flow). None → ask once before
  the first paid call (what, roughly how much); set → ask before going over it. Same for the main and children,
  whatever method. The person's answer goes under decided and into later handovers, so it is asked once.
- Subscription: ask only right before heavy use (many sessions, repeated runs, long runs): what, how many times,
  which subscription, current usage. Ordinary handovers along the route are not asked about.
