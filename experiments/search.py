"""E1, search arms: b random, c CMA-ES, d random over the policy's own commands, e CMA-ES without compensation. One file per run, finished runs are skipped.
  ../../.venv/bin/python -B search.py [processes, default 8] [--arms bcde] [--runs 20]
  smoke: EDIT_RESULTS=/some/scratch ... search.py 3 --runs 1 --tries 3"""
import argparse, hashlib, os, time
import numpy as np
import lab, space

ARMS = dict(b="random", c="CMA-ES", d="commands only", e="CMA-ES, no compensation")
TRIES = 60


def number(*key): return int.from_bytes(hashlib.sha256(repr(("edit search", *key)).encode()).digest()[:4], "big") or 1


def proposer(arm, situation, run):
    """Two functions: the next batch of points, and what to do with their ranks."""
    low, high = map(np.array, zip(*space.COMMAND.values())) if arm == "d" else (space.LOW, space.HIGH)
    if arm in "bd":
        rng = np.random.default_rng(number(arm, situation, run))
        return lambda: [rng.uniform(low, high)], lambda points, score: None
    import warnings; warnings.filterwarnings("ignore", message="Could not import matplotlib"); import cma
    mid, half = (low + high) / 2, (high - low) / 2              # every number runs from -1 to 1, so sigma 0.25 is 0.25 of each half-range
    start = (np.array([space.UNEDITED[k] for k in space.NAMES]) - mid) / half
    es = cma.CMAEvolutionStrategy(start, .25, dict(bounds=[-1, 1], seed=number(arm, situation, run), verbose=-9, verb_log=0))
    asked = []

    def ask(): asked[:] = es.ask(); return [mid + half * p for p in asked]
    return ask, lambda points, score: es.tell(asked, [-s for s in score]) if len(score) == len(asked) else None


def one(job):
    arm, situation, run, budget = job
    began, tries, names = time.time(), [], list(space.COMMAND if arm == "d" else space.NAMES)
    ask, tell = proposer(arm, situation, run)
    while len(tries) < budget:
        points, score = ask()[:budget - len(tries)], []         # the last generation is cut at 60 tries
        for p in points:
            x, seeds = {k: round(float(v), 6) for k, v in zip(names, p)}, lab.practice(arm, situation, run, len(tries))
            rows = space.run_command(x, situation, seeds) if arm == "d" else space.run_edit(x, arm != "e", situation, seeds)
            s = lab.summary(rows); score.append(100 * s["passed"] + s["ahead"])      # passes first, then median distance: CMA-ES uses the order only
            tries.append(dict(x=list(x.values()), **s, starts=lab.table(rows)))
        tell(points, score)
    b = lab.best(tries)
    lab.save(lab.OUT / f"E1/search/{arm}-{situation}-{run}.json", dict(arm=arm, situation=situation, run=run, names=names, best=b, wall_s=round(time.time() - began), tries=tries))
    return f"{arm} {situation} {run}"


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("n", nargs="?", type=int, default=8); a.add_argument("--arms", default="bcde"); a.add_argument("--runs", type=int, default=20); a.add_argument("--tries", type=int, default=TRIES)
    a = a.parse_args()
    if (a.tries, a.runs) != (TRIES, 20) and not os.environ.get("EDIT_RESULTS"): raise SystemExit("the rule says 60 tries and 20 runs; set EDIT_RESULTS to a scratch folder for a smoke run")
    lab.pin("search.py")
    jobs = [(arm, s, r, a.tries) for r in range(a.runs) for arm in a.arms for s in lab.SITUATIONS if not (lab.OUT / f"E1/search/{arm}-{s}-{r}.json").exists()]
    lab.pool(one, jobs, a.n)
