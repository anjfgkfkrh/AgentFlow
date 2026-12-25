# Diagnose
does: find why a task was stopped or sent back, and decide how to try it again
reads: the instruction, the records of the blocked work or the review, and earlier diagnoses
leaves: the cause with its evidence, and the instruction corrected for the next attempt
results: retry | raise | ask-person
seat: think
when: a task came back blocked, was rejected, or was sent back twice
why: an agent that is stuck does not doubt its own assumptions, so it keeps knocking on the same spot. Drop this role when models sort out the cause themselves and get back on track.
- retry: the instruction is corrected, and a model on the same rung tries again with it.
- raise: the instruction was enough and the model could not do the task. Moving to a stronger model changes the cost, so
  the person approves it.
- ask-person: a decision, or something only the person can give, is needed, or the same failure is coming back.
