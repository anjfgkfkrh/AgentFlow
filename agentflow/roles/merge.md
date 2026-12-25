# Merge
does: merge the working branch into the default branch, and push the default branch when a remote exists
reads: the working branch and the merge message
leaves: the default branch containing the work, pushed if there is a remote, and the working branch kept
results: merged
when: the work was done on a working branch
- The default branch is `default_branch` from `check_blocks.py config <project>` when set; otherwise the
  repository's default (`git symbolic-ref --short refs/remotes/origin/HEAD`, without the `origin/`), else whichever of `main` or `master` exists.
cautions: see the bullets below, each with its reason
- Merge when the working tree is clean, so uncommitted edits are never swept into the merge.
- Run `pull --ff-only` first when the default branch has an upstream, so the merge starts from the latest remote state.
- Merge with `--no-ff`, so the work stays visible as one unit in history, unless the person wants one commit (a squash).
- In the message of a squash commit, put the working branch's last commit on its own line:
  `Squashed from: <branch> <full hash>`. The default branch does not contain that commit, so without the line a restart
  cannot tell that the merge is done.
- After a squash, look at `.agentflow/docs-base`, if there is one. If
  `git merge-base --is-ancestor <its hash> HEAD` succeeds, leave it. It fails when the hash is a commit that only the
  working branch has; then run
  `git diff --name-only <its hash> HEAD -- . ':(exclude)docs' ':(exclude)work' ':(exclude).agentflow'`. No output: the
  documents were checked against this same code, so write the current `HEAD` there. Output, or an error: leave it as it
  is, and the next start says that the documentation base is unknown.
- On a conflict, run `merge --abort` (for a squash, `reset --merge`) and ask the person, because the right resolution depends on intent.
- If a push is rejected, report it instead of forcing, since force can destroy others' commits.
- Do not push the working branch, because only the default branch is shared.
