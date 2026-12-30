"""E1, arm (a): the only tool of an LLM session. One call is one try on 10 new practice starts.
  python try_edit.py <session-id> <situation> '{"pose_hip_roll": 0, ..., "forward": 0.2, "why": "one line"}'
prompt.py hands out the session ids. A call with a mistake in it is refused with a reason and costs no try. After 60 tries, or once the scoring starts of E1 are drawn, every call is refused."""
import fcntl, json, math, sys
import lab, seeds, space

TRIES = 60


def line(s, situation):
    touch = "" if situation == "shove" else f", touched the {'bar' if situation == 'low-bar' else 'sill'} {s['touched']}"
    return f"passed {s['passed']} of 10, fell {s['fell']}{touch}, median distance forward {s['ahead']} m, median distance to the left {s['aside']} m"


def read(text):
    try: x = json.loads(text)
    except ValueError as e: raise SystemExit(f"refused, no try used: this is not JSON ({e})")
    if not isinstance(x, dict) or set(x) != {*space.NAMES, "why"}: raise SystemExit("refused, no try used: give exactly these fields: " + ", ".join(space.NAMES) + ", why")
    why = x.pop("why")
    if not isinstance(why, str) or not 0 < len(why) <= 300 or "\n" in why: raise SystemExit("refused, no try used: why is one line of 1 to 300 characters")
    for k, (low, high) in space.RANGE.items():
        if type(x[k]) not in (int, float) or not math.isfinite(x[k]) or not low <= x[k] <= high: raise SystemExit(f"refused, no try used: {k} must be a number from {low} to {high}")
    return {k: float(x[k]) for k in space.NAMES}, why


def main():
    if len(sys.argv) != 4: raise SystemExit("usage: python try_edit.py <session-id> <situation> '<json with the 11 numbers and why>'")
    session, situation, text = sys.argv[1:]
    book = lab.OUT / "E1/llm/sessions.json"; known = json.loads(book.read_text()) if book.exists() else {}
    if session not in known or known[session]["situation"] != situation: raise SystemExit("refused: unknown session or wrong situation")
    run = known[session]["run"]; x, why = read(text); lab.pin("try_edit.py")
    with (book.parent / f"a-{situation}-{run}.jsonl").open("a+") as log:
        fcntl.flock(log, fcntl.LOCK_EX); log.seek(0)             # two calls at once wait for each other
        tries = [json.loads(t) for t in log.read().splitlines()]
        if len(tries) >= TRIES or seeds.file("E1").exists() or (lab.OUT / f"E1/score/a-{situation}-{run}.json").exists(): raise SystemExit("refused: the 60 tries are used up or the session is closed")
        rows = space.run_edit(x, True, situation, lab.practice("a", situation, session, len(tries))); s = lab.summary(rows)
        tries.append(dict(x=list(x.values()), why=why, **s, starts=lab.table(rows)))
        log.write(json.dumps(tries[-1], separators=(",", ":")) + "\n"); log.flush()
    b = lab.best(tries)
    print(f"try {len(tries)}: {line(s, situation)}\ntries left: {TRIES - len(tries)}\nbest so far: try {b + 1}, {line(tries[b], situation)}")


if __name__ == "__main__":
    main()
