"""Writes ../numbers.tex: every number in the paper that comes from data, as a macro or as the rows of a table.
   run by ../build.sh: numbers.py
Main results: the bar and the sill that span the whole way from ../../results-spanning/, the shove from ../../results/.
Macros that begin with Narrow come from obstacles 80 cm wide, which could be walked around. They belong in the appendix only.
Macros that begin with Pub or NarrowPub are the published edits of the first experiments.

Names of the main macros are put together from parts. X is Bar, Sill or Shove, or NarrowBar, NarrowSill.
  method Y            Edits (LLM, weight edits), Random, CMA, CMANoComp (CMA-ES without compensation), Cmds (random search over commands), LLMCmds (LLM, commands)
  XYMean XYCI         mean unseen pass rate over runs, %, and its 95% bootstrap interval over runs; XYLowest XYHighest the range of the runs
  XYStrict XYLine     the same rate if only the feet may touch the floor, and if the pass must end within 30 cm of the line; each also with CI
  XYEightyRuns        runs with 80% or more on unseen starts          XYPasses XYStrictPasses   passes over all runs, and those with only the feet on the floor
  XYUsed XYPractice   mean rollouts used, mean final practice score of 10
  XYFirstRuns XYFirst runs that reached 8 of 10 in practice, and the median number of rollouts to get there over all runs
  XYTries             tries of each LLM session (Edits and LLMCmds only)
  X<contrast>         EditsMinusSearch (better of Random and CMA), EditsMinusLLMCmds, EditsMinusCmds, LLMCmdsMinusCmds, EditsMinusCMANoComp (post hoc), CMACompGain (CMA minus CMANoComp);
                      points, with CI; all but the last also with Strict and Line before CI. The second readings of EditsMinusSearch are not in the plan
  XComp<arm>          published edit with compensation Full, None, Angle (angle term only), Last (previous-action term only): k/500, also Pct, CI, and Cost, CostCI (full minus this arm)
  XRob<who><what>     % of 300 starts; who: Pub, Edits, CMA (median runs), Unedited; what: Nominal Strict Noise Light Heavy Slippery Grippy Quick Slow
  Decision<contrast>  shown or not shown, with Count
  Rows...             table bodies: Search, Contrast, SecondReadings, Compensation, Robust, and the same after RowsNarrow
The program stops if a run or a cell is missing."""
import json, pathlib, re
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
E = json.loads((HERE.parent / "data/evidence.json").read_text())
S = {"low-bar": "Bar", "sill": "Sill", "shove": "Shove"}; SHORT = {"low-bar": "Bar, 19 cm", "sill": "Sill, 20 mm", "shove": "Shove, 0.6 N s"}; OLDPUB = {"low-bar": "NarrowPubBar", "sill": "NarrowPubSill", "shove": "PubShove"}
M, MEANS = {}, {}


def wilson(k, n):
    z = 1.96; p = k / n; m, h = p + z * z / 2 / n, z * (p * (1 - p) / n + z * z / 4 / n / n) ** .5
    return [100 * (m - h) / (1 + z * z / n), 100 * (m + h) / (1 + z * z / n)]


num = lambda v: f"{v:,}".replace(",", "{,}")
count = lambda k, n: f"{k}/{n} ({wilson(k, n)[0]:.0f} to {wilson(k, n)[1]:.0f})"
signed = lambda v: "0.0" if abs(v) < .05 else ("$-$" if v < 0 else "+") + f"{abs(v):.1f}"
plain = lambda v: ("$-$" if v <= -.05 else "") + f"{abs(v):.1f}"
span = lambda c: f"[{plain(c[0])}, {plain(c[1])}]"
word = lambda n: ("zero one two three four five six seven eight nine ten eleven twelve thirteen".split() + [str(n)])[min(n, 13)] if n <= 13 else str(n)
def pval(p):
    if p >= .001: return f"{p:.3f}" if p < .1 else f"{p:.2f}"
    m, e = f"{p:.0e}".split("e"); return rf"${m}\times10^{{{int(e)}}}$"


