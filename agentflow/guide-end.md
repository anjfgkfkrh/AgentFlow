# Ending a flow
Read this when the flow has reached its end, after the archive, if there is one; again if you read it earlier.
## End summary (four parts)
1. What was done, and the changes made to the route with their reasons (from decided). Also the `methods:` lines
   (`none` ones too) and every `methods-skipped:` line with its reason, from seat records and decided.
2. Records left (archive paths, commits), and the full path of every temporary folder left outside the project, yours
   and those in the seat records (`## not done`), so the person can delete them.
3. **not done**: always list three things, each "none" if empty: steps the route dropped, checks not run, and
   anything used in place of real conditions (fake data, another launch path). Next to the last, the real
   conditions used and their rough cost (`real-conditions:`).
4. Blocks not included (offered or available but not used; skipped methods are in 1).
## Saving what changed
1. Collect what this run chose to change, with the reasons: blocks added or dropped, seat splits, models the person or
   a re-route chose, things the person said not to ask about. They are in `FLOW.md` (now in the archive; `## route`,
   `## decided`), else in the commit message or the summary. Leave out what was not a choice made this run: a split
   `guide-seats.md` gives by default (a different model, `not-the-maker`), a step added by a role's
   `recommend-at-start:`, and changes the flow's `## notes` already describe. Nothing left → skip the rest, ask nothing.
2. Read the earlier unsaved changes: `python3 <plugin>/scripts/changes.py list <project> --flow <flow>` prints
   `<id>\t<date>\t<flow>\t<change>\t<why>` per line. Then show the changes and ask whether to save each one, as
   a block or in the config, for this project or for all of the person's projects. If an earlier line is the same
   change (you judge by meaning, not wording), say how many times it has come up, this run included, e.g. "this is
   the second time, saving is recommended".
3. Saved ones: write them the way `/agentflow:add` does, then drop their earlier lines, if any:
   `changes.py remove <project> <id> ...`. An id that is no longer there is an error and removes nothing: list again.
4. The others: one line per change, so the next run can see it. Single quotes keep the text as it is (backticks, `$`,
   double quotes); write a single quote inside as `'\''`.
   `changes.py add <project> --flow <flow> --change='<what changed>' --why='<reason>'`
## Sessions this flow started
After the summary, if children were started in sessions of their own. `<name>` is the one of `work/<name>/`.
1. End the children still running (the runtime doc, End). Then list the sessions:
   `python3 <plugin>/scripts/sessions.py list --project <project> --stage <name> --tag agentflow`
   Nothing printed → skip the rest. Otherwise show every line (number, harness, date, title) and ask whether to delete
   them all or which numbers to keep. Delete nothing before the answer: a deleted session cannot be brought back.
   The last line, `목록: <code>` ("list"), is for you: it stands for exactly the sessions you showed.
2. Run the answer with the same options as `list`, and the code of the list the person saw:
   - delete all: `sessions.py clean --project <project> --stage <name> --tag agentflow --shown <code>`
   - keep some: the same with `--shown <code> --keep <no>,<no>`
   - keep all: the same with `--shown <code> --forget`, which only takes them off the list
   If it says that the list changed (`목록이 바뀌었다`), nothing was deleted and the answer no longer counts, since the numbers
   have moved: run `list` again, show it, and ask again. Never put in a code from a list the person has not seen.
3. If it prints `실패:` ("failed") lines, show them. Those sessions stay on the list.
