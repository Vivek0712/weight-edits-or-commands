# Rule 3: the bar and the sill repaired

Written after the results of RULE.md and after reading the reports of the sessions of RULE-2.md, and committed before any run described here.

**The fault.** The simulated bar and sill are 80 cm wide. A policy can pass by walking around the end. Several LLM sessions of RULE-2.md found this and said so. A look at the stored results of RULE.md then showed that all passes of the command search on the bar ended more than 30 cm to the side, and that 59% of its passes on the sill never touched the sill. So the comparison between weight edits and commands on these two tasks does not mean what it should. The published edits and nearly all passes of the LLM weight edits went under or over the obstacle, but the searches could also have been drawn to the detour.

**The repair.** The bar and the sill are 10 m wide, centred on the path. Nothing else changes: same height, thickness, place, pass test, time and starts procedure. The situation text gets one more sentence: "It spans the whole width, so there is no way around it." As a check of the repair, the returned policies of the old command search are run on a few practice starts.

**What is run again, from nothing, on the repaired bar and sill.** All arms of E1 with the budgets and numbers of runs of RULE.md: LLM weight edits (a, 5 new sessions), random (b), CMA-ES (c), command search (d), CMA-ES without compensation (e), and LLM commands (f, 5 new sessions, RULE-2.md). Then E2 for the bar and sill edits and all of E3 for bar and sill. New practice starts, new unseen starts drawn after all runs have ended. Searches and all scoring run on one rented Linux machine; the LLM sessions run on the Mac.

**The shove** has no obstacle and stays as scored. Its pass test asks for 40 cm forward and no fall, and says nothing about the line. As a second reading without a decision, passes that also end within 30 cm of the line (the limit our motor and sensor tasks use) are reported.

**Decisions,** over the repaired bar, the repaired sill and the shove. Mean unseen pass rate over runs, 95% bootstrap interval over runs, 10,000 draws. Each statement needs an interval above 0 in at least 2 of 3 situations; else the paper says it was not shown.
1. LLM weight edits minus the better of (b) and (c): the LLM adds value over search in the weight-edit space.
2. (a) minus (f): weight edits add value over commands for the LLM.
3. (f) minus (d): the LLM adds value over search in the command space.
4. (a) minus (d): LLM weight edits beat command search.

The results of RULE.md and RULE-2.md on the narrow obstacles are reported in the appendix with this fault stated. The main text uses the repaired tasks. Everything is reported, whichever way it goes.
