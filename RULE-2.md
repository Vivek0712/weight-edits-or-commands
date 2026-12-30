# Rule 2: an LLM that uses only the policy's own commands

Written after the results of RULE.md were known, and committed before any session of this arm. It is a follow-up and the paper calls it that.

**Why.** Under RULE.md the LLM beat both searches in the weight-edit space. But random search over the policy's own 13 command inputs, with the weights untouched, came close to the LLM on the sill and the shove. So the design lacks one cell: the LLM in the command space.

**Arm (f).** As arm (a) in every respect (same model, same prompt text apart from the numbers it may set, at most 60 tries of 10 new practice starts, 5 fresh sessions per situation, same feedback, same choice of the returned try), but the numbers are the 13 command inputs of arm (d) with the same ranges. The prompt gives the meaning and measured direction of each input, as the prompt of arm (a) does. It names no result of any earlier arm.

**Scoring.** The 200 starts of E1, so that all arms are compared on the same starts. No session can see them; every session gets practice starts only.

**Contrasts,** per situation, mean unseen pass rate over runs, 95% bootstrap interval over runs, 10,000 draws:
1. (a) minus (f): do weight edits give the LLM anything that commands do not? "Weight edits add value" needs an interval above 0 in at least 2 of 3 situations.
2. (f) minus (d): does the LLM add value over random search in the command space? Same criterion.
3. (a) minus (d), not planned in RULE.md, reported as post hoc.
Each is also printed with the strict pass rule of E3 (only the feet may touch the floor), as a second reading without a decision.

Everything is reported, whichever way it goes. No further arm will be added for this paper.