# published evidence
two, one, J, R = E["second"], E["first"], E["journal"], E["recipes"]
rows = []
for s, n in OLDPUB.items():
    a, b = one[s], two[s]
    M.update({f"{n}Edit": b["edit"], f"{n}Walk": b["walk"], f"{n}WalkSpeed": b["walk_speed"], f"{n}FirstEdit": a["edit"], f"{n}FirstWalk": a["walk"], f"{n}FirstOther": a["other"], f"{n}OnlyEdit": b["paired"][0], f"{n}OnlyWalk": b["paired"][1],
              f"{n}FirstOnlyEdit": a["paired_other"][0], f"{n}FirstOnlyOther": a["paired_other"][1], f"{n}FirstP": pval(a["paired_other"][2]), f"{n}Tries": J[s]["entries"], f"{n}Rollouts": J[s]["rollouts"],
              f"Pub{S[s]}Parameters": num(R[s]["parameters"]), f"Pub{S[s]}Wrapper": R[s]["wrapper"]})
    rows.append(f"{SHORT[s]} & 1 & {count(a['edit'], 100)} & {count(a['walk'], 100)} & {count(a['other'], 100)} & {a['paired_walk'][0]}, {a['paired_walk'][1]} & {pval(a['paired_walk'][2])} \\\\")
    rows.append(f" & 2 & {count(b['edit'], 100)} & {count(b['walk'], 100)} & {count(b['other'], 100) if 'other' in b else '--'} & {b['paired'][0]}, {b['paired'][1]} & {pval(b['paired'][2])} \\\\" + (r"\addlinespace" if s != "shove" else ""))
M["RowsNarrowPublished"] = "\n".join(rows)
M.update(NarrowPubEditLow=min(two[s]["edit"] for s in S), NarrowPubEditHigh=max(two[s]["edit"] for s in S), NarrowPubWalkLow=min(two[s]["walk"] for s in S), NarrowPubWalkHigh=max(two[s]["walk"] for s in S), PubShoveOther=two["shove"]["other"],
         RampEntries=J["ramp"]["entries"], RampEdits=J["ramp"]["entries"] - J["ramp"]["unedited"], RampUnedited=word(J["ramp"]["unedited"]), RampPassed=word(sum(J["ramp"]["passed"])),
         PubMostTries=max(J[s]["entries"] for s in S), PubAllTries=sum(j["entries"] for j in J.values()), PubAllEdits=sum(j["entries"] - j["unedited"] for j in J.values()), PubAllRollouts=num(sum(j["rollouts"] for j in J.values())),
         NarrowPubHeadStarts=E["head"]["starts"], NarrowPubHeadMean=E["head"]["mean"], NarrowPubHeadMost=E["head"]["most"], FootLift=E["lift"], PublishedNames=E["published"]["names"], PublishedFiles=E["published"]["files"],
         WalkParameters=num(E["walk_parameters"]), AllParameters=num(5 * E["walk_parameters"]), Mass=f"{E['mass']:.2f}", WrapperLow=min(R[s]["wrapper"] for s in S), WrapperHigh=max(R[s]["wrapper"] for s in S))
bar = [(p, o, e) for p, o, e in zip(*(J["low-bar"][k] for k in ("passed", "of", "edited"))) if e]
M.update(NarrowPubBarPracticeEdits=word(len(bar)), NarrowPubBarPracticePerfect=word(sum(p == o for p, o, _ in bar)))
x = {(s, l): (a, b, n) for s, l, a, b, n in E["extra"]}
M.update(PubShoveSlipEdit=x["shove", "half the grip"][0], PubShoveSlipWalk=x["shove", "half the grip"][1], NarrowPubBarSlip=x["low-bar", "half the grip"][0], HipNoFaultEdit=x["sensor", "no fault"][0], HipNoFaultWalk=x["sensor", "no fault"][1])
half = {(s, l): v for (s, l), v in x.items() if s in S and l in ("half the grip", "battery at 6.4 V")}
M["RowsNarrowHard"] = "\n".join(f"{SHORT[s]} & {l[0].upper() + l[1:]} & {count(a, n)} & {count(b, n)} \\\\" for s, l in ((s, l) for s in S for l in ("half the grip", "battery at 6.4 V")) for a, b, n in [half[s, l]])
NAME = {"low-bar": "Bar", "sill": "Sill", "shove": "Shove", "motor": "Knee motor", "sensor": "Hip sensor", "groove": "Nod"}


