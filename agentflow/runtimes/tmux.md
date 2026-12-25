# tmux
when: TMUX is set, HC_TERMINAL_ID is not, and the child runs in another harness than the main or the person wants to watch the children

A child is an interactive session in a tmux session of its own. The person can watch it and step in, and its answer
comes back in a file. This is `herdr.md` with other commands: read that doc first and follow it, except where this one
differs. Where a harness doc or `herdr.md` names an `hc` command, use the one here:

| `hc` | here |
|---|---|
| `hc read <t>`, `hc get <t> --json` | the look (below) |
| `hc wait <t>`, and the loop in `agy.md` | the loop under Wait |
| `hc kill <t>` | `tmux -S "<socket>" kill-pane -t <pane>` |

- `<t>` is named as in `herdr.md`, without `.` and `:`, which tmux does not allow. It is only for the launch and for the person.
- `<socket>` and `<pane>` (such as `%5`) are what Launch prints. Use them for everything after it: a name can also match a
  session whose name only begins like it, or a window the person opened there.
- **The look**, one command. It prints `dead=0` (lives) or `dead=1` (has ended), the start command, and the screen:
  `tmux -S "<socket>" display-message -p -t <pane> 'dead=#{pane_dead} #{pane_start_command}' ';' capture-pane -p -t <pane>`
  `can't find pane`, or no server: the child is gone. A start command that names no `.handover` file of
  this `work/<name>/` (the one of its first row, also after a Send for a later row): the number now belongs to something
  else, so the child is gone too. Do not send to it or end it.
- tmux does not know whether a child works, waits or asks. Only the result file and the screen tell.
- If your own shell runs in a sandbox, ask to run the tmux commands outside it: they talk to a socket outside the project.

## Launch
Steps 1 to 3 (harness doc, permissions, `mark`) are those of `herdr.md`. In place of step 4, write the handover to
`<record path>.handover` with your file tool, with the same first line and the `Result file:` line. Then, in one shell call:
```sh
rm -f "<result file>"
tmux new-session -d -P -F '#{socket_path} #{pane_id}' -s <t> -x 200 -y 50 -c "<project>" env PATH="$PATH" \
  sh -c 'h=$(cat "$1"); shift; exec env "$@" "$h"' sh "<record path>.handover" \
  <start command from the harness doc, without the handover> ';' set-option -w -t '=<t>:' remain-on-exit on
```
- It prints `<socket> <pane>`. In step 5, write them in the `session` cell too, and in that of every later row of this child: a
  restart finds it only by them.
- The inner `sh` adds the text of the file as the last argument. Do not put the text itself in the command: tmux refuses
  long ones (`command too long`) and reads a `;` at the end as its own.
- `remain-on-exit` keeps the last screen of a child that stopped, so you can see why.
- `duplicate session`: that name is taken, maybe by the person. Pick another; do not end it.
- About 20 seconds later look once: a folder the harness has not seen before opens a trust window, which the person answers.
- A child does not end with you. When you stop early, end the ones this flow started.

The session ledger is as in `herdr.md`.

## Send
For an answer to a `question` or work sent back to the same child. Write the text to `<record path>.handover` of the row it
is for, with the record path and the `Result file:` line. Then look. Send only when the child has ended its turn and waits
for input, which can be a little after the result file: while it works, look again later. With any window
open, send nothing, since your text could answer it. Right after the look:
```sh
rm -f "<result file>"
tmux -S "<socket>" load-buffer -b <t> "<record path>.handover" ';' paste-buffer -p -r -d -b <t> -t <pane>
```
Look again. Only when the text stands in the input line (a long one may show as `[Pasted text]`; a suggestion of the harness is
not your text), send it off: `tmux -S "<socket>" send-keys -t <pane> Enter`. Look once more after 5 seconds. If the text still
stands there, press Enter once more. Never paste it twice: the child would do the work twice.

## Wait
Run this, again and again (take a smaller number if your shell tool stops commands earlier), and look after each run:
```sh
old=; same=0
for i in $(seq 1 90); do
  [ -s "<result file>" ] && break
  new=$(tmux -S "<socket>" capture-pane -p -t <pane> 2>&1 | cksum)
  if [ "$new" = "$old" ]; then same=$((same+1)); else same=0; fi
  [ $same -ge 20 ] && break
  old=$new; sleep 1
done
```
It ends early when the screen has stood still for 20 seconds: the child has stopped, ended, or opened a window.
Take the first line that holds:
1. The result file has a line of the form `<role>: <result>`: read it (Result).
2. `dead=1`, or the child is gone: if its seat record was written in this turn, use its first line as the result. Otherwise
   show the person the last screen and ask how to go on; the child was cut off (`guide-records.md`, Resuming).
3. The screen shows a permission or trust window: tell the person which session, and do not press a key yourself. Wait again
   after they have answered.
4. The screen shows a choice window, a question of the child's own with options: show the person the question and the options
   as they stand. They answer there or tell you; after their answer, look again, and if the same window is still open, press the
   keys it names for that option (`send-keys -t <pane> 2`, or `Down`, `Enter`), one at a time with a look after each. If you
   cannot tell whether it is a permission window, it is one: 3.
5. The screen says that the child works, or it is not the same as after the last run: wait again. After an hour of this, show
   the person the screen and ask how to go on.
6. You have not asked in this turn yet: send once, as in Send, only: "Write your final answer, one line, to `<result file>`."
7. Otherwise show the person the screen, with the first line of the seat record if there is one, and ask how to go on. Do not
   go on by the record alone: the child still lives and may be working.

## End
When to end a child is as in `herdr.md`: look, then `tmux -S "<socket>" kill-pane -t <pane>`, only for children this flow
started. Never `kill-session` or `kill-server`: the person may have windows there too.

## Alive
The look, with the socket and pane from the `session` cell. After a restart a live child may have stopped long ago, so go
through the list in Wait, and end it before you hand its work to a new child.

## Person direct entry
Inside tmux the person runs `tmux switch-client -t '=<t>'` or picks it with `prefix s`; elsewhere `tmux attach -t '=<t>'`.
`prefix d` leaves it running. The child then writes its record and the result file as usual.

## Result
As in `herdr.md`; malformed: Wait 6. Delete `<record path>.handover` along with the result file.
