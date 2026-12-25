# Seats, models and runtimes
Read this before the proposal, and when you hand a step to a seat or decide whether to do it yourself.

## Seats
A seat is the share of work one agent takes: one session at a time. A re-handover after a cut-off is a new session
of the same seat. Seats running at the same time get numbers: `think-1`, `think-2`. A flow may use other seat names.

| seat | use |
|---|---|
| `main` | the session the person opened: talks with them and moves the flow forward (you); not configured here |
| `think` | planning, investigating, diagnosing, reflecting |
| `build` | making and fixing |
| `check` | looking again with fresh eyes |

## Do it yourself or start a child
The flow places the judgment steps on seats such as `think`, `build` and `check`. Your own model is the session
the person opened; it is not configured. For each such step, compare the seat's L1 model name (`models.py seat`;
effort is ignored) with yours:
1. **Different model:** start a child. A session's model cannot change midway.
2. **Same model:** you continue, unless one of the reasons to split (below) holds this time; then start a child.
   A role with `seat: not-the-maker` has the fresh-eyes reason by default. Write the reason you used under
   `## route` as `seat <step>: <main|child> — (<label>) <reason>`; re-routing re-checks it.
3. **No candidates for the seat:** do it yourself.
Show the split and its reasons in the proposal (e.g. `think: child (<model>, (<label>) <reason>) / build, the rest: main`)
and add one line asking whether to do it all in the main instead. Doing so is an ordinary route change: get
approval as `guide.md` says.

## Reasons to split
Use these four to decide whether a step splits off, and when you change how steps are grouped into seats:
- **Fresh eyes:** an agent checking its own work rarely doubts it.
- **Large context:** fixing while carrying a long investigation blurs the work. Judge how much the step's record
  would add to the main for the rest of the route: a long investigation record versus a few lines.
- **Different model:** capability, cost, or remaining usage.
- **At the same time:** work that does not depend on each other. Work that edits the same files collides, so prefer sequential.

## Models
The candidates are the ones the person set in `models.json`. Choose among them, and show the choice in the proposal.
If the person wants a model outside them, ask whether it is for this run only or to be saved (Settings in `authoring.md`),
and read in the harness doc whether a child can be started with it. `python3 <plugin>/scripts/models.py seat <project> <seat>`
prints `<rung> <model> <effort> <pool>` per line, L1 first; no lines means no candidates. Start at L1.
Moving to a later rung is a re-route (`guide.md`): show it with the reason and get approval.
- Several candidates in one rung: pick by remaining usage of each pool. Without a tool that shows usage,
  take the first candidate.
- The `check` seat can take a model from a different provider; it shares fewer blind spots with the maker.
  Mention this when the person sets up models.

## A first `blocked`
If the flow lists where `blocked` goes, follow that; otherwise read the record before handing anything over again:
- It names missing capability (the task was too hard for the model): propose the next rung of that seat
  (`models.py seat` lists the rungs) as a re-route, with the reason.
- It names missing input or a decision: ask the person, then hand over again with the answer.
- A second `blocked` for the same reason goes to the person.

## Choosing a runtime
A runtime is how a child is started, sent work, waited on and ended. Choose it for each child, before the proposal.
- The model decides the child's harness. Of the docs of kind `runtimes` (`check_blocks.py paths <project>`), those with a
  Launch section (e.g. `subagent`, `headless`) are runtimes; each of the others describes one harness (a `-main` one is
  for a main session). Read the doc of the **child's** harness (start command, model names, resuming) with the runtime
  doc; do not choose it as the runtime. If the runtime doc asks for a line in the handover, add it.
- If `check_blocks.py config <project>` has `runtime` and that one can start the child's harness, use it. Otherwise
  pick a runtime by its `when:` line.
- None can start it: propose another candidate of the seat, or doing it yourself; after approval, a re-route (`guide.md`).

## Handing work over
Give the child exactly these, as paths unless said to be inline:
- the role doc (one per role it takes);
- the recommended methods for its roles (the flow's `## methods` plus any added), and inline, like a skill list,
  the `when:` line of **all** methods of those roles (`check_blocks.py catalog <project>`), each with its path
  (`paths`, kind `methods`); the child reads the body only of the ones it picks;
- the inputs, the project, any path the flow's `## notes` say to pass, and what the person asked about how to do the
  work, quoted (e.g. "ask me before you commit");
- the main's hypothesis, if any, marked "the main's guess, for reference; check it yourself";
- the **remaining** API amount: `api-cost-limit` (`check_blocks.py config <project>`) minus the `real-conditions:`
  costs so far (seat records and decided). Say paid calls within it need no question and going over is a
  `question`. No limit: pass the person's answer under decided; with none, "a paid call is a `question` first";
- when the seat takes several steps in a row, the route's reasons (the `## route` lines in `FLOW.md`, labels included);
- the record to leave (`work/<name>/<no>-<seat>.md`) and the `seat-record` template for it
  (`check_blocks.py paths <project>`, kind `templates`), and `<name>` (records move to `<archive>/<name>/`), saying "in
  lessons and decisions, cite records as `<name>/<file>` inside the archive, not `work/` or an absolute path";
- `child-rules` (kind `templates`), by path: the rules every child follows. Do not retype or shorten them in the handover.

Leave the flow doc out: the child does its roles; routing is yours. If the person allowed something outside the project,
quote their answer from under decided; your own judgment allows nothing. Then add the row to `FLOW.md` (`guide-records.md`).

## Asking before a commit
When the person asked to be asked before a commit, whoever makes a change leaves it uncommitted, and only you commit.
- Tell the check which files changed and that they are not committed. When it passes, show the files and the verdict,
  ask once, and commit those files by path after the yes. A verdict that sends the work back follows the flow first; if
  the person wants something else, hand it back to the maker.
- A yes covers only the files shown. For files changed later (e.g. project documents written after the check), or on a route
  with no check, ask before `merge`, in the same message if you like; with no `merge`, before you end the flow, `FLOW.md` or not.

## Talking to a child directly
Usually you are the only window to the person; a child's questions come back as `question` and you relay them.
- When the person wants to talk to a child, or one seat keeps asking questions, offer direct talk.
- It works only on a runtime that can resume a session. The runtime doc says how to open the child's session.
  Add to the handover: "The person may come in and talk with you. When done, write the record."
  Leave that row alone until the person returns and says to continue; then read the record and go on.
- On a runtime that cannot resume, relay `question` instead: show it as is, pass the answer back.
- If the person said at the start they want to talk directly, start that seat on a resumable runtime.