def free(r):
    seen = {(e["op"], e.get("joint", e.get("input", "")).replace("left_", "").replace("right_", "")): (2 if e["op"] == "swing" and e.get("around") else 1) for e in r["edits"]}; return sum(seen.values())


def tex_edits(r):
    done, t = set(), []
    for e in r["edits"]:
        j = e.get("joint", e.get("input", "")); leg = j.split(":")[-1].startswith(("left_", "right_")); b = j.replace("left_", "").replace("right_", "").replace("_", " ")
        mirrored = leg and sum(q.get("joint", "").endswith(j.split("_", 1)[1]) and q["op"] == e["op"] for q in r["edits"] if "joint" in q) == 2
        if mirrored:
            if (e["op"], b) in done: continue
            done.add((e["op"], b))
        else: b = j.replace("_", " ").replace(":", " of ")
        val = {"pose": lambda: signed2(e["add"]), "swing": lambda: rf"$\times$ {signed2(e['by'], 0)} around {signed2(e['around'])}" if e.get("around") else rf"$\times$ {signed2(e['by'], 0)}",
               "sense": lambda: rf"$\times$ {signed2(e['by'], 0)}" if "by" in e else signed2(e["add"]), "mix": lambda: rf"plus {e['by']} times {e['from'].replace('_', ' ')}" if "from" in e else ""}[e["op"]]()
        t.append(f"{e['op']} {b} {val}")
    return "; ".join(t)


def signed2(v, plus=1): return ("$-$" if v < 0 else "+" if plus else "") + f"{abs(v):g}"


M["RowsRecipes"] = "\n".join(f"{NAME[s]} & {tex_edits(R[s])} & {R[s]['command']} & {free(R[s])} & {R[s]['wrapper']} & {num(R[s]['parameters'])} \\\\" for s in NAME)
M["RowsTries"] = "\n".join(f"{NAME.get(s, 'Ramp, 12 degrees')} & {j['entries']} & {j['unedited']} & {j['entries'] - j['unedited']} & {j['rollouts']} & {sum(p == o for p, o in zip(j['passed'], j['of']))} & {max(zip(j['passed'], j['of']), key=lambda v: v[0] / v[1])[0]}/{max(zip(j['passed'], j['of']), key=lambda v: v[0] / v[1])[1]} \\\\" for s in ("low-bar", "sill", "shove", "ramp", "motor", "sensor", "groove") for j in [J[s]])
M["RowsFaults"] = "\n".join(f"{NAME[s]} & {count(two[s]['edit'], 100)} & {count(two[s]['walk'], 100)} & {two[s]['walk_speed'] if two[s]['walk'] else 'any'} \\\\" for s in ("motor", "sensor", "groove"))
pil = E["pilot"]; rec = lambda arm: sum(pil[f"{k} {arm}"][0] for k in ("offset", "motor", "motor+speed"))
M.update(PilotScript=rec("script"), PilotNone=rec("none"), PilotTold=rec("told"), PilotOf=sum(pil[f"{k} script"][1] for k in ("offset", "motor", "motor+speed")), PilotTorque=pil["torque script"][0], PilotTorqueNone=pil["torque none"][0])
M["RowsPilot"] = "\n".join(f"{t} & " + " & ".join(count(*pil[f'{k} {a}']) for a in ("none", "script", "told")) + r" \\" for k, t in {"offset": "Joint reading off by 0.5 rad", "motor": "Motor inverted", "motor+speed": "Motor and speed sensor inverted", "torque": "Motor at 25\\% torque"}.items())
for j, v in E["center"].items(): M["Center" + "".join(w.title() for w in j.split("_"))] = signed2(v, 0)
M.update(CommitRule=E["commits"]["rule"], CommitLab=E["commits"]["lab"], CommitFrozen=E["commits"]["frozen"])

