# Confirm first
when: the problems come from a review of the whole change or a known-issue list

A reported problem is a claim. Read the code it points to before you believe it or drop it.

## 1. Questions first
Put the open questions of the list to the person in one `question`: for each, the readings, what the code does now, and
your recommendation. Skip those the handover already answers. Grade nothing before the answers are in; they can change
what counts as wrong.
- The answer differs from what the code does: it becomes a problem of its own, already `true`.
- It agrees: there is nothing to fix.

List every answer in your record. The main keeps them under `## decided` in `FLOW.md`; leave `docs/DECISIONS.md` as it is.

## 2. A verdict for each problem
Read the evidence, the code around it and the requirement, then give one verdict:
- `true`: the code does what the problem says. Cite the line that shows it, or, for something missing,
  where you looked for it.
- `not true`: cite the file and line that rule it out, with one line of reasoning. Without that it is not `not true`.
- `needs a real run`: only a real terminal, service, network or device can settle it, or no test can show it. Do not
  fix it. List it under the heading "needs a real run" in your record, with what to try; the person looks at that list
  when deciding on the result.

## 3. Fix now or put off
Among the `true` ones, `fix-now` is:
- a feature that does not work, or gives a wrong result, when used the way the requirements describe;
- any data loss or security problem, even if it takes misuse or a rare condition to reach it.

Put off the rest, also when the fix looks cheap: each fix costs a handover and a check, and can break something else.
A problem the person picked from `docs/KNOWN_ISSUES.md` was graded when it was written there. If it is `true`, it is
`fix-now`. With any other verdict, leave its entry in the file and add what you found; taking it out is for the person
to decide. If a number they gave is not in the file, answer `question`.

## 4. Write down what is put off
Put it in `docs/KNOWN_ISSUES.md`, in the language and item form of that file. If the file does not exist, copy the
`known-issues` template (`check_blocks.py paths <project>`, kind `templates`).
- An uncommitted change in this file that neither the handover nor a record names may be the person's: leave it and
  answer `question`.
- Take the number from the line near the top that gives the next one, and raise that line by one. It only goes up,
  because commits and records refer to old numbers.
- The source is `<name>/<file> <number in the list>`. If an entry has the same source, or describes the same problem, do
  not add another; cite its number.
- Copy impact and conditions from the list, corrected by what you saw. Use the "recommended" line of the form for a
  problem that breaks a feature only when it is used outside the requirements.

Commit the file by path, or leave it uncommitted and name it when the person wants to be asked first.

## 5. A brief for each `fix-now` problem
Write `work/<name>/F01/brief.md`, then `F02` and so on, from the `brief` template. Go on from the highest number already
there, and keep a brief that is there for the same problem. A short one is enough. Besides the sections below, fill in
`## goal`, `## where to look` (the evidence and the requirement) and `## known traps` (start a cause you only suspect
with `(guess)`). If you left `docs/KNOWN_ISSUES.md` uncommitted, say so, or the maker takes your change for someone else's.
The project's checks are the ones the task briefs ran, else those in the project rules or README; if there are none, ask.
Under `## commands needed` and `## hosts needed`, copy from the task briefs what these checks need and `## decided` in
`FLOW.md` lists as approved. Anything else there is the person's to give: ask with `question`, and add it after a yes.
The maker sees only the brief, so it also carries what an entry for an unfixed problem needs.
```text
## done when
- `<reproduction test>` failed before the fix (output in the record) and passes now
- <the project's checks> pass
- or the problem ended as "not reproduced" or "not fixed", as written under decided

## scope
`<code paths>` `<test path>` `docs/KNOWN_ISSUES.md`

## decided
- <the person's answer, if the problem comes from one>
- Not reproduced: the test does not fail, also after a second look at the test itself. That does not show the problem
  is not real. Take the test out, change no code, write `needs a real run: <problem> — <test tried>` in the record,
  and answer `done`.
- Not fixed: the problem is still there after two tries. Undo your own changes for this brief, with `git revert` for
  commits, so that no failing test stays. Put the problem in `docs/KNOWN_ISSUES.md` as the next line says, with
  the date, what was tried and why it stopped. Commit that (or leave it uncommitted, if the person wants to be asked
  first), and answer `still-reproduces`, not `blocked`.
- That entry: first look for one with the same source or the same problem, and if there is one, add the attempt to it.
  Only if there is none, add a new one in the form of the file, with the next number the file gives, and raise that line
  by one: <place>, <impact>, <conditions>, source `<name>/<file> <number in the list>`. If the file is missing, copy
  <path of the known-issues template> first.
- <only if the problem is already in the file: it is K<number>. When fixed, take the entry out and leave the next-number
  line as it is. When not fixed or not reproduced, add the date and what was tried to that entry; do not add another>

## checkpoints
1. Write `<reproduction test>`: <input and steps> should give <expected> and gives <actual>. It fails for that reason.
2. Fix the cause. The test and the checks pass, and the same steps by hand give <expected>.
```
