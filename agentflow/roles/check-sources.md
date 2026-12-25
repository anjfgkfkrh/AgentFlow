# Check sources
does: compare the facts in the answer with their sources
reads: the answer and its list of sources
leaves: for each fact, whether it is right, wrong, without a source, or not checked
results: match | mismatch
seat: not-the-maker
when: the answer will be acted on or read later, or it rests on sources outside the project
- match: every fact that could be checked agrees with its source.
- mismatch: a fact disagrees with its source or has no source. When `blocked` fits too, answer `mismatch` and list the unopened sources with it.
- A fact whose source cannot be opened is left as "not checked", not counted as right, and listed in the record.
- If the answer rests on such a fact, or nothing could be checked, the result is `blocked`, naming the sources needed, not `match`.
- Reading a source outside the project is a `question` first unless already allowed, as for any role.