# the experiments of this paper
EDIT = HERE.parents[1]; NEW, OLD = EDIT / "results-spanning", EDIT / "results"
WHERE = {"low-bar": NEW, "sill": NEW, "shove": OLD}
METHOD = dict(a=("Edits", "LLM, weight edits", 5), b=("Random", "Random search, weight edits", 20), c=("CMA", "CMA-ES, weight edits", 20), e=("CMANoComp", "CMA-ES, no compensation", 20), d=("Cmds", "Random search, commands", 20), f=("LLMCmds", "LLM, commands", 5))
PAIRS = {("a", "f"): "EditsMinusLLMCmds", ("a", "d"): "EditsMinusCmds", ("f", "d"): "LLMCmdsMinusCmds", ("a", "e"): "EditsMinusCMANoComp"}
ABL = dict(full=("Full", "Full"), none=("None", "None"), angle=("Angle", "Angle term only"), last=("Last", "Previous-action term only"))
WHO = {"published": ("Pub", "Fixed edit"), "median-a": ("Edits", "LLM edits, median run"), "median-c": ("CMA", "CMA-ES, median run"), "unedited": ("Unedited", "Unedited, best speed")}
COND = dict(nominal="Nominal", strict="Strict", noise="Noise", light="Light", heavy="Heavy", slippery="Slippery", grippy="Grippy", quick="Quick", slow="Slow")
READING = {"": lambda t: t["passed"] == 1, "Strict": lambda t: (t["passed"] == 1) & (t["floor"] == 0), "Line": lambda t: (t["passed"] == 1) & (abs(t["aside"]) <= .3)}
load = lambda p: json.loads(p.read_text())
one_d = lambda v: f"{v:.1f}"


def starts(folder, arm, s, run):
    t = load(folder / f"E1/score/{arm}-{s}-{run}.json")["starts"]; assert len(t["passed"]) == 200 and not t["errors"]
    return {k: np.array(v) for k, v in t.items() if isinstance(v, list)}


def tries(folder, arm, s, run):
    if arm in "af": return [json.loads(x) for x in (folder / ("E1/llm" if arm == "a" else "E1/llm-command") / f"{arm}-{s}-{run}.jsonl").read_text().splitlines()]
    return load(folder / f"E1/search/{arm}-{s}-{run}.json")["tries"]


def interval_of_mean(x, *key):
    """Percentile bootstrap over runs with the draws of experiments/analyse.py, so its intervals come out again."""
    x = np.asarray(x, float); g = np.random.default_rng([2026, *" ".join(key).encode()]); return np.percentile(x[g.integers(len(x), size=(10_000, len(x)))].mean(1), [2.5, 97.5])


def means(x, *key):
    """The bootstrap means of experiments/analyse.py."""
    x = np.asarray(x, float); return x[np.random.default_rng([2026, *" ".join(key).encode()]).integers(len(x), size=(10_000, len(x)))].mean(1)


def interval_of_difference(a, b):
    """The draws of experiments/decide.py."""
    g = np.random.default_rng(0); return np.percentile([g.choice(a, len(a)).mean() - g.choice(b, len(b)).mean() for _ in range(10_000)], [2.5, 97.5])


def difference(name, points, ci): M[name], M[name + "CI"] = signed(points), span(ci); return f"{signed(points)} {span(ci)}"


def same(a, b): assert np.allclose(a, b, atol=.051), (a, b)


