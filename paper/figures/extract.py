"""Collects the evidence that existed before the new experiments into data/evidence.json. Sources are read only. Run once.
   uv run --no-project --python 3.12 --with numpy --with mujoco==4.2.0 --with onnxruntime python -P extract.py
The first test's raw file and the pilot's raw file are in the private predecessor of the public repository, so the counts taken from them are kept here."""
import collections, hashlib, json, math, os, pathlib, re, subprocess, sys
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PAPERS, MOVE, OLD = ROOT / "papers", ROOT / "move-lab", ROOT / "lab"
os.environ["QUACK_REPO"] = str(ROOT / "quack-the-microduck"); sys.path.insert(0, str(MOVE / "lab"))
import numpy as np, mujoco, recipe    # noqa: E402
lines = lambda p: [json.loads(x) for x in p.read_text().splitlines()]


def mcnemar(a, b):
    """Starts only a passed, starts only b passed, exact two-sided p."""
    x, y = sum(p and not q for p, q in zip(a, b)), sum(q and not p for p, q in zip(a, b)); n = x + y
    return [x, y, min(1., 2 * sum(math.comb(n, i) for i in range(min(x, y) + 1)) / 2 ** n) if n else 1.]


out = {}
# second test: per-start strings
second = json.loads((MOVE / "docs/results/test-2.json").read_text())["rows"]
MOVES = {"low-bar": "Limbo walk", "sill": "High step", "shove": "Wide walk", "sensor": "Trusted hip", "motor": "Rewired knee", "groove": "Groove walk"}
marks = {c for r in second for c in r["per_start"]}; print("marks", marks)
t = out["second"] = {}
for s, name in MOVES.items():
    rows = [r for r in second if r["situation"] == s]; ok = lambda r: [c == "P" or c == "#" or c == "x" for c in r["per_start"]]
    ok = lambda r: [c != "." and c != "F" for c in r["per_start"]]
    for r in rows: assert len({tuple(x["seeds"]) for x in rows}) == 1 and sum(ok(r)) == r["passed"], (s, r["who"], sum(ok(r)), r["passed"])
    e = next(r for r in rows if r["who"] == name); w = max((r for r in rows if r["who"] == "microduck-walk v7"), key=lambda r: r["passed"])
    t[s] = dict(edit=e["passed"], fell=e["fell"], walk=w["passed"], walk_speed=w["speed"], speeds={str(r["speed"]): r["passed"] for r in rows if r["who"] == "microduck-walk v7"}, n=e["n"], paired=mcnemar(ok(e), ok(w)))
    others = [r for r in rows if r["who"] not in (name, "microduck-walk v7")]
    if others: t[s]["other"] = max(r["passed"] for r in others)
# first test
first = json.loads((OLD / "movelab/results/test.json").read_text()); t = out["first"] = {}
for s in ("low-bar", "sill", "shove"):
    by = collections.defaultdict(list)
    for r in first["full"]:
        if r["situation"] == s: by[r["who"], r["command"][0]].append(r)
    k = lambda c: sum(r["passed"] for r in by[c]); e = (MOVES[s], .1 if (MOVES[s], .1) in by else .2)
    w = max((c for c in by if c[0] == "microduck-walk v7"), key=k); o = max((c for c in by if c[0] not in (MOVES[s], "microduck-walk v7")), key=k)
    assert [r["seed"] for r in by[e]] == [r["seed"] for r in by[o]] == [r["seed"] for r in by[w]]
    t[s] = dict(edit=k(e), walk=k(w), walk_speed=w[1], other=k(o), other_name=o[0], n=len(by[e]), paired_other=mcnemar(*[[r["passed"] for r in by[c]] for c in (e, o)]), paired_walk=mcnemar(*[[r["passed"] for r in by[c]] for c in (e, w)]))
# published policies: names and distinct files among those that ran
have = [x for x in json.loads((OLD / "movelab/rivals/LIST.json").read_text()) if "local" in x and x["repo"] != "cagataydev/microduck-walk"]
bad = {r["who"] for r in first["screen"] if "error" in r}; ran = [x for x in have if x["repo"] not in bad]
out["published"] = dict(names=len(ran), files=len({hashlib.sha256((OLD / "movelab/rivals" / x["local"]).read_bytes()).hexdigest() for x in ran}))
# harder levels
t = out["extra"] = []
for l in (MOVE / "docs/results/extra.txt").read_text().splitlines():
    m = re.match(r"(\S+)\s+(.+?)\s{2,}(?:.+?) (\d+)/(\d+)\s+plain walk (\d+)/(\d+)", l)
    if m: t.append([m[1], m[2], int(m[3]), int(m[5]), int(m[4])])
    if l.startswith("Limbo"): m = re.search(r"in ([\d.]+)%.*?, ([\d.]+) to ([\d.]+)%, in (\d+) of (\d+)", l); out["head"] = dict(mean=float(m[1]), most=float(m[3]), starts=int(m[4]), n=int(m[5]))
    if "feet lift" in l: out["lift"] = float(re.search(r"lift ([\d.]+)", l)[1])
