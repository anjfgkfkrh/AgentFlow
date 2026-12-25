# Small change
when: the person wants behaviour or content to be different from what is defined now, and the change is one task that can be said in one or two sentences
not-when: something does not work as defined (use bug); it needs several tasks or cannot be said in one or two sentences (use feature)

Input: the person's request for the change.

## steps
1. decide: the change, said back in one sentence
2. branch
3. build: implement
4. check: review
   - send-back → build: implement again
   - reject → ask the person
5. merge

## notes
- Step 1 has no record from a step before, so the main says the request back itself. It can ask in the same message
  as the route proposal, so one answer settles both.
- When the change is an agentflow block or setting, whoever does build and check reads `<plugin>/authoring.md`: pass its
  path to a child. It also says how a child gets the person's approval.
- If the work is already on a working branch, drop `branch` and `merge`.
- If the work turns out to need splitting into several tasks, stop and propose moving to `feature`. Its input is the
  request and what was found so far; commits stay.