def situation(s, folder, n):
    """All macros of one situation; n is the name in front, for example Bar or NarrowBar. Returns the table rows."""
    T, D = load(folder / "tables.json"), load(NEW / "decisions.json") if folder == WHERE[s] else None; F = load(folder / "follow-up.json"); rate, rows = {}, []
    for i, (arm, (short, label, runs)) in enumerate(METHOD.items()):
        got = [starts(folder, arm, s, r) for r in range(runs)]; ts = [tries(folder, arm, s, r) for r in range(runs)]; k = n + short
        for reading, good in READING.items():
            v = rate[arm, reading] = np.array([100 * good(t).mean() for t in got]); ci = interval_of_mean(v, s, arm)
            M[f"{k}{reading or 'Mean'}"], M[f"{k}{reading}CI"] = one_d(v.mean()), span(ci)
            if not reading: top = ci
        v = rate[arm, ""]; first = [next((10 * (j + 1) for j, t in enumerate(x) if t["passed"] >= 8), None) for x in ts]; mid = float(np.median([f or np.inf for f in first])); used = [10 * len(x) for x in ts]
        curve = np.mean([np.maximum.accumulate([t["passed"] for t in x] + [0] * (60 - len(x))) for x in ts], 0)
        if arm != "f": r = T[f"E1 {s} {arm}"]; same(v, r["scores"]); same(top, r["ci"]); same(rate[arm, "Strict"].mean(), r["strict"]); same(curve, r["curve"]); assert first == r["first8"]
        else: same(v, F[f"{s}, main"]["runs"]["f"])
        if D:
            for reading, name in (("", "main"), ("Strict", "strict"), ("Line", "within 30 cm of the line")): same(rate[arm, reading], D[f"{s}, {name}"]["runs"][arm])
        M.update({f"{k}Lowest": one_d(min(v)), f"{k}Highest": one_d(max(v)), f"{k}EightyRuns": int((v >= 80).sum()), f"{k}Practice": one_d(curve[-1]), f"{k}Used": f"{np.mean(used):.0f}",
                  f"{k}FirstRuns": sum(f is not None for f in first), f"{k}First": "over 600" if np.isinf(mid) else f"{mid:.0f}"})
        if arm in "af": M[k + "Tries"] = ", ".join(str(len(x)) for x in ts)
        MEANS[n, short] = dict(runs=v.tolist(), mean=float(v.mean()), ci=list(map(float, top)), curve=curve.tolist(), used=used, end=[max(t["passed"] for t in x) for x in ts])
        rows.append((rf"\multirow{{6}}{{*}}{{{SHORT[s]}}}" if not i else "") + f" & {label} & {runs} & {M[k + 'Mean']} {M[k + 'CI']} & {M[k + 'Strict']} & {M[k + 'Line']} & {M[k + 'EightyRuns']} & {M[k + 'Used']} & {M[k + 'FirstRuns']} & {M[k + 'First']} \\\\")
    c = T[f"E1 {s} contrast"]; assert c["better"] == "c"; ce = T[f"E1 {s} c-e"]
    line = [SHORT[s], difference(n + "EditsMinusSearch", c["difference"], c["ci"])]; difference(n + "CMACompGain", ce["difference"], ce["ci"])
    for (p, q), name in PAIRS.items():
        for reading, called in (("", "main"), ("Strict", "strict"), ("Line", "within 30 cm of the line")):
            a, b = rate[p, reading], rate[q, reading]; ci = interval_of_difference(a, b)
            if q != "e" and called in ("main", "strict"): r = F[f"{s}, {called}"][f"{p} - {q}"]; same([a.mean() - b.mean(), *ci], [r["points"], r["low"], r["high"]])
            if D and q != "e": r = D[f"{s}, {called}"][f"{p} - {q}"]; same([a.mean() - b.mean(), *ci], [r["points"], r["low"], r["high"]])
            text = difference(n + name + reading, a.mean() - b.mean(), ci)
            if not reading and q != "e": line.append(text)
    for reading in READING:                          # statement 1 with the draws of experiments/analyse.py, the better search chosen again in each draw
        b = {k: means(rate[k, reading], s, k, "contrast") for k in "abc"}; d = rate["a", reading].mean() - max(rate["b", reading].mean(), rate["c", reading].mean()); ci = np.percentile(b["a"] - np.maximum(b["b"], b["c"]), [2.5, 97.5])
        if reading: difference(n + "EditsMinusSearch" + reading, d, ci)
        else: same([d, *ci], [c["difference"], *c["ci"]])
    second = [[f"{SHORT[s]} & {t}", *(f"{M[n + p + r]} {M[n + p + r + 'CI']}" for p in ("EditsMinusSearch", "EditsMinusLLMCmds", "EditsMinusCmds", "LLMCmdsMinusCmds"))] for r, t in (("Strict", "feet only"), ("Line", "on line"))]
    comp = []
    for i, (k, (short, label)) in enumerate(ABL.items()):
        r = T[f"E2 {s} {k}"]; name = f"{n}Comp{short}"; M[name], M[name + "Pct"] = f"{r['passed']}/{r['n']}", one_d(100 * r["passed"] / r["n"]); M[name + "CI"] = span(r["ci"])
        text = "" if k == "full" else difference(name + "Cost", r["full_minus"], r["ci_diff"])
        comp.append((rf"\multirow{{4}}{{*}}{{{SHORT[s]}}}" if not i else "") + f" & {label} & {M[name]} & {M[name + 'Pct']} {M[name + 'CI']} & " + (text + f" & {r['only_full']}, {r['only_this']}" if text else "-- & --") + r" \\")
    M[n + "CompMatters"] = "shown" if T[f"E2 {s} none"]["matters"] else "not shown"
    rob = []
    for i, (w, (short, label)) in enumerate(WHO.items()):
        cell = {c: 100 * T[f"E3 {s} {w} {c}"]["passed"] / T[f"E3 {s} {w} {c}"]["n"] for c in COND}; M.update({f"{n}Rob{short}{COND[c]}": one_d(v) for c, v in cell.items()})
        rob.append((rf"\multirow{{4}}{{*}}{{{SHORT[s].split(',')[0]}}}" if not i else "") + f" & {label} & " + " & ".join(map(one_d, cell.values())) + r" \\")
    if folder != WHERE[s]: line.insert(1, "main measure")      # the appendix prints all readings in one table
    return rows, [" & ".join(line) + r" \\"], [" & ".join(x) + r" \\" for x in second], comp, rob


