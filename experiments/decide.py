"""The four decisions of RULE-3.md: the repaired bar and sill from results-spanning/, the shove from results/.   python decide.py   -> results-spanning/decisions.json
Run spanning.py show first."""
import json, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent.parent; OLD, NEW = HERE / "results", HERE / "results-spanning"
WHERE = {"low-bar": NEW, "sill": NEW, "shove": OLD}; RUNS = dict(a=5, b=20, c=20, d=20, e=20, f=5); SAY = {"a - better of b, c": "LLM adds value over search in the weight-edit space", "a - f": "weight edits add value over commands for the LLM", "f - d": "LLM adds value over search in the command space", "a - d": "LLM weight edits beat command search"}
read = lambda p: json.loads(p.read_text())


def rates(arm, s, good):
    out = []
    for r in range(RUNS[arm]): t = read(WHERE[s] / f"E1/score/{arm}-{s}-{r}.json")["starts"]; assert len(t["passed"]) == 200; out.append(100 * np.mean(good({k: np.array(v) for k, v in t.items() if isinstance(v, list)})))
    return np.array(out)


def between(a, b):
    g = np.random.default_rng(0); d = [g.choice(a, len(a)).mean() - g.choice(b, len(b)).mean() for _ in range(10_000)]
    return dict(points=float(a.mean() - b.mean()), low=float(np.percentile(d, 2.5)), high=float(np.percentile(d, 97.5)))


readings = {"main": lambda t: t["passed"] == 1, "strict": lambda t: (t["passed"] == 1) & (t["floor"] == 0), "within 30 cm of the line": lambda t: (t["passed"] == 1) & (np.abs(t["aside"]) <= .3)}
out, count = {}, dict.fromkeys(SAY, 0)
for name, good in readings.items():
    for s in WHERE:
        v = {k: rates(k, s, good) for k in RUNS}; row = out[f"{s}, {name}"] = dict(mean={k: round(float(x.mean()), 1) for k, x in v.items()}, runs={k: x.tolist() for k, x in v.items()}) | {f"{p} - {q}": between(v[p], v[q]) for p, q in ("af", "fd", "ad")}
        if name == "main":
            c = read(WHERE[s] / "tables.json")[f"E1 {s} contrast"]; row["a - better of b, c"] = dict(points=c["difference"], low=c["ci"][0], high=c["ci"][1])
            for k in SAY: count[k] += row[k]["low"] > 0
        print(f"{s}, {name}".ljust(34), row["mean"], *(f"| {k}: {row[k]['points']:+.1f} [{row[k]['low']:.1f}, {row[k]['high']:.1f}]" for k in SAY if k in row))
out["decisions"] = {SAY[k]: dict(above_0=n, shown=n >= 2) for k, n in count.items()}
for k, d in out["decisions"].items(): print(k, ":", "shown" if d["shown"] else "not shown", f"({d['above_0']} of 3)")
(NEW / "decisions.json").write_text(json.dumps(out, indent=1) + "\n")
