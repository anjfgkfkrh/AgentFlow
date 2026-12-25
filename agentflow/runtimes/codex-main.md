# Codex CLI as the main
when: the main runs in Codex CLI

What differs from the guides when you, the main session, are Codex. Read it before `guide.md`. For a child that runs in
Codex, `codex.md` is the harness doc; only "Subagents" below replaces parts of it.

## Plugin root
Two folders above the folder of the skill file you were started from: `<root>/skills/start/SKILL.md` gives `<root>`. Take
that file's real path, and write `<plugin>` and `<project>` out as absolute paths everywhere, above all in a handover.
The installed plugin is a copy: read its docs and run its scripts there, even when the project is the plugin's own
repository. A command that a guide or skill calls `/agentflow:add` is `$agentflow:add` here; tell the person that form.

## Your own model
Do not go by what you believe you are ("GPT-6"): that is not the exact name. Your session file has it, in its last
`turn_context`. This prints your model and effort, and works inside the sandbox:
```sh
python3 -c '
import glob, json, os
home = os.environ.get("CODEX_HOME") or os.path.expanduser("~/.codex")
found = []
for path in sorted(glob.glob(home + "/sessions/**/rollout-*-" + os.environ["CODEX_THREAD_ID"] + ".jsonl", recursive=True)):
    for line in open(path, encoding="utf-8"):
        try: entry = json.loads(line)
        except ValueError: continue  # a line still being written
        if entry.get("type") == "turn_context": found.append(entry["payload"])
print(found[-1]["model"], found[-1].get("effort"))'
```
- If it fails, ask the person which model this session uses. Do not guess.
- Run it before the proposal, and again when you pick up unfinished work: the person can change the model in between.
- A seat's candidate `codex` is not a model name yet. `python3 <plugin>/scripts/models.py model-id <project> codex` prints
  the name; compare that with yours ("Do it yourself or start a child" in `guide-seats.md`).

## Outside the sandbox
Your shell can write in the project and read the plugin, but not write `.git`, `~/.agentflow` or most other folders, and
it has no network. Ask to run these outside the sandbox from the start, not after a failure:
- git commands that write: `branch`, `switch`, `add`, `commit`, `merge`; and those that need the network, such as `push`;
- `permissions.py build` (it writes `.git/info/exclude`);
- `sessions.py`, `changes.py` and `audit.py add` (they write in `~/.agentflow`), and blocks or settings saved there;
- `headless.py start`, `status` and `stop` (why is in `headless.md`), and every `hc` and `tmux` command;
- everything that writes to the archive: creating it, copying, `INDEX.md`, and git in it (`git -C <archive> …`).

How to ask:
- One command per call, with no `cd`, `&&`, `;` or pipe around it, and a one-line reason the person can judge. The
  exceptions are the shell calls spelled out in Launch 4 of `herdr.md` and in `tmux.md`: ask for each as a whole.
- If it is refused, do not reach the same thing another way. Tell the person which command it was and what it is for.
- If the windows come often, tell the person, once, about two choices of theirs: opening the session with
  `codex --approve-for-me`, where an automatic review answers instead of them, or adding allow lines (`prefix_rule`) to a
  `.rules` file under `rules/` in their Codex folder. Do not edit that file yourself.

## Subagents
A configured `runtime` that can start the child comes first (`guide-seats.md`). When it does not decide, start a child that
also runs in Codex as `subagent.md` says, unless the person wants to watch it or talk to it. The approved route names the
children and their models: that is the explicit request for subagents, and for another model, that your tools ask for.
- **Launch:** `spawn_agent` with
  - `task_name`: `<no>_<seat>` of the row in `FLOW.md`, e.g. `02_build`; only lowercase letters, digits and `_` are allowed: write `-` as `_`.
    Write it in the `session` cell;
  - `message`: the handover;
  - `fork_turns: "none"`. The default, `all`, gives the child your whole conversation, and then its eyes are not fresh;
  - `model`: the name `model-id` printed. If `list_agent_models` does not list it, this tool cannot start the
    child: choose `herdr` or `tmux` or `headless` by their `when:`;
  - `reasoning_effort`: the candidate's effort. Leave it out when that is `기본` (the models.json
    marker for "the harness default").
- **Handover:** the child has your sandbox and your approvals, not permissions of its own, so do not run
  `permissions.py build`, and do not send it to "Permissions" in `codex.md`: that is for children in a terminal or
  `headless`. Leave out the `Result file:` line and add these:
```
Project: <project>
Your shell runs in a sandbox. Ask to run git commands that write (add, commit), sessions.py, and commands that need the
network or a local port outside it from the start, one command per call, with a one-line reason.
If that is refused, do not reach the same thing another way: answer `blocked` and name the command.
Never read or print secret files such as .env. Do not run hc or tmux, or start other agents unless the brief asks for it.
Before you start, read "Commits" and "Skill presence" in <plugin>/runtimes/codex.md.
```
- **Wait:** `spawn_agent` returns at once, while the child still works. Call `wait_agent` with a long `timeout_ms` (10,000
  to 3,600,000) again and again until the child's final answer is there; its last line is the result line. A wait that ran
  out of time, or ended for another reason, is not a result, and no reason to start the child again.
- **Send:** for an answer to a `question` or work sent back, `followup_task` to the same child, with the new record path.
  The new row in `FLOW.md` gets the child's existing task name.
  `send_message` does not start a turn, so a child that has finished would not act on it.
- **End:** a child that has answered needs nothing. To cut one short, `interrupt_agent`.

## Children of other harnesses
Here too a configured `runtime` that can start the child comes first. When it does not decide, use `herdr` or `tmux` if its
`when:` holds, otherwise `headless`. Read that runtime doc and the harness doc of the child.
Such a child sends the project's content to another company. Name that company in the proposal, e.g. `review(child, <model>:
sends this project's code to Google)`, get a yes before the launch, and write it under decided. The automatic review may
refuse a launch even so: write `interrupted` in its row, ask the person, and after a yes start the child in a new row.

## Project rules file
You read only `AGENTS.md` by yourself. Go through the order under "Project rules file" in `codex.md` before the proposal.
Where it says to add a line for the child, read `<project>/CLAUDE.md` yourself too, and skip the same part: it is
about commands that no longer exist. Subagents get that line as well.

## Session ledger
Leave subagents out (no `sessions.py mark` or `record`): the person's own Codex sessions could be offered for deletion too.

## Asking the person
When you need an approval or an answer, end your turn with the question and wait. Do not start the next step meanwhile.
A yes in a sandbox window, or from the automatic review, only lets that command run. It is not the person's approval of
the route, a decision, a commit they asked to see first, or a merge: ask for those in the conversation, as the guides say.