def tables(names, prefix):
    parts = [situation(s, folder, n) for s, folder, n in names]
    for i, name in enumerate(("Search", "Contrast", "SecondReadings", "Compensation", "Robust")):
        gap = "\n" if name == "Contrast" else "\n\\addlinespace\n"; M[f"Rows{prefix}{name}"] = gap.join("\n".join(p[i]) for p in parts)


tables([(s, WHERE[s], S[s]) for s in S], "")
D = load(NEW / "decisions.json")["decisions"]
for name, say in dict(DecisionEditsSearch="LLM adds value over search in the weight-edit space", DecisionEditsLLMCmds="weight edits add value over commands for the LLM", DecisionLLMCmdsCmds="LLM adds value over search in the command space", DecisionEditsCmds="LLM weight edits beat command search").items():
    M[name], M[name + "Count"] = "shown" if D[say]["shown"] else "not shown", f"{D[say]['above_0']} of 3"
own = [len(tries(WHERE[s], a, s, r)) for s in S for a in "af" for r in range(5)]; M.update(SessionTriesAll=num(sum(own)), SessionTriesFewest=min(own), SessionTriesMost=max(own))


def extra_calls(p):
    """Tool calls a session sent in the same message as another one. Checks the log against the number of tries."""
    at = [r["message"] for r in map(json.loads, p.read_text().splitlines()) if r["role"] == "call" and re.search(r"(try_(edit|command)|spanning)\.py", r["text"])]; return len(at), len(at) - len(set(at))


