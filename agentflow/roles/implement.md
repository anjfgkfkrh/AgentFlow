# Implement
does: make one decided change, check it, and commit it
reads: the decided change and where it applies
leaves: the commit (or the uncommitted files, when the person wants to be asked first), what was changed, how it was checked, changes outside what was asked with the reason for each, and decisions nobody had made with the reason for each
results: done
seat: build
when: a decided change is to be made
- A big decision nobody made (library, database structure, external service, API shape, screen behaviour, cost) is
  handed back as a `question`, not guessed. A smaller one is made here and left as said above.
- For the last two things left, "none" is a fine answer.
- If the person asked to be asked before the commit, leave the change uncommitted, name the files, and answer `done`;
  the main asks after the check and commits.
