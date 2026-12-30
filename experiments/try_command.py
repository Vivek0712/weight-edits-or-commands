"""RULE-2.md, arm (f): the only tool of an LLM session that may set the policy's commands and nothing else.
  python try_command.py open <situation> <run 0 to 4>                      hands out a session and prints its prompt
  python try_command.py <session-id> <situation> '{"forward": 0.2, ..., "why": "one line"}'
Same rules, feedback and limits as try_edit.py."""
import fcntl, json, math, pathlib, secrets, sys
import lab, prompt, seeds, space
from try_edit import TRIES, line

BOOK = lab.OUT / "E1/llm-command/sessions.json"
ZERO = dict.fromkeys(space.COMMAND, 0.) | dict(forward=.2)


CLOSED = lambda: False      # the runner of RULE-3.md closes its sessions once the scoring starts are drawn


def opened(): return json.loads(BOOK.read_text()) if BOOK.exists() else {}


def text(situation, session):
    s = lab.world.SITUATIONS[situation]; t = (lab.HERE / "PROMPT-command.md").read_text()
    for k, v in dict(TITLE=s["title"], TEXT=s["text"], PASSED=s["passed"], SECONDS=str(s["seconds"]), VARIES=prompt.VARIES[situation], EXAMPLE=json.dumps(ZERO | dict(why="the plain walk")),
                     COMMAND=f"{sys.executable} -B {pathlib.Path(__file__).resolve()} {session} {situation}").items(): t = t.replace("{" + k + "}", v)
    return t


def read(raw):
    try: x = json.loads(raw)
    except ValueError as e: raise SystemExit(f"refused, no try used: this is not JSON ({e})")
    if not isinstance(x, dict) or set(x) != {*space.COMMAND, "why"}: raise SystemExit("refused, no try used: give exactly these fields: " + ", ".join(space.COMMAND) + ", why")
    why = x.pop("why")
    if not isinstance(why, str) or not 0 < len(why) <= 300 or "\n" in why: raise SystemExit("refused, no try used: why is one line of 1 to 300 characters")
    for k, (low, high) in space.COMMAND.items():
        if type(x[k]) not in (int, float) or not math.isfinite(x[k]) or not low <= x[k] <= high: raise SystemExit(f"refused, no try used: {k} must be a number from {low} to {high}")
    return {k: float(x[k]) for k in space.COMMAND}, why


def main():
    if len(sys.argv) != 4: raise SystemExit(__doc__)
    if sys.argv[1] == "open":
        situation, run = sys.argv[2], int(sys.argv[3]); assert situation in lab.SITUATIONS and run in range(5); BOOK.parent.mkdir(parents=True, exist_ok=True); known = opened()
        if any((k["situation"], k["run"]) == (situation, run) for k in known.values()): raise SystemExit("this session was handed out already")
        session = secrets.token_hex(4); lab.save(BOOK, known | {session: dict(situation=situation, run=run)}); print(text(situation, session)); return
    session, situation, raw = sys.argv[1:]; known = opened()
    if session not in known or known[session]["situation"] != situation: raise SystemExit("refused: unknown session or wrong situation")
    run = known[session]["run"]; x, why = read(raw)
    with (BOOK.parent / f"f-{situation}-{run}.jsonl").open("a+") as log:
        fcntl.flock(log, fcntl.LOCK_EX); log.seek(0); tries = [json.loads(t) for t in log.read().splitlines()]
        if len(tries) >= TRIES or CLOSED() or (lab.OUT / f"E1/score/f-{situation}-{run}.json").exists(): raise SystemExit("refused: the 60 tries are used up or the session is closed")
        rows = space.run_command(x, situation, lab.practice("f", situation, session, len(tries))); s = lab.summary(rows)
        tries.append(dict(x=list(x.values()), why=why, **s, starts=lab.table(rows))); log.write(json.dumps(tries[-1], separators=(",", ":")) + "\n"); log.flush()
    b = lab.best(tries); print(f"try {len(tries)}: {line(s, situation)}\ntries left: {TRIES - len(tries)}\nbest so far: try {b + 1}, {line(tries[b], situation)}")


if __name__ == "__main__": main()
