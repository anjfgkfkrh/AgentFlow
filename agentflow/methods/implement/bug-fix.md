# Bug fix
when: the change fixes a reproducible symptom
adds-results: still-reproduces
1. Pin the reproduction as a test that fails for the reason the symptom exists.
2. Make the fix and see that test pass.
3. Run the original reproduction again under the same conditions as at the start, not only the test.
4. If the symptom remains, report `still-reproduces` instead of `done`, and leave its entry in `docs/KNOWN_ISSUES.md`, if any.
5. Only if step 3 showed the symptom gone, and `docs/KNOWN_ISSUES.md` has an entry for it: in the same commit take the entry
   out, leave the file's next-number line as it is, and correct the lines in `docs/` that say the problem is still there.
