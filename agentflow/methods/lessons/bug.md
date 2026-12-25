# Bug lessons
when: lessons are kept for a single bug fix
Ask why it was not caught earlier, then record the answer in the first place that fits:
1. A test can catch it: add the test.
2. It holds for other work too: add it to `docs/LESSONS.md`.
3. It cannot be prevented right now: add it to `docs/KNOWN_ISSUES.md`.
4. None of these: one line in the commit message.

Cite records as `<name>/<file>` inside the archive (the handover gives `<name>`), not `work/` or an absolute path.
