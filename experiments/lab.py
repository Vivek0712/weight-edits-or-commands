"""One rollout, for all edit experiments. Imports move-lab and Quack read-only and changes nothing there.   (no command line)

rollout(policy, command, situation, seed, **change) is move-lab's own world.trial. Added here, in this process only:
  floor   any part of the robot except its two foot bodies touched the floor after the move began (the strict rule of E3)
  pose    the 10 head and body pose inputs the harness normally sends as zero (E1 arm d)
  noise   uniform sensor noise, sizes in NOISE         mass   factor on trunk mass and inertia
  grip    factor on every friction (move-lab's own)    delay  one fixed motor delay in substeps of 5 ms, instead of a random 3 to 6
A rollout whose physics or network blows up counts as a failed start that fell.
"""
import functools, hashlib, json, math, os, pathlib, sys
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path.home() / "c2microduck"
os.environ.setdefault("QUACK_REPO", str(ROOT / "quack-the-microduck"))
MOVE = ROOT / "move-lab/lab"
sys.path.insert(0, str(MOVE))
import numpy as np, onnxruntime                       # noqa: E402
import recipe, world                                   # noqa: E402

q, mujoco = world.q, world.mujoco
OUT = pathlib.Path(os.environ.get("EDIT_RESULTS") or HERE.parent / "results").expanduser().resolve()
SITUATIONS = ("low-bar", "sill", "shove")
# Half-widths of the uniform noise on the actor's inputs in the robot's public training configuration:
# github.com/pollen-robotics/microduck_rl at 5cb94ac, src/mjlab_microduck/tasks/microduck_velocity_env_cfg.py, lines 596 to 599.
NOISE = np.r_[np.full(3, .03), np.full(3, .01), np.full(15, .001), np.full(15, .25), np.zeros(29)]     # gyro rad/s, gravity, angles rad, speeds rad/s
FEET = ("ankle_left", "ankle_right")                   # the two bodies that hold the soles
KEEP = ("seed", "passed", "fell", "touched", "floor", "ahead", "aside", "seconds", "upright")
FILES = (MOVE / "world.py", MOVE / "recipe.py")


def verify():
    """Stop unless the physics files are the ones move-lab was scored with. Returns the hashes of everything a result depends on."""
    sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
    seen = {}
    for line in (MOVE / "quack.sha256").read_text().splitlines():
        want, name = line.split()
        if sha(world.QUACK / name) != want:
            raise SystemExit(f"{name} is not the physics file move-lab was scored with")
        seen[name] = want
    recipe.base_bytes("microduck-walk v7")             # checks its own hash
    return seen | {p.name: sha(p) for p in FILES} | {p.name: sha(p) for p in sorted(HERE.glob("*.py")) + [HERE / "center.json"] if p.exists()}


def pin(*scripts):
    """Results made by different code never mix: the first run writes the hashes to results/files.json, every later run must find the same ones."""
    seen, path = verify(), OUT / "files.json"
    want = {k: v for k, v in seen.items() if not (HERE / k).exists() or k in ("lab.py", "space.py", "center.json", *scripts)}
    old = json.loads(path.read_text()) if path.exists() else {}
    bad = [k for k, v in want.items() if old.get(k, v) != v]
    if bad: raise SystemExit(f"changed since the first results in {OUT}: {', '.join(bad)}. Undo the change, or move the results away and start again")
    if want.keys() - old.keys(): save(path, old | want)
    return seen


class Memory(bytes):
    """A policy file that never touches the disk."""
    def read_bytes(self): return self


mujoco.set_mju_user_warning(lambda m: None)            # no MUJOCO_LOG.TXT; Duck.step checks the warnings itself
_path, _session = q.Path, onnxruntime.InferenceSession
q.Path = lambda p: p if isinstance(p, Memory) else _path(p)


@functools.lru_cache(8)
def _cached(data):
    o = onnxruntime.SessionOptions(); o.intra_op_num_threads = o.inter_op_num_threads = 1; o.log_severity_level = 4      # as in Quack
    return _session(data, o, providers=["CPUExecutionProvider"])


onnxruntime.InferenceSession = lambda data, options=None, providers=None: _cached(data)     # the state is passed in and out, so sessions can be shared


class Seen:
    """A network that is shown changed inputs."""
    def __init__(self, net, change): self.net, self.change, self.mouth, self.owns_mouth = net, change, net.mouth, net.owns_mouth
    def __call__(self, o): return self.net(self.change(o.copy()))


