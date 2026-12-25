# Branch
does: create the working branch the change is made on
reads: the base branch and a name for the work
leaves: the working branch, checked out
results: made
when: the work is not yet on a working branch
- The base branch is the default branch unless the person named another.
- The default branch is `default_branch` from `check_blocks.py config <project>` when set; otherwise the
  repository's default (`git symbolic-ref --short refs/remotes/origin/HEAD`, without the `origin/`), else whichever of `main` or `master` exists.
