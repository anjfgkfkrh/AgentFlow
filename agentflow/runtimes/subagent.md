# Subagent
when: the main has a subagent tool and the child runs in the same harness

A child is started with the harness's subagent tool and lives only while the main waits for it.
Harness details (arguments, model names, reading plugin files) are in the harness doc, e.g. `claude.md`,
`codex-main.md` or `agy-main.md`. Where it differs from this doc (e.g. the tool returns at once), follow that doc.

## Launch
Start a child with the subagent tool and give it the handover text from `guide-seats.md`.
Take the model from the candidates of `models.py seat <project> <seat>`.
Arguments differ by harness; read the harness doc.

## Send
Send one handover text, as `guide-seats.md` "Handing work over" says. A follow-up to the same child is possible
where the harness supports it (see the harness doc); otherwise start a new child and add a new row in `FLOW.md`.

## Wait
Wait until the tool returns. Nothing else is needed.

## End
The child ends when the tool returns.

## Alive
The child lives only while the main is waiting. If the main restarts and the record is missing,
the child was cut off (see `guide-records.md`).

## Person direct entry
Not possible: the person cannot enter a subagent. Relay `question` for the child: show it as is, pass the answer back.
If much direct talk is needed, propose a runtime that can resume a session.

## Result
Read the result line from the last line of the tool's returned value. No result file is written.
