# Antigravity CLI (agy) as the main
when: the main runs in Antigravity CLI

What differs from the guides when the main runs in agy. Read it before `guide.md`. For a child in agy, read `agy.md` too.

## Reading the guides
Read one file, or run one script, per call. A tool output over about 10,000 characters loses its middle: each guide fits, two
together do not. If a result says it was truncated, read the `output.txt` it names, in parts, before you go on.

## Plugin root
Two folders above the folder of the skill file you started from. It is an installed copy: use its docs and scripts, even when
the project is the plugin's own repository. Write `<plugin>` and `<project>` out as absolute paths, in handovers too.

## Your own model
This prints the exact name of your model, such as `gemini-4-neon-medium`, and works inside the sandbox:
```sh
python3 -c '
import json, os; found = []
for line in open(os.path.join(os.environ["ANTIGRAVITY_APP_DATA_DIR"], "brain", os.environ["ANTIGRAVITY_CONVERSATION_ID"],
                              ".system_generated/logs/transcript.jsonl"), encoding="utf-8"):
    try: entry = json.loads(line)
    except ValueError: continue  # a line still being written
    if entry.get("model"): found.append(entry["model"])
print(found[-1])'
```
- Write this name in the proposal and records, not "this session" or the readable name agy tells you to use: seats go by it.
- To compare it with a seat's model, drop `agy:` and the effort (`-low`, `-medium`, `-high`, `-xhigh`) from both.
- Run it before the proposal and when you resume unfinished work: the person can switch models. If it fails, ask the person.

## Outside the sandbox
Your shell sees only the project, `/tmp` and this plugin. The rest looks as if it did not exist: `~/.agentflow`, the archive,
other projects, logins, programs in the home folder (`claude`, `codex`, `hc`, `node`). So "not found" inside the sandbox is not
a `fact`: before you have looked again outside, do not write it as one, and do not change a seat or model because of it.
Run these with `BypassSandbox: true` from the start, not after a failure:
- every script in `<plugin>/scripts`: they read the person's settings in `~/.agentflow`, and some write there;
- looking whether a program is there (`command -v claude`), and builds and tests that use tools from the home folder;
- git commands that write (`.git` is read-only inside), everything that needs the network, and every `hc` and `tmux` command;
- reading and writing in `~/.agentflow` and the archive, git included. Your file tools must not write outside the project.

Run one command per call, with no `cd`, `&&`, `;`, pipe or `$(…)`, after one line that says what it is for. The exceptions are
the calls spelled out in `herdr.md`, `tmux.md` (its look too) and `agy.md` (Launch 4, Send, the waiting loop): run each of them as a whole, as written.
- Calls sent together can run at the same time. If one needs another's result (`permissions.py build`, then `mark`), wait for it.
- If a command is refused, do not reach the same thing another way. Tell the person which command it was and what it is for.
- `Step was canceled` is no proof: the command may still have run. Look at what it would have changed before you run it again.
- If a script stops with `… a sandbox that hides <path>`, run it again outside. Tell the person, once, that the `read_file(…)`
  line it prints would make the folder readable inside; do not edit their agy settings yourself.

## Subagents
A configured `runtime` that can start the child comes first (`guide-seats.md`). When it does not decide and the child's model
is a Gemini one too, start it as `subagent.md` says, unless the person wants to watch it or talk to it. The approved route
names the children's models: that is the explicit request for another model your tool asks for.
- **Launch:** write the row in `FLOW.md`, call `invoke_subagent`, write the `conversationId` it returns in the `session` cell,
  and only then end your turn. Give it `TypeName` `self`, `Role` the row and seat (e.g. `02 check seat`), `Prompt` the handover,
  `Workspace` `inherit` (the others work on a copy), and always `Model`: the readable name that `agy models`, run outside,
  prints next to the seat's model, e.g. `Gemini Neon (Low)` for `agy:gemini-4-neon-low`. If the tool does not offer that name,
  as with `agy:claude-…`, choose `herdr` or `tmux` or `headless` by their `when:`. The child does not get your conversation.
- **Handover:** the child has your sandbox and approvals, none of its own: no `permissions.py build`, no `Result file:` line. Add:
```
Project: <project>. Read one file per call: a long output loses its middle.
Your shell runs in a sandbox that shows only the project, /tmp and the plugin; "not found" there proves nothing. Use
`BypassSandbox: true` from the start, one command per call, after a line saying what it is for, for git commands that write,
scripts in <plugin>/scripts, programs installed in the home folder, and commands that need the network or a local port.
If that is refused, do not reach the same thing another way: answer `blocked` and name the command.
Never read or print secret files such as .env. Do not run hc or tmux, or start other agents unless the brief asks for it.
Before you start, read "Commits" and "Skill presence" in <plugin>/runtimes/agy.md.
```
- **Send:** add the new row to `FLOW.md` with the same id, then `send_message` to it, with the new record path. It wakes a
  child that has finished. **End:** nothing to do. To cut one short, `manage_subagents`: `Action` `kill`, `ConversationIds`.
- **Alive:** when you resume, a missing record does not prove that the child was cut off. Before you hand its work over again,
  ask `manage_subagents` (`Action` `list`) for its id. Listed: wait. The list holds only the active children of this
  conversation, so not listed means ended only if you started it here; if not, you cannot tell: ask the person.

## Waiting
`invoke_subagent` and `send_message` return at once, while the child still works. Once the id is in `FLOW.md`, call no more
tools: say what you wait for and end your turn. The child's message wakes you; its last line is the result.
- A command that takes over about 10 seconds, such as `hc wait` or the loop in `agy.md`, goes to the background, and a message
  wakes you when it ends. End your turn here too, and do not run it again.
- For a child started in Herdr or tmux, first set a one-shot `schedule` timer (`DurationSeconds` 60) and end your turn. Woken, look at
  the screen once (`hc read <t>`); if it shows a trust or permission window, tell the person. Then start the wait, end your turn.
- For a `headless` child, run `headless.py status` outside. On `running`, set a one-shot `schedule` timer (`DurationSeconds` 60,
  `Prompt` what to look at) instead of the `sleep 60` in `headless.md`, end your turn, and look again when it wakes you.
- Being woken by a child, a command or a timer is not the person's answer: a question you asked them stays open.
- Do not start long commands with `nohup … &`: they can die with the call. A child started with `headless.py` lives on.

## Children of other harnesses
Here too a configured `runtime` that can start the child comes first, then `herdr` or `tmux` if its `when:` holds, otherwise `headless`.
Such a child sends the project's content to another company. Name that company in the proposal, e.g. `build(child, <model>:
sends this project's code to OpenAI)`, get a yes before the launch, and write it under decided: with `--mode auto` often no
window comes. If the launch is refused even so, write `interrupted` in its row, ask, and after a yes start it in a new row.

## Project rules file
You do not read `CLAUDE.md` by yourself. Before the proposal, go through the order under "Project rules file" in `agy.md`.
Where it says to add a line, subagents get it too, and you read `CLAUDE.md` the same way (the skipped commands no longer exist).

## Session ledger
Leave subagents out (no `sessions.py mark` or `record`): the person's own agy sessions could be offered for deletion too.

## Asking the person
For an approval or an answer, end your turn with the question. A yes in a permission window, or no window, only lets that command
run. Ask in the conversation for the route, sending code to another company, a decision, a commit they asked to see first, a merge.
