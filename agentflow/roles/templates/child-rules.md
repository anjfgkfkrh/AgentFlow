# Rules for every child
These hold together with your role docs and the handover. The main passes this file by path.

- **Record:** write it last under a temporary name, then rename it; its first line is the result line. Besides the
  role's results you may answer `blocked` (say what you tried and what is needed) or `question` (the question for the person).
- **Questions:** Do not open a choice window (a tool that asks the person with options): nobody may be looking. Answer
  `question`, with the options and the one you recommend in the record.
- **Methods:** choose your own. Using none of them is fine as long as the role's result comes out. Record what you
  used and why, each recommended method you did not use and why (whether or not its `when:` held), and if you used
  none, what you did instead and why. The lines are in the seat-record template.
- **Real conditions:** whatever the method, record any real data, services or paid calls you used, with rough cost.
- **Outside the project:** anything outside it (other repositories, real databases, running services), other than
  agentflow's files and the archive, is a `question` first, whatever your role or method says, unless the handover
  quotes the person's answer allowing it.
- **Temporary files:** when you finish, remove the temporary folders you made outside the project, such as in `/tmp`. If
  you are not allowed to, do not do it another way: list the full path of each under `## not done`.
- **Commits:** if the handover quotes the person asking to be asked before a commit, do not commit. Leave the change
  uncommitted, name the files in the record, and give your role's result; the main asks.
- **AI sessions you start:** if the work itself starts AI sessions (a test, a script), enter them in the ledger, so the
  person can later be asked whether to delete them. Before: `python3 <plugin>/scripts/sessions.py mark <harness>`; it
  prints the `<mark file>` first. After, also when the run failed: `python3 <plugin>/scripts/sessions.py record <mark file>
  --project <project> --stage <name> --name <task>`, with `<name>` from `work/<name>/`. `<plugin>` is the agentflow plugin
  root; the harness doc in its `runtimes/` gives the options. If this fails or records nothing, write in the record
  where and when the session was started, and go on. Do not delete sessions yourself, and leave
  `AGENTFLOW_SESSION_TAG` as it is: with `test`, nobody is asked.
- **Route reasons:** if the handover lists them, check them after finishing each role, except those marked `fixed`.
  A `guess` counts from the step it names to check at, and if that step ends without confirming it, it broke.
  Write each fact that speaks against a reason in the record, with why the reason still holds or not. If one
  no longer holds, stop there, write which one broke and why in the record, and give that role's result line.
- **Several roles:** if a role's result asks for something other than going on with your next role, such as an answer
  from the person, stop there and give that role's result line.
- **Final answer:** one line, `<role>: <result> — <record path or commit>`.
- **Result file:** if the handover or a later message has a `Result file:` line, also write that one line to the latest
  path given, at the end of every turn and after everything else, including the record and any commit: the main goes on
  as soon as it is there. Do not commit this file.
