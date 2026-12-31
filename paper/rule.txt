# Rule for the new edit experiments

Written on 30 December 2026, before any search, ablation or robustness result was seen. Committed locally before scoring; no outside registry was used. Simulation only.

**Question.** When an LLM adapts a walking policy by editing its weights, does the LLM do the work, or does the small physical edit space?

**Situations.** Bar at 19 cm, sill of 20 mm, side push of 0.6 N s, as in `move-lab` (physics files unchanged, checked by hash). Base: microduck-walk v7.

**Edit space, the same for every arm (11 numbers).** Mirrored compensated pose shifts on hip roll, hip pitch, knee, ankle, and on neck pitch and head pitch, each within +/-1.5 rad. Mirrored swing factors on hip roll, hip pitch, knee, ankle, each 0.5 to 2, around the mean raw action of that joint in the unedited walk on flat ground at 0.2 m/s, fixed once. Forward command 0.1 to 0.4 m/s. Swings are applied before poses, so that shift and compensation agree.

**E1, search.** One run is at most 60 tries of 10 practice starts (600 rollouts).
- (a) LLM: fresh session, fixed prompt, sees only the task text, the space, and for each try the pass count and the same summary numbers. 5 sessions per situation. May stop early; the budget used is reported.
- (b) Uniform random search. 20 seeds.
- (c) CMA-ES from the unedited walk, sigma 0.25 of each half-range, default population. 20 seeds.
- (d) Command only: random search over the policy's own command inputs, weights untouched. 20 seeds.
- (e) CMA-ES as (c) with uncompensated poses. 20 seeds.
Search arms rank by pass count, then median forward distance. Every arm draws its own practice starts, new for each try. The returned policy is the best try by that ranking, ties to the earliest. It is scored once on 200 unseen starts, the same for all arms.
Estimand: mean unseen pass rate of the returned policy over runs. Main contrast: LLM minus the better of (b) and (c), per situation, 95% bootstrap interval over runs (10,000 draws).
Decision: "the LLM adds value over search" needs an interval above 0 in at least 2 of 3 situations. "No worse" in a situation needs a lower limit above -10 points. Otherwise the paper says neither was shown.
Also reported: share of runs at 80% or more on unseen starts; best practice score against rollouts used; rollouts until the first try with 8 of 10.

**E2, compensation.** The three published edits frozen (limbo, high step, wide walk). Arms: full; none; angle term only; previous-action term only. 500 unseen starts, paired. The term "matters" for an edit if the lower 95% limit of full minus none is above 10 points. Arm (e) against (c) checks this when the search can adapt to it.

**E3, robustness.** The three published edits, the unedited walk at its best speed, and for each situation the policy with the median unseen score of arms (a) and (c). 300 unseen starts per cell: nominal; strict contact (only feet may touch the floor); sensor noise (size taken from the public training configuration of this robot, else stated as our choice); trunk mass -20% and +20%; friction 0.5 and 1.2 of nominal; delay 15 and 45 ms. No pass mark. The strict score of the bar task is printed next to the loose one.

**Always.** Seeds for scoring come from `os.urandom` after this file and the scripts are committed. Per-start results are stored. Everything is reported, whichever way it goes. The motor and sensor edits are exact inverses of known faults and appear only as operator checks. The earlier script-only fault pilot is disclosed.