where = [NEW / f"E1/transcripts/{k}-{s}-{r}.jsonl" for s in ("low-bar", "sill") for k in ("edit", "command") for r in range(5)] + [OLD / f"E1/{k}/transcripts/shove-{r}.jsonl" for k in ("llm", "llm-command") for r in range(5)]
seen = [extra_calls(p) for p in where]; assert sorted(n for n, _ in seen) == sorted(own); M.update(ExtraCallsFewest=word(min(x for _, x in seen)), ExtraCallsMost=word(max(x for _, x in seen)))

# the same experiments on the narrow bar and sill: appendix only
tables([(s, OLD, "Narrow" + S[s]) for s in ("low-bar", "sill")], "Narrow")
for s in ("low-bar", "sill"):
    for arm, (short, _, runs) in METHOD.items():
        g = [starts(OLD, arm, s, r) for r in range(runs)]; p = np.concatenate([t["passed"] for t in g]) == 1; aside = abs(np.concatenate([t["aside"] for t in g]))[p]; touched = np.concatenate([t["touched"] for t in g])[p]
        M[f"Narrow{S[s]}{short}Aside"] = f"{100 * (aside > .3).mean():.0f}"
        if s == "sill": M[f"NarrowSill{short}Untouched"] = f"{100 * (1 - touched.mean()):.0f}"
for s, n in S.items():                              # contacts, main experiments: every one of the passes
    for arm, (short, _, runs) in METHOD.items():
        g = [starts(WHERE[s], arm, s, r) for r in range(runs)]; p = np.concatenate([t["passed"] for t in g]) == 1
        M[f"{n}{short}Passes"] = num(int(p.sum())); M[f"{n}{short}StrictPasses"] = num(int((p & (np.concatenate([t["floor"] for t in g]) == 0)).sum()))
v = {a: np.array(load(OLD / "tables.json")[f"E1 low-bar {a}"]["scores"]) for a in "abc"}; v["a"] = v["a"][:4]; g = np.random.default_rng([2026, *b"without low-bar-4"])
b = {a: x[g.integers(len(x), size=(10_000, len(x)))].mean(1) for a, x in v.items()}      # one old session sent most of its tries in parallel
difference("NarrowBarEditsMinusSearchFourSessions", v["a"].mean() - max(v["b"].mean(), v["c"].mean()), np.percentile(b["a"] - np.maximum(b["b"], b["c"]), [2.5, 97.5]))
at = [r["message"] for r in map(json.loads, (OLD / "E1/llm/transcripts/low-bar-4.jsonl").read_text().splitlines()) if r["role"] == "call" and "try_edit.py" in r["text"]]
assert [len(at) - len(set(at)), len(at)] == E["parallel"]; M.update(NarrowParallelExtra=E["parallel"][0], NarrowParallelOf=E["parallel"][1], NarrowParallelShared=sum(at.count(m) > 1 for m in at))

# searches done on both machines: the choice of numbers and the number of passes in every try
again = {}
for f in sorted((OLD / "E1/search-repeats").glob("*.json")):
    a, b = load(f)["tries"], load(OLD / "E1/search" / f.name)["tries"]; assert len(a) == len(b) == 60
    again[f.stem] = [(x["x"] == y["x"], x["passed"] == y["passed"]) for x, y in zip(a, b)]
first = {next(i for i, (x, _) in enumerate(v) if not x) for k, v in again.items() if k[0] in "ce"}; assert first == {11} and all(x for k, v in again.items() if k[0] in "bd" for x, _ in v)      # CMA-ES differs from the second generation on
M.update(RepeatRuns=len(again), RepeatSame=word(sum(all(x and y for x, y in v) for v in again.values())))

bad = [k for k in M if not k.isalpha()]; assert not bad, bad
(HERE.parent / "numbers.tex").write_text("% written by figures/numbers.py, do not edit\n" + "\n".join(rf"\newcommand{{\{k}}}{{{v}}}" for k, v in M.items()) + "\n")
(HERE.parent / "data/runs.json").write_text(json.dumps({f"{n} {m}": v for (n, m), v in MEANS.items()}, separators=(",", ":")) + "\n")      # what the figures draw
print(len(M), "macros")
