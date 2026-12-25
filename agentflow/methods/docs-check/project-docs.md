# Project documents
when: the project keeps SPEC, DECISIONS or STATE documents under docs/

The documents are `docs/SPEC.md`, `docs/DECISIONS.md` and `docs/STATE.md`. Change only these, and write what you add
in the language of the document it goes into.

## Before you edit
1. Note the current `HEAD`; it becomes the new base commit.
2. Run `git status --porcelain docs`. An uncommitted change that neither the handover nor a record names may be the
   person's. Leave it and answer `question`.
3. A document that does not exist is not created. Note it in your record.

## Gather
- The changes since the base commit, without agentflow's own files:
  `git diff <hash> -- . ':(exclude)work' ':(exclude).agentflow'` (it shows uncommitted ones too). Open code only where
  the diff points. With no usable base, read the documents and check what they say against the code.
- The records of this work in `work/<name>/`, and the commit messages since the base (`git log <hash>..HEAD`).
- Decisions are in `## decisions` of `PLAN.md`, `## decided` of each brief and of `FLOW.md`, the maker's "decisions
  nobody had made" and the review's decisions. Take only what still holds in the final work: not one from an attempt
  that was rejected or replaced, nor a choice nobody settled.
- Changes from earlier work have no record in `work/<name>/`. When a commit message cites `<name>/<file>`, read it in
  the archive (`guide-records.md`, After the end, says where it is).
- A commit made outside agentflow may have no record. A message that states the intent is evidence; cite the commit.

## STATE.md
Rewrite it as what is there now instead of appending: someone reading it wants the present, and the history is in the
archive. Take out progress and retry notes of finished work. Lines about other work still unfinished under `work/`
stay.

## SPEC.md
Change only behaviour that the records support, where it is missing or different. A difference in the code with no
record of intent is listed for the person, not written in (`needs-person`).

## DECISIONS.md
- Add each recorded decision that is missing, with its source: `<name>/<file>` inside the archive (the handover gives
  `<name>`), or the commit hash when there is no record file.
- When a new decision overturns an old line, end the old line with `→ superseded: <new decision>`. If the document
  already marks this another way (such as `→ 대체됨`), use its mark. The line stays where it is.
- When a later task of the same work overturned an earlier one, add only the later decision and cite both.
- If it is not clear that a line was overturned, or a line added by this work disagrees with the code, leave it and
  list it for the person.
- Leave lines already marked as they are.

## Finish
Commit the documents you changed, by path, or leave them uncommitted and name them when the person wants to be asked
first. Either way, write `.agentflow/docs-base`. In the record, say what you changed in
each file with its source, and list what the person has to settle as `- <file>: <difference> — <evidence>`.