class World(world.World):
    last = None

    def __init__(self, situation, seed, **change):
        super().__init__(situation, seed, **change)
        World.last, self.steps, self.floor = self, 0, False
        d, s = self.duck, self.s
        if s.get("mass"):
            b = d.model.body("trunk_base").id
            d.model.body_mass[b] *= s["mass"]; d.model.body_inertia[b] *= s["mass"]
            mujoco.mj_setConst(d.model, mujoco.MjData(d.model)); mujoco.mj_forward(d.model, d.data)
        if s.get("delay"):
            d.servos.random, d.servos.queue = Fixed(s["delay"]), [d.joints()] * (s["delay"] + 1)
        self.noise = np.random.default_rng([seed, 9]) if s.get("noise") else None
        self.ground = d.model.geom("floor").id
        feet = {d.model.body(n).id for n in FEET}
        self.sole = np.array([b in feet for b in d.model.geom_bodyid]); self.sole[self.ground] = True
        if self.things:
            self.sole[self.thing] = True               # the bar or sill itself is not part of the robot

    def step(self, net, twist, still):
        pose, rng = self.s.get("pose"), self.noise
        if pose is not None and not still:             # only the move gets the extra commands, not the standing before and after
            def ask(o): o[54:64] = pose; return o
            net = Seen(net, ask)
        if rng is not None:
            net = Seen(net, lambda o: o + rng.uniform(-1, 1, 65) * NOISE)
        super().step(net, twist, still)
        d = self.duck.data
        if any(d.warning[w].number for w in (mujoco.mjtWarning.mjWARN_BADQPOS, mujoco.mjtWarning.mjWARN_BADQVEL, mujoco.mjtWarning.mjWARN_BADQACC)):
            raise ValueError("the physics became unstable")
        self.steps += 1
        if self.steps > 75 and not self.floor and d.ncon:      # 75 steps of standing come first
            g = d.contact.geom[:d.ncon]; g = g[(g == self.ground).any(1)]
            self.floor = bool((~self.sole[g]).any())


class Fixed:
    """Stands in for the random generator that picks the motor delay."""
    def __init__(self, lag): self.lag = lag
    def integers(self, low, high): return self.lag


world.World = World


@functools.lru_cache(1)
def base(): return Memory(recipe.base_bytes("microduck-walk v7"))


def rollout(policy, command, situation, seed, **change):
    try:
        r = world.trial(policy, list(command), situation, int(seed), base(), **change)
    except ValueError as e:
        r = dict(seed=int(seed), passed=False, fell=True, touched=False, ahead=0., aside=0., seconds=0., upright=False, error=str(e)[:80])
    r["floor"] = World.last.floor
    return {k: r[k] for k in (*KEEP, "error") if k in r}


def summary(rows):
    """The five numbers of a try: what the search arms rank by and log, and all that the LLM is shown."""
    m = lambda k: round(float(np.median([r[k] for r in rows])), 4)
    return dict(passed=sum(r["passed"] for r in rows), fell=sum(r["fell"] for r in rows), touched=sum(r["touched"] for r in rows), ahead=m("ahead"), aside=m("aside"))


def rank(s): return s["passed"], s["ahead"]


def best(tries):
    """The returned policy of a run: most passes, then median forward distance, then the earliest."""
    return max(range(len(tries)), key=lambda i: (*rank(tries[i]), -i))


def table(rows):
    """Rows as columns, to keep the files small."""
    return {k: [int(r[k]) if isinstance(r[k], bool) else r[k] for r in rows] for k in KEEP} | {"errors": sum("error" in r for r in rows)}


def practice(*key):
    """10 practice starts for one try. Practice numbers are 2^41 and up, scoring numbers below 2^40, so they can never meet."""
    word = int.from_bytes(hashlib.sha256(json.dumps(["edit practice", *key]).encode()).digest()[:16], "big")
    return [int(x) for x in np.random.default_rng(word).integers(1 << 41, 1 << 42, 10)]


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    t = path.with_suffix(f".{os.getpid()}.tmp"); t.write_text(json.dumps(data, separators=(",", ":"))); t.replace(path)


def pool(work, jobs, n):
    """Run work(job) over all jobs on n processes and say how far it is."""
    import multiprocessing, time
    began, done = time.time(), 0
    if n == 1:
        it = map(work, jobs); p = None
    else:
        p = multiprocessing.get_context("spawn").Pool(n); it = p.imap_unordered(work, jobs)
    for note in it:
        done += 1; t = time.time() - began
        print(f"{done}/{len(jobs)} {t:.0f} s, about {t / done * (len(jobs) - done) / 60:.0f} min left: {note}", flush=True)
    if p:
        p.close(); p.join()
