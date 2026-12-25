# Bug fix
when: something that worked stopped working, or behaves differently from what was defined
not-when: you want to change the defined behaviour (use small-change, or feature when it needs several tasks)

Input: a new symptom description, or one or more numbers from `docs/KNOWN_ISSUES.md`. Either works.

## steps
1. think: investigate
   - definition-problem → decide: the rule, then pick a flow again
   - not-found → re-check the route's reasons; if they hold, hand over again recommending another method such as split hypotheses; if one broke, re-route; if nothing is left to try, ask the person
2. decide: which fix
3. branch
4. build: implement
   - still-reproduces → re-check the route's reasons, then back to 1
5. check: review
   - send-back → build: implement again
   - reject → ask the person; when the reason is unclear, propose adding diagnose
6. think: lessons
7. merge

## methods
- investigate: `reproduce-first`
- implement: `bug-fix`
- lessons: `bug`

## notes
- If the work is already on a working branch, drop `branch` and `merge`.
- If the input is an entry in `docs/KNOWN_ISSUES.md`, name its number in the handovers to implement and review, and say:
  once the original reproduction shows the symptom gone, and only then, take the entry out in the fixing commit (leave the
  file's next-number line) and correct the lines in `docs/` that say the problem is still there. Otherwise the entry stays.
- With several numbers, do steps 1, 2, 4 and 5 for each number, one after the other, and write the number in the `task`
  column of `FLOW.md`; `input:` lists them all, in order. `branch`, `lessons` and `merge` come once, for all of them.
  A number is finished when its last row is `review: pass`, or `## decided` says `<number>: left unfixed`. The next is the
  first in `input:` that is not finished. The end summary says what became of each.
- Giving up on a number is the person's choice. Then take its commits back before going on
  (`git revert --no-edit <base>..HEAD`, `<base>` from its first implement row) along with its uncommitted changes, so that
  no half fix or failing test is merged. Its entry stays, with one line on what was tried. Write `left unfixed` last.
- Methods listed here are recommendations; each seat chooses (`guide-seats.md`). Blocks worth adding or dropping are
  found by their `when:` lines (`check_blocks.py catalog`), not listed here.
