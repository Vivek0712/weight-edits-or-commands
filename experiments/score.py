"""The scored tests. One file per cell with every start in it, finished cells are skipped.   ../../.venv/bin/python -B score.py <part> [processes, default 8]
  e1    returned policies of the search arms b to e, 200 starts        e2    the compensation ablation, 500 starts
  e1a   returned policies of the LLM sessions                          e3    published edits and the unedited walk, 300 starts
                                                                       e3m   the median policies of arms a and c, after e1 and e1a
  smoke: EDIT_RESULTS=/some/scratch ... score.py e2 3 --smoke 3        uses practice starts 0, 1, 2"""
import argparse, json, time
import lab, recipe, seeds, space

PUBLISHED = {"low-bar": "Limbo walk", "sill": "High step", "shove": "Wide walk"}
ABLATION = dict(full=None, none=(True, True), angle=(False, True), last=(True, False))          # which terms are taken back: "angle" keeps only the angle term
CONDITIONS = dict(nominal={}, noise=dict(noise=True), light=dict(mass=.8), heavy=dict(mass=1.2), slippery=dict(grip=.5), grippy=dict(grip=1.2), quick=dict(delay=3), slow=dict(delay=9))
RUNS = dict(a=5, b=20, c=20, d=20, e=20)


def published(s): return json.loads((lab.MOVE / f"recipes/{s}.json").read_text())


def returned(arm, s, run):
    """The best try of a run, as names and numbers, or None if the run is not there."""
    if arm == "a":
        f = lab.OUT / f"E1/llm/a-{s}-{run}.jsonl"
        if not f.exists() or not f.stat().st_size: return None
        t = [json.loads(x) for x in f.read_text().splitlines()]; return dict(zip(space.NAMES, t[lab.best(t)]["x"]))
    f = lab.OUT / f"E1/search/{arm}-{s}-{run}.json"
    if not f.exists(): return None
    r = json.loads(f.read_text()); return dict(zip(r["names"], r["tries"][lab.best(r["tries"])]["x"]))


def median(arm, s):
    """The run with the median unseen score: sorted by score, then run number; of 20 runs the 10th."""
    got = [(sum(json.loads(f.read_text())["starts"]["passed"]), r) for r in range(RUNS[arm]) if (f := lab.OUT / f"E1/score/{arm}-{s}-{r}.json").exists()]
    if len(got) < RUNS[arm]: raise SystemExit(f"arm {arm}, {s}: only {len(got)} of {RUNS[arm]} runs are scored")
    return sorted(got)[(len(got) - 1) // 2][1]


def one(job):
    name, how, s, starts, change = job
    began = time.time()
    if how[0] == "edit": rows = space.run_edit(how[1], how[2], s, starts, **change)
    if how[0] == "command": rows = space.run_command(how[1], s, starts)
    if how[0] == "file": p = space.policy(how[1]); rows = [lab.rollout(p, how[2], s, i, **change) for i in starts]
    lab.save(lab.OUT / f"{name}.json", dict(situation=s, policy=how[1:], change=change, wall_s=round(time.time() - began), starts=lab.table(rows)))
    return f"{name}, {time.time() - began:.0f} s"


def jobs(part, smoke, runs):
    for s in lab.SITUATIONS:
        r = published(s)
        if part in ("e1", "e1a"):
            for arm in "a" if part == "e1a" else "bcde":
                for run in range(min(runs, RUNS[arm])):
                    x = returned(arm, s, run)
                    if x is None: raise SystemExit(f"run {arm} {s} {run} is missing: finish the runs before scoring them")
                    yield f"E1/score/{arm}-{s}-{run}", ("command", x) if arm == "d" else ("edit", x, arm != "e"), s, seeds.load("E1", s, smoke), {}
        if part == "e2":
            for arm, back in ABLATION.items():
                yield f"E2/{s}-{arm}", ("file", space.without(r["edits"], *back) if back else r["edits"], r["command"]), s, seeds.load("E2", s, smoke), {}
        if part in ("e3", "e3m"):
            who = dict(published=("file", r["edits"], r["command"]), unedited=("file", [], [lab.world.BEST[s], 0, 0])) if part == "e3" else {f"median-{arm}": ("edit", returned(arm, s, median(arm, s)), True) for arm in "ac"}
            for w, how in who.items():
                for c, change in CONDITIONS.items(): yield f"E3/{s}-{w}-{c}", how, s, seeds.load("E3", s, smoke), change


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("part", choices=["e1", "e1a", "e2", "e3", "e3m"]); a.add_argument("n", nargs="?", type=int, default=8)
    a.add_argument("--smoke", type=int, default=0); a.add_argument("--runs", type=int, default=20, help="smoke only"); a = a.parse_args()
    if a.runs != 20 and not a.smoke: raise SystemExit("--runs is for smoke runs")
    todo = [j for j in jobs(a.part, a.smoke, a.runs) if not (lab.OUT / f"{j[0]}.json").exists()]
    lab.pin("score.py")
    lab.pool(one, todo, a.n)
