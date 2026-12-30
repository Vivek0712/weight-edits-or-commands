"""Every estimand of RULE.md, from the files in results/. Prints tables and writes results/tables.json.   ../../.venv/bin/python -B analyse.py
Parts that are not complete are marked and get no decision."""
import json, math
import numpy as np
import lab
from score import ABLATION, CONDITIONS, PUBLISHED, RUNS, median
from search import ARMS, TRIES

DRAWS, NAMES = 10_000, dict(a="LLM") | ARMS
READ = lambda p: json.loads(p.read_text()) if p.exists() else None
OUT = {}


class Interval(list):
    """Prints with one decimal. The decisions compare the exact limits."""
    def __str__(self): return "[" + ", ".join(f"{v:.1f}" for v in self) + "]"


def interval(draws): return Interval(float(v) for v in np.percentile(draws, [2.5, 97.5]))


def wilson(k, n):
    z = 1.96; p = k / n; m, h = p + z * z / 2 / n, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n)
    return [round(float(100 * v / (1 + z * z / n)), 1) for v in (m - h, m + h)]


def rng(*key): return np.random.default_rng([2026, *" ".join(key).encode()])


def means(x, *key):
    x = np.asarray(x, float); return x[rng(*key).integers(len(x), size=(DRAWS, len(x)))].mean(1)


def tries_of(arm, s, run):
    if arm == "a":
        f = lab.OUT / f"E1/llm/a-{s}-{run}.jsonl"; return [json.loads(t) for t in f.read_text().splitlines()] if f.exists() else None
    r = READ(lab.OUT / f"E1/search/{arm}-{s}-{run}.json"); return r and r["tries"]


def e1():
    added = {}
    for s in lab.SITUATIONS:
        print(f"\nE1 {s}: returned policy on 200 unseen starts\n{'arm':26} runs  mean pass % [95%]        strict %  runs>=80%  best practice/10  rollouts used  first 8/10: runs, median rollouts")
        score, curve = {}, {}
        for arm in NAMES:
            runs = [(READ(lab.OUT / f"E1/score/{arm}-{s}-{r}.json"), tries_of(arm, s, r)) for r in range(RUNS[arm])]; runs = [x for x in runs if x[0] and x[1]]
            if not runs: continue
            v = [x["starts"] for x, _ in runs]; score[arm] = [100 * np.mean(x["passed"]) for x in v]
            strict = np.mean([100 * np.mean([p and not f for p, f in zip(x["passed"], x["floor"])]) for x in v])
            first = [next((10 * (i + 1) for i, t in enumerate(ts) if t["passed"] >= 8), math.inf) for _, ts in runs]
            top = [np.maximum.accumulate([t["passed"] for t in ts] + [0] * (TRIES - len(ts))) for _, ts in runs]      # a run that stopped early keeps its best
            curve[arm] = np.mean(top, 0).round(2).tolist(); used = np.mean([10 * len(ts) for _, ts in runs]); mid = float(np.median(first))
            OUT[f"E1 {s} {arm}"] = r = dict(runs=len(runs), of=RUNS[arm], scores=score[arm], mean=round(float(np.mean(score[arm])), 1), ci=interval(means(score[arm], s, arm)), strict=round(float(strict), 1), share80=round(float(np.mean(np.array(score[arm]) >= 80)), 3),
                                            curve=curve[arm], used=float(used), first8=[None if math.isinf(f) else f for f in first], first8_median=None if math.isinf(mid) else mid)
            print(f"{arm} {NAMES[arm]:24} {len(runs):2}/{RUNS[arm]:<2} {r['mean']:5} {str(r['ci']):16} {strict:13.1f} {100 * r['share80']:9.0f} {np.mean([t[-1] for t in top]):15.1f} {used:15.0f} {sum(map(math.isfinite, first)):13}/{len(first)}, {r['first8_median'] or 'more than budget'}")
        if curve:
            print("  mean best practice score after rollouts " + "  ".join(f"{10 * k:4}" for k in (1, 5, 10, 20, 30, 40, 50, 60)))
            for arm, c in curve.items(): print(f"  {NAMES[arm]:39} " + "  ".join(f"{c[k - 1]:4.1f}" for k in (1, 5, 10, 20, 30, 40, 50, 60)))
        full = lambda arms: all(len(score.get(a, [])) == RUNS[a] for a in arms)
        if full("abc"):
            a, b, c = (means(score[k], s, k, "contrast") for k in "abc"); better = max("bc", key=lambda k: np.mean(score[k]))
            d = np.mean(score["a"]) - np.mean(score[better]); ci, fixed = interval(a - np.maximum(b, c)), interval(a - (b if better == "b" else c)); added[s] = ci
            OUT[f"E1 {s} contrast"] = dict(better=better, difference=round(float(d), 1), ci=ci, ci_fixed_arm=fixed)
            print(f"  LLM minus better of b and c ({better}): {d:+.1f} points {ci}   (interval with {better} held fixed: {fixed})   {'above 0' if ci[0] > 0 else 'not above 0'}; {'no worse' if ci[0] > -10 else 'no worse is not shown'}")
        else: print("  main contrast: not complete")
        if full("ce"):
            d = means(score["c"], s, "c", "comp") - means(score["e"], s, "e", "comp"); print(f"  CMA-ES with minus without compensation: {np.mean(score['c']) - np.mean(score['e']):+.1f} points {interval(d)}")
            OUT[f"E1 {s} c-e"] = dict(difference=round(float(np.mean(score["c"]) - np.mean(score["e"])), 1), ci=interval(d))
    if len(added) == 3:
        n = sum(c[0] > 0 for c in added.values()); worse = [s for s, c in added.items() if c[0] > -10]
        OUT["E1 decision"] = dict(adds_value=n >= 2, above_0=n, no_worse=worse)
        print(f"\nE1 decision: the interval is above 0 in {n} of 3 situations, so 'the LLM adds value over search' is {'shown' if n >= 2 else 'not shown'}. No worse: {', '.join(worse) or 'in none'}.")
    else: print("\nE1 decision: not complete")