# journals
out["journal"] = {f.stem: dict(entries=len(r := lines(f)), unedited=sum(not x["edits"] for x in r), rollouts=sum(len(x["trials"]) for x in r), passed=[x["passed"] for x in r], of=[len(x["trials"]) for x in r], edited=[bool(x["edits"]) for x in r]) for f in sorted((MOVE / "lab/journal").glob("*.jsonl"))}
# recipes: network parameters that change, and numbers of the affine wrapper that differ from the identity
base = recipe.base_bytes("microduck-walk v7"); T = recipe.tensors(base); get = lambda d, n: np.frombuffer(bytes(d[T[n][0][0]:sum(T[n][0])]), "<f4")
walk = [n for n in T if n.startswith("walk_mlp")]; out["walk_parameters"] = int(sum(get(base, n).size for n in walk)); t = out["recipes"] = {}
for s in MOVES:
    r = json.loads((MOVE / f"lab/recipes/{s}.json").read_text()); b = recipe.build(r); ch = {n.removeprefix("walk_"): int((get(base, n) != get(b, n)).sum()) for n in walk}
    rows = {"mlp.6.weight": 128}; col = 512
    d, D, e, M = np.zeros(65), np.ones(65), np.zeros(15), np.eye(15)
    for x in r["edits"]:
        def sense(i, by, add): d[i] += D[i] * add; D[i] *= by
        if x["op"] == "sense": sense(recipe.INPUTS.index(x["input"]), x.get("by", 1), x.get("add", 0)); continue
        j = recipe.JOINTS.index(x["joint"])
        if x["op"] == "pose": e[j] += x["add"] / .9; sense(6 + j, 1, -x["add"]); sense(36 + j, 1, -x["add"] / .9)
        if x["op"] == "swing": c = x.get("around", 0); M[j] *= x["by"]; e[j] = x["by"] * (e[j] - c) + c
        if x["op"] == "mix": k = recipe.JOINTS.index(x["from"]); M[j] += x["by"] * M[k]; e[j] += x["by"] * e[k]
    t[s] = dict(changed_bytes=ch, wrapper=int((d != 0).sum() + (D != 1).sum() + (abs(e) > 1e-12).sum() + (M != np.eye(15)).sum()), edits=r["edits"], command=r["command"][0], tensors=sorted(k for k, v in ch.items() if v))
    size = {"mlp.0.weight": 512 * int((D != 1).sum()), "mlp.0.bias": 512, "mlp.6.weight": 128 * int((M != np.eye(15)).any(1).sum()), "mlp.6.bias": int(((abs(e) > 1e-12) | (M != np.eye(15)).any(1)).sum())}
    t[s]["parameters"] = sum(size[k] for k in t[s]["tensors"])
# earlier pilot without a language model
p = json.loads((OLD / "bench/edit/sealed.json").read_text())["trials"]; t = out["pilot"] = {}
for r in p: x = t.setdefault(f"{r['fault']['kind']} {r['arm']}", [0, 0]); x[1] += 1
for l in (OLD / "bench/edit/run.log").read_text().splitlines():
    if m := re.match(r"(\S+)\s+(\S+)\s+recovered (\d+)/(\d+)", l): t[f"{m[1]} {m[2]}"][0] = int(m[3]); assert t[f"{m[1]} {m[2]}"][1] == int(m[4])
# robot
m = mujoco.MjModel.from_xml_path(str(ROOT / "quack-the-microduck/app/physics/duck.xml")); out["mass"] = round(float(m.body_mass.sum()), 3)
out["mujoco"] = mujoco.__version__
# LLM sessions: number of tries only. No outcome is read here.
L = PAPERS / "edit/results/E1/llm"; out["sessions"] = {s: [sum(1 for _ in (L / f"a-{s}-{i}.jsonl").open()) for i in range(5)] for s in ("low-bar", "sill", "shove")}
a = " ".join((L / "AUDIT.md").read_text().split()); out["parallel"] = [int(x) for x in re.search(r"low-bar-4 sent (\d+) of its (\d+) tries", a).groups()]; out["one_extra"] = int(re.search(r"(\d+) sessions sent one extra call", a)[1])
out["center"] = json.loads((PAPERS / "edit/experiments/center.json").read_text())["center"]
git = lambda repo, *g: subprocess.run(["git", "-C", str(repo), *g], capture_output=True, text=True, check=True).stdout.split()
out["commits"] = dict(rule=git(PAPERS, "log", "-1", "--format=%h", "--", "edit/RULE.md")[0], scripts=git(PAPERS, "log", "-1", "--format=%h", "--", "edit/experiments")[0], sessions=git(PAPERS, "log", "-1", "--format=%h", "--", "edit/results/E1/llm/AUDIT.md")[0], lab=git(MOVE, "log", "-1", "--format=%h")[0], frozen=git(MOVE, "log", "--reverse", "--format=%h")[0])
(HERE.parent / "data").mkdir(exist_ok=True); (HERE.parent / "data/evidence.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps({k: v for k, v in out.items() if k not in ("journal",)}, indent=None)[:7000])
