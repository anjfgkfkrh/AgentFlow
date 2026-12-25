# Antigravity CLI (agy)
when: a child runs in Antigravity CLI (the seat's model starts with `agy:`)

The main reads all of this before it starts a child. The child reads "Permissions", "Commits" and "Skill presence".
It is about a child started as a process of its own: in a terminal (`herdr.md`, `tmux.md`) or, without one, as `headless.md` says.
A native subagent of an agy main follows `agy-main.md` instead, which names the sections here that it needs.

## Plugin files
Write the plugin's real absolute path wherever a doc is named: agy expands no variables such as `${CLAUDE_PLUGIN_ROOT}`.
The child's shell runs in a sandbox that sees the plugin folder only if the plugin is installed there, so it reads role docs,
methods and templates with its file-reading tool. The handover has to say so, since the child may not open this doc otherwise.
It may be unable to run `check_blocks.py paths`: the handover also gives the path of each template the recommended methods name.

## Starting a child
This is the start command for Launch in `herdr.md`. `<settings file>` is the path `permissions.py build … agy` prints:
```
agy --model <model id> --mode auto --settings <settings file> -i "<handover>"
```
- `-i` keeps the session open after the first turn, so you can send more. With `-p` it ends after one turn.
- `--mode auto` lets safe commands and writes in the project run without asking. `--settings` adds the rules of this
  child's roles for this session only.
- Do not pass `--effort`: the effort is part of the model name (`…-medium`).

Add these lines to the handover:
```
Project: <project> — work there and run commands there. The plugin folder is not the project.
Read files outside the project, such as the role docs, with your file-reading tool; your shell may not see them.
Before you start, read "Permissions", "Commits" and "Skill presence" in <plugin>/runtimes/agy.md.
Result file: <result file>
```
Without the `Project:` line the child takes the plugin's own repository, where the role docs are, for the project.
If "Project rules file" below says so, add its line too.

**After the start**, look once at `hc get <t> --json`: `argv` should hold real paths, not `<plugin>` or a variable.

**Waiting.** Use this instead of Wait in `herdr.md`: Herdr sometimes shows agy as `idle` while it works, so `hc wait`
returns too early. The child writes the result file last, so wait for that file. Run this in the background:
```sh
for i in $(seq 1 3600); do [ -s "<result file>" ] && break; sleep 1; done
```
- About a minute after the start, look at the screen once with `hc read <t>`. If it shows a trust or permission window,
  tell the person which terminal it is; do not answer it yourself. The loop does not notice such a window.
- When the loop ends, read the result file (Result in `herdr.md`).
- No file after an hour, or the person says the child stopped: show the person the screen (`hc read <t>`) and ask how to
  go on. If the seat record was written in this turn, tell them its first line too, but do not go on by it alone: the
  child may still be working. If `state` in `hc get <t> --json` is `finished`, the child was cut off; say that as well.
- To send more, follow Send in `herdr.md` but leave out `--wait`, then start the loop again.

## Starting a child without a terminal
For Launch in `headless.md`, which adds the handover right after `-p`, so keep `-p` last:
`agy --no-server --model <model id> --mode auto --settings <settings file> -p`
- `--no-server`: a shared server would outlive the child and serve the person's other sessions.
- Add the same lines to the handover, but not `Result file:`. Wait as `headless.md` says, not with the loop above.
- To resume: `agy --no-server --conversation <session id> --model …`, the rest as above.

## Model names
`models.json` says `agy:<name>`. `python3 <plugin>/scripts/models.py model-id <project> agy:<name>` prints the name for
`--model`; `agy models` lists the names there are. Models of other companies, such as `agy:claude-…`, also use up agy's
quota, not the quota of that company's own CLI. `agy usage` shows what is left.

## Project rules file
agy reads `AGENTS.md` and `GEMINI.md` by itself, but not `CLAUDE.md`. Look before each agy child, in this order:
1. No `CLAUDE.md`, or it has a line `@AGENTS.md` (the rules are in `AGENTS.md`): add nothing.
2. `python3 <plugin>/scripts/agents_sync.py check <project>` prints `같음` (same) or `원본 없음` (nothing to carry over):
   add nothing.
3. Any other word: add this line to the inputs in the handover. Do not ask the person, and leave both files as they are.
   `Project rules: read <project>/CLAUDE.md and follow it, but skip the part between the agentflow:start and agentflow:end marks.`
   That part, if there is one, is about commands that no longer exist.

## Permissions
For the child:
- Your shell runs in a sandbox: it sees the project but few other folders, and `.git` is read-only in it.
- Write values out in commands. A command with `$(…)` in it opens a permission window even if it is allowed. Run the
  inner command first, then type its output: `git diff 1a2b3c4..HEAD`.
- Never read or print secret files such as `.env`, with the shell either.
- If a command is refused or blocked, do not reach the same thing another way. If you cannot finish without it, answer
  `blocked` and name the command or host.
- Do not run `hc` or `tmux`, and do not start other agents, subagents included, unless the brief asks for it.

For the main: commands the child needs go under `## commands needed` in the brief, one per `- ` line, only the first
words and no shell symbols; hosts go under `## hosts needed`. After a change to the brief, run `permissions.py build`
again and start a new child. With no brief, only the person can allow more, in the permission files.

## Commits
For the child, when your role makes a commit and the handover does not say the person wants to be asked first:
- Ask to run every git command that writes (`add`, `commit`, `mv`, `restore`) outside the sandbox from the start.
- Stage only the files you changed, by path: `git add -- <path>…`, then `git commit -m "<message>" -- <path>…`. Do not
  stage everything at once: the person's own changes, or records in `work/`, could get into the commit.
- If a file outside your task changed, leave it out of the commit and name it in your record.

## Resuming a session
In the project folder: `agy --conversation <session id> --model <model id> --mode auto --settings <settings file>`.
Give the options again: the settings are not saved with the session. Run `permissions.py build` again first, with the same
roles and briefs, since children with the same roles share the file. No new `mark` or `record`.

## Session ledger
`sessions.py mark agy`, with no options. It prints no session id; look for it in what `record` prints, as the runtime doc says.

## Skill presence
For the child: if a method has `uses-skill:`, take it that the skill is not here and follow `if-missing:`.