def e2():
    for s in lab.SITUATIONS:
        got = {k: r["starts"] for k in ABLATION if (r := READ(lab.OUT / f"E2/{s}-{k}.json"))}
        if not got: continue
        print(f"\nE2 {PUBLISHED[s]} ({s})")
        for k, r in got.items():
            p = np.array(r["passed"]); n = len(p); o = OUT[f"E2 {s} {k}"] = dict(passed=int(p.sum()), n=n, ci=wilson(p.sum(), n), fell=sum(r["fell"]))
            text = f"  {k:6} {o['passed']}/{n} {o['ci']} fell {o['fell']}"
            if k != "full" and "full" in got:
                assert r["seed"] == got["full"]["seed"]
                f = np.array(got["full"]["passed"]); d = 100 * (f - p); o["full_minus"], o["ci_diff"], o["only_full"], o["only_this"] = round(float(d.mean()), 1), interval(means(d, s, k)), int((d > 0).sum()), int((d < 0).sum())
                text += f"   full minus {k}: {o['full_minus']:+} points {o['ci_diff']}, only full passed {o['only_full']}, only {k} {o['only_this']}"
                if k == "none": o["matters"] = o["ci_diff"][0] > 10; text += f"   compensation {'matters' if o['matters'] else 'is not shown to matter'}"
            print(text)


def e3():
    for s in lab.SITUATIONS:
        who = dict(published=PUBLISHED[s] + " (published)", unedited=f"unedited walk at {lab.world.BEST[s]} m/s") | {f"median-{a}": f"{NAMES[a]}, median run" for a in "ac"}
        got = {w: {c: r["starts"] for c in CONDITIONS if (r := READ(lab.OUT / f"E3/{s}-{w}-{c}.json"))} for w in who}
        if not any(got.values()): continue
        cols = ["nominal", "strict", *[c for c in CONDITIONS if c != "nominal"]]
        print(f"\nE3 {s}: passed, % [95%]\n{'':30}" + "".join(f"{c:>19}" for c in cols))
        for w, r in got.items():
            if not r: continue
            if w.startswith("median"): who[w] += f" ({median(w[-1], s)})"
            text = f"{who[w]:30}"
            for c in cols:
                x = r.get("nominal" if c == "strict" else c)
                if not x: text += f"{'-':>19}"; continue
                k = sum(p and not (c == "strict" and f) for p, f in zip(x["passed"], x["floor"])); n = len(x["passed"])
                OUT[f"E3 {s} {w} {c}"] = dict(passed=k, n=n, ci=wilson(k, n), fell=sum(x["fell"])); text += f"{100 * k / n:6.1f} {str(wilson(k, n)):>12}"
            print(text)


if __name__ == "__main__":
    e1(), e2(), e3()
    broken = [(READ(f)["starts"]["errors"], str(f.relative_to(lab.OUT))) for d in ("E1/score", "E2", "E3") for f in sorted((lab.OUT / d).glob("*.json"))]
    OUT["blew up"] = {n: k for k, n in broken if k}; print(f"\nScored rollouts whose physics or network blew up, counted as falls: {sum(k for k, _ in broken)}", OUT["blew up"] or "")
    lab.save(lab.OUT / "tables.json", OUT)
