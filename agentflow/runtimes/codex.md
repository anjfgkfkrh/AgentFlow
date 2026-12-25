# Codex CLI
when: a child runs in Codex CLI (the seat's model is `codex`)

The main reads all of this before it starts a child. The child reads "Permissions", "Commits" and "Skill presence".
The child is started in a terminal (`herdr.md`, `tmux.md`) or, without one, as `headless.md` says.

## Plugin files
Write the plugin's real absolute path wherever a doc is named: Codex expands no variables such as `${CLAUDE_PLUGIN_ROOT}`.
The child reads plugin files with ordinary shell commands; the sandbox lets it read that folder.

## Starting a child
This is the start command for Launch in `herdr.md`. Take `<codex home>` from `permissions.py build … codex`; the path
it prints is a folder:
```
CODEX_HOME=<codex home> codex --strict-config --no-daemon -m <model id> -c 'model_reasoning_effort="<effort>"' "<handover>"
```
- Leave out the whole `-c …` part when the candidate's effort is `기본` (the models.json marker for "the harness
  default"). `low`, `medium` and `high` are known to work. Help calls `-c` deprecated, but shows no other flag for effort.
- `--no-daemon` keeps the child out of the shared background server, which has its own PATH and outlives the terminal.
- `--strict-config` makes Codex stop on a setting it does not know, instead of running without that permission rule.
- Do not add `-s`, `-a` or `--approve-for-me`: they replace the permissions in `<codex home>`.
- A project the person already trusts in their own Codex opens no trust window.
- A project under `/tmp` does not work: Codex cannot set up its sandbox there and exits right after the trust window.

Add these lines to the handover:
```
Project: <project>
Before you start, read "Permissions", "Commits" and "Skill presence" in <plugin>/runtimes/codex.md: they describe your shell.
Result file: <result file>
```
If "Project rules file" below says so, add its line too.

## Starting a child without a terminal
For Launch in `headless.md`, which adds the handover at the end. The rest is as above, but with no `Result file:` line:
`CODEX_HOME=<codex home> codex exec --strict-config -m <model id> -c 'model_reasoning_effort="<effort>"'`
- Add `--no-daemon` only if `codex exec --help` lists it. If Codex refuses the folder (no git repository, or one the
  person's Codex does not trust), show the person the error; do not add a flag that skips the check.
- To resume: `CODEX_HOME=<codex home> codex exec resume --strict-config -m <model id> [-c …] <session id>`.

## Model names
`models.json` says `codex`. `python3 <plugin>/scripts/models.py model-id <project> codex` prints the name for `-m`.

## Project rules file
Codex reads `AGENTS.md` by itself, but not `CLAUDE.md`. Look before each Codex child, in this order:
1. No `CLAUDE.md`, or it has a line `@AGENTS.md` (the rules are in `AGENTS.md`): add nothing.
2. `python3 <plugin>/scripts/agents_sync.py check <project>` prints `같음` (same) or `원본 없음` (nothing to carry over):
   add nothing.
3. Any other word: add this line to the inputs in the handover. Do not ask the person, and leave both files as they are.
   `Project rules: read <project>/CLAUDE.md and follow it, but skip the part between the agentflow:start and agentflow:end marks.`
   That part, if there is one, is about commands that no longer exist.

## Permissions
For the child:
- Your shell runs in a sandbox. It can write in the project (with `.git`) and in `/tmp`, but not in
  `.agentflow/permissions/`. Of the rest of the disk it reads only a few folders, such as the plugin.
- The network reaches only the hosts the main listed for you; with none listed there is no network. In the sandbox you
  cannot open a local port, and `localhost` is not the person's machine.
- Allowed commands (those under `## commands needed` in your brief, and a few such as `git commit`) run outside the
  sandbox, with the person's network and ports. This works only when you call the command on its own, starting with the
  words as listed. With `cd`, `export` or `NAME=value` in front, or `&&`, `;` or a pipe after it, the whole line runs
  inside the sandbox, and a test that starts a server fails (`listen EPERM`). So call `pnpm check`, then `git status`
  in a separate call.
- An automatic reviewer decides on any other command that asks to leave the sandbox.
- Never read or print secret files such as `.env`. The sandbox does not stop you, so this rule is the only guard.
- If a command is refused or blocked, do not reach the same thing another way. If you cannot finish without it, answer
  `blocked` and name the command or host.
- Do not run `hc` or `tmux`, and do not start other agents unless the brief asks for it.

For the main:
- Put checks that start a server, use the network or need the person's local services under `## commands needed` in the
  brief, one command per `- ` line, only its first words and no shell symbols. Hosts go under `## hosts needed`.
- Both are read when `permissions.py build` runs. After a change to the brief, build again and start a new child.
- With no brief, only the person can allow more, in the permission files.

## Commits
For the child, when your role makes a commit and the handover does not say the person wants to be asked first:
- Stage only the files you changed, by path: `git add -- <path>…`, then `git commit -m "<message>" -- <path>…`, as two
  calls. Do not stage everything at once: the person's own changes, or records in `work/`, could get into the commit.
- If a file outside your task changed, leave it out of the commit and name it in your record.

## Resuming a session
The session is stored in `<codex home>`, so resume with the same one; another `CODEX_HOME` does not find it.
1. Run `permissions.py build` again with the same roles and briefs. Children with the same roles share the folder, so it
   may now hold the commands of other briefs. The sessions in it stay.
2. In the project folder, with `-m` and `-c` as at the start:
   `CODEX_HOME=<codex home> codex resume --strict-config --no-daemon -m <model id> [-c …] <session id>`

The person can run this in their own terminal. To go on yourself, use it as the start command in `herdr.md` Launch, with
your message as the last argument. A resumed session is already in the ledger: no `mark` or `record`.

## Session ledger
For the main: `python3 <plugin>/scripts/sessions.py mark codex --home <codex home>`, after `permissions.py build`. Without
`--home` it looks in the person's own Codex folder and never finds the child. `mark` prints no session id; look for
it in what `record` prints, as the runtime doc says.
For the child: only with the `implement` role can you run `sessions.py mark` and `sessions.py record` outside the
sandbox, for harness sessions your brief makes you start. Call each on its own.

## Skill presence
For the child: if a method has `uses-skill:`, take it that the skill is not here and follow `if-missing:`.
