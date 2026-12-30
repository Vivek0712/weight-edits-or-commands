"""Draws the scoring starts of one part from os.urandom, once, after the rule and the scripts are committed.   ../../.venv/bin/python -B seeds.py <E1, E2 or E3>
The starts of E1 can be drawn only when all practice is over: 80 search runs and 5 LLM sessions per situation. Drawing them closes the sessions."""
import json, os, subprocess, sys
import numpy as np
import lab

SIZE = dict(E1=200, E2=500, E3=300)


def file(part): return lab.OUT / f"seeds-{part}.json"


def load(part, situation, smoke=0):
    if smoke:
        if not os.environ.get("EDIT_RESULTS"): raise SystemExit("set EDIT_RESULTS to a scratch folder for a smoke run")
        return list(range(smoke))                               # practice starts
    if not file(part).exists(): raise SystemExit(f"no scoring starts yet: commit, then run seeds.py {part}")
    return json.loads(file(part).read_text())["starts"][situation]


def unfinished():
    """Practice runs of E1 that are not there yet."""
    runs = [f"search/{arm}-{s}-{r}.json" for arm in "bcde" for s in lab.SITUATIONS for r in range(20)] + [f"llm/a-{s}-{r}.jsonl" for s in lab.SITUATIONS for r in range(5)]
    return [r for r in runs if not (f := lab.OUT / "E1" / r).exists() or not f.stat().st_size]


if __name__ == "__main__":
    git = lambda *a: subprocess.run(["git", "-C", str(lab.HERE), *a], capture_output=True, text=True, check=True).stdout.strip()
    part = sys.argv[1] if len(sys.argv) == 2 else ""
    if part not in SIZE: raise SystemExit("usage: seeds.py E1, E2 or E3")
    if file(part).exists(): raise SystemExit("these scoring starts are drawn already")
    if git("status", "--porcelain", "--", "../RULE.md", "."): raise SystemExit("commit the rule and the scripts first")
    if part == "E1" and (left := unfinished()): raise SystemExit(f"{len(left)} practice runs are missing, for example {left[0]}")
    files, word = lab.pin("score.py"), int.from_bytes(os.urandom(16), "big")
    draw = lambda s: [int(x) for x in np.random.default_rng([word, *f"{part} {s}".encode()]).integers(1 << 20, 1 << 40, SIZE[part])]
    lab.save(file(part), dict(entropy=str(word), commit=git("rev-parse", "HEAD"), files=files, starts={s: draw(s) for s in lab.SITUATIONS}))
    print(part, "drawn at commit", git("rev-parse", "--short", "HEAD"))
