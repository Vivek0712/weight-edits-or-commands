"""RULE-3.md: the bar and the sill span the whole way. Runs the unchanged programs of RULE.md and RULE-2.md on the repaired tasks; everything goes to results-spanning/.
  python spanning.py check                              the repair, on practice starts
  python spanning.py search [processes]                 arms b to e
  python spanning.py open <edit or command> <situation> <run>       hands out an LLM session and prints its prompt
  python spanning.py edit | command <session> <situation> '<json>'  the one tool of a session
  python spanning.py seeds                              the unseen starts, once, after every run has ended
  python spanning.py score [processes]                  E1, then E2 and E3
  python spanning.py show                               the tables of analyse.py and follow_up.py for the repaired tasks; decide.py takes the decisions
"""
import os, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
os.environ.setdefault("EDIT_RESULTS", str(HERE.parent / "results-spanning"))
import json, secrets, subprocess                        # noqa: E402
import numpy as np                                      # noqa: E402
import lab                                              # noqa: E402

HALF = 5.
lab.SITUATIONS = ("low-bar", "sill")
for s in lab.SITUATIONS:
    if "spans" not in lab.world.SITUATIONS[s]["text"]: lab.world.SITUATIONS[s]["text"] += " It spans the whole width, so there is no way around it."
first = lab.World.__init__


def repaired(self, situation, seed, **change):
    first(self, situation, seed, **change)
    if self.things:
        m, t = self.duck.model, self.thing; m.geom_size[t][1] = HALF; m.geom_rbound[t] = np.linalg.norm(m.geom_size[t]); m.geom_aabb[t][3:] = m.geom_size[t]
        m.opt.disableflags |= int(lab.mujoco.mjtDisableBit.mjDSBL_MIDPHASE)       # its lookup tree is built when the model is compiled and would keep the old width; without it every pair is tested, with the same contacts
        self.things[0]["half"][1] = HALF
        lab.mujoco.mj_forward(m, self.duck.data)


lab.World.__init__ = repaired
import follow_up, prompt, score, search, seeds, space, try_command, try_edit      # noqa: E402
STARTS = seeds.file("E1"); try_command.CLOSED = STARTS.exists
ARMS = "abcdef"


def contact_far_out():
    """The robot set down on the obstacle 1.5 m to the side: does the physics engine see it there?"""
    for s in lab.SITUATIONS:
        w = lab.World(s, 1); d = w.duck; d.data.qpos[0], d.data.qpos[1], d.data.qpos[2] = w.things[0]["at"][0], 1.5, .12 if s == "sill" else .15; lab.mujoco.mj_forward(d.model, d.data)
        assert any(w.thing in g for g in d.data.contact.geom[:d.data.ncon]), s
    print("obstacles are solid 1.5 m to the side")


def check():
    contact_far_out()
    old = HERE.parent / "results/E1"
    for s in lab.SITUATIONS:
        w = lab.World(s, 1); assert w.duck.model.geom_size[w.thing][1] == HALF
        for name, folder in (("narrow", None), ("spanning", None)):
            lab.World.__init__ = first if name == "narrow" else repaired; got = {}
            for arm in "ad":
                rows = []
                for r in range(3):
                    if arm == "a": t = [json.loads(v) for v in (old / f"llm/a-{s}-{r}.jsonl").read_text().splitlines()]; x = dict(zip(space.NAMES, t[lab.best(t)]["x"])); rows += space.run_edit(x, True, s, range(5))
                    else: d = json.loads((old / f"search/d-{s}-{r}.json").read_text()); x = dict(zip(d["names"], d["tries"][lab.best(d["tries"])]["x"])); rows += space.run_command(x, s, range(5))
                got[arm] = f"{sum(v['passed'] for v in rows)}/{len(rows)}, touched {sum(v['touched'] for v in rows)}"
            print(s, name, "old LLM edits:", got["a"], "| old command search:", got["d"], flush=True)


def hand_out(kind, situation, run):
    module = prompt if kind == "edit" else try_command; book = lab.OUT / ("E1/llm/sessions.json" if kind == "edit" else "E1/llm-command/sessions.json"); book.parent.mkdir(parents=True, exist_ok=True); known = json.loads(book.read_text()) if book.exists() else {}
    assert situation in lab.SITUATIONS and run in range(5)
    if any((k["situation"], k["run"]) == (situation, run) for k in known.values()): raise SystemExit("this session was handed out already")
    session = secrets.token_hex(4); lab.save(book, known | {session: dict(situation=situation, run=run)}); script = "try_edit.py" if kind == "edit" else "try_command.py"
    t = module.text(situation, session); assert t.count(script) == 1; print(t.replace(script, f"spanning.py {kind}"))


def runs():
    for s in lab.SITUATIONS:
        yield from ((lab.OUT / f"E1/search/{a}-{s}-{r}.json") for a in "bcde" for r in range(20)); yield from ((lab.OUT / f"E1/{f}-{s}-{r}.jsonl") for f in ("llm/a", "llm-command/f") for r in range(5))


def draw():
    if STARTS.exists(): raise SystemExit("drawn already")
    if left := [str(f) for f in runs() if not f.exists() or not f.stat().st_size]: raise SystemExit(f"{len(left)} runs are missing, for example {left[0]}")
    git = lambda *a: subprocess.run(["git", "-C", str(HERE), *a], capture_output=True, text=True, check=True).stdout.strip()
    if git("status", "--porcelain", "--", "../RULE-3.md", "../results-spanning", "."): raise SystemExit("commit the rule, the scripts and the runs first")
    for part, n in seeds.SIZE.items():
        word = int.from_bytes(os.urandom(16), "big"); lab.save(seeds.file(part), dict(entropy=str(word), commit=git("rev-parse", "HEAD"), starts={s: [int(x) for x in np.random.default_rng([word, *f"{part} {s}".encode()]).integers(1 << 20, 1 << 40, n)] for s in lab.SITUATIONS})); print(part, "drawn")


def score_all(n):
    todo = lambda part: [j for j in score.jobs(part, 0, 20) if not (lab.OUT / f"{j[0]}.json").exists()]
    lab.pool(score.one, todo("e1") + todo("e1a"), n); follow_up.score(n); lab.pool(score.one, todo("e2") + todo("e3") + todo("e3m"), n)


def show():
    import analyse
    analyse.e1(), analyse.e2(), analyse.e3(); lab.save(lab.OUT / "tables.json", analyse.OUT); print("\nCommands and weights, repaired tasks only. The decisions are in decide.py."); follow_up.show()


if __name__ == "__main__":
    what, rest = sys.argv[1], sys.argv[2:]; n = int(rest[0]) if rest and rest[0].isdigit() else 8
    if what == "check": check()
    elif what == "search": lab.pool(search.one, [(a, s, r, search.TRIES) for r in range(20) for a in "bcde" for s in lab.SITUATIONS if not (lab.OUT / f"E1/search/{a}-{s}-{r}.json").exists()], n)
    elif what == "open": hand_out(rest[0], rest[1], int(rest[2]))
    elif what in ("edit", "command"): sys.argv = [what, *rest]; (try_edit if what == "edit" else try_command).main()
    elif what == "seeds": draw()
    elif what == "score": score_all(n)
    elif what == "show": show()
    else: raise SystemExit(__doc__)
