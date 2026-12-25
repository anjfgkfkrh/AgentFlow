# Real conditions
when: there is no known way to reproduce, it passes tests but fails for real, it shows in several places, or it may depend on real data size, real services, or how the app is started
Reaching anything outside the project (real data, the real API, production) is a `question` first, unless the person already allowed it (a handover quotes that answer).
1. Reproduce with data of the real size, the real API, and the real launch path, not a reduced stand-in.
2. Once allowed, read production only. Reproduce in a copy, and delete the copy when done.
3. If a fake or stub is unavoidable, check that it imitates the shape of the real response (fields, order, timing, failures). A fake that answers more neatly than the real thing lets tests pass while the symptom stays.
4. Report anything substituted, so the person knows how close the reproduction was.

Why: past bugs surfaced only after release because they were measured on small data; a stub that did not mimic real responses hid a bug behind green tests; and a check run outside the real launch path needed three fixes.
