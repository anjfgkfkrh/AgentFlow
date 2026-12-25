# Investigate
does: reproduce the symptom under real conditions, confirm the cause with evidence, compare fix options with their trade-offs
reads: a symptom description or a known-issue entry
leaves: how to reproduce, measurements, the cause with evidence, fix options with pros and cons
results: cause-found | definition-problem | not-found
seat: think
when: a symptom is reported and its cause is not yet confirmed by evidence
- cause-found: the cause is confirmed by evidence, not only suspected.
- definition-problem: the behaviour is what was defined, so the rule itself needs a decision.
- not-found: the symptom could not be reproduced or the cause stayed unproven.
- Real conditions mean the same data, settings and environment the symptom was seen in. Anything substituted is reported.
  Reaching them outside the project is a `question` first unless already allowed, as for any role.
