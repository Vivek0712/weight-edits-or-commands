"""RULE-2.md: scores arm (f) on the starts of E1 and prints the three contrasts.
  python follow_up.py score [processes]      after all 15 sessions have ended; finished cells are skipped
  python follow_up.py show                   -> results/follow-up.json"""
import json, sys, time
import numpy as np
import lab, seeds, space


def one(job):
    s, r, x = job; t = time.time(); rows = space.run_command(x, s, seeds.load("E1", s))
    lab.save(lab.OUT / f"E1/score/f-{s}-{r}.json", dict(situation=s, policy=["command", x], change={}, wall_s=round(time.time() - t), starts=lab.table(rows))); return f"f {s} {r}"


def score(n):
    jobs = []
    for s in lab.SITUATIONS:
        for r in range(5):
            t = [json.loads(v) for v in (lab.OUT / f"E1/llm-command/f-{s}-{r}.jsonl").read_text().splitlines()]
            if not (lab.OUT / f"E1/score/f-{s}-{r}.json").exists(): jobs.append((s, r, dict(zip(space.COMMAND, t[lab.best(t)]["x"]))))
    lab.pool(one, jobs, n)


def rates(arm, s, runs, strict):
    out = []
    for r in range(runs):
        t = json.loads((lab.OUT / f"E1/score/{arm}-{s}-{r}.json").read_text())["starts"]; assert len(t["passed"]) == 200 and t["seed"] == seeds.load("E1", s)
        p = np.array(t["passed"]); out.append(100 * np.mean(p * (1 - np.array(t["floor"])) if strict else p))
    return np.array(out)


def between(a, b, seed=0):
    g = np.random.default_rng(seed); d = [g.choice(a, len(a)).mean() - g.choice(b, len(b)).mean() for _ in range(10_000)]
    return dict(points=float(a.mean() - b.mean()), low=float(np.percentile(d, 2.5)), high=float(np.percentile(d, 97.5)))


def show():
    runs, out = dict(a=5, d=20, f=5), {}
    for strict in (False, True):
        for s in lab.SITUATIONS:
            v = {k: rates(k, s, n, strict) for k, n in runs.items()}; row = dict(mean={k: float(x.mean()) for k, x in v.items()}, runs={k: x.tolist() for k, x in v.items()}, **{f"{p} - {q}": between(v[p], v[q]) for p, q in ("af", "fd", "ad")})
            out[f"{s}, {'strict' if strict else 'main'}"] = row; print(s, "strict" if strict else "main", {k: round(x, 1) for k, x in row["mean"].items()}, *(f"{k}: {row[k]['points']:+.1f} [{row[k]['low']:.1f}, {row[k]['high']:.1f}]" for k in ("a - f", "f - d", "a - d")))
    for k, words in (("a - f", "weight edits add value"), ("f - d", "the LLM adds value over random search in the command space")):
        n = sum(out[f"{s}, main"][k]["low"] > 0 for s in lab.SITUATIONS); out[words] = n >= 2; print(words, ":", "shown" if n >= 2 else "not shown", f"({n} of 3 above 0)")
    lab.save(lab.OUT / "follow-up.json", out)


if __name__ == "__main__": score(int(sys.argv[2]) if len(sys.argv) > 2 else 8) if sys.argv[1] == "score" else show()
