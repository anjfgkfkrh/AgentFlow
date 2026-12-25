# Reproduce first
when: a symptom is reported and its cause is not yet proven
uses-skill: superpowers:systematic-debugging
if-missing:
1. Write down how to reproduce the symptom, with the exact input and steps.
2. Measure it (time, count, output) and record the numbers before touching code.
3. Form hypotheses from the evidence, then test one at a time with a cheap check.
4. Name as the cause only one that a check confirmed; if none, report `not-found`.

Use the skill's investigation phases only. This role leaves fix options; it does not make the fix.

Reproducing first matters because a fix made on a guess cannot be told apart from luck: without the original failure and its measurements there is nothing to compare the result against.
