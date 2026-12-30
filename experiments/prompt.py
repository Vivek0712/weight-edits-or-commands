"""E1, arm (a): opens an LLM session and prints its prompt (PROMPT-llm.md filled in).   ../../.venv/bin/python -B prompt.py <situation> <run 0 to 4>
Each session id is random and can be handed out once. The log of the session is results/E1/llm/a-<situation>-<run>.jsonl."""
import fcntl, hashlib, json, secrets, sys
import lab

VARIES = {"low-bar": " and in the place of the bar", "sill": " and in the place of the sill", "shove": " and in the moment and side of the shove"}


def text(situation, session):
    s = lab.world.SITUATIONS[situation]; t = (lab.HERE / "PROMPT-llm.md").read_text()
    for k, v in dict(TITLE=s["title"], TEXT=s["text"], PASSED=s["passed"], SECONDS=str(s["seconds"]), VARIES=VARIES[situation],
                     COMMAND=f"{sys.executable} -B {lab.HERE / 'try_edit.py'} {session} {situation}").items(): t = t.replace("{" + k + "}", v)
    return t


if __name__ == "__main__":
    situation, run = sys.argv[1], int(sys.argv[2])
    if situation not in lab.SITUATIONS or run not in range(5): raise SystemExit("situations: " + ", ".join(lab.SITUATIONS) + "; runs 0 to 4")
    book = lab.OUT / "E1/llm/sessions.json"; book.parent.mkdir(parents=True, exist_ok=True)
    lock = (book.parent / "sessions.lock").open("w"); fcntl.flock(lock, fcntl.LOCK_EX)      # two calls at once wait for each other
    known = json.loads(book.read_text()) if book.exists() else {}
    if any((k["situation"], k["run"]) == (situation, run) for k in known.values()): raise SystemExit("this session was handed out already")
    session = secrets.token_hex(4); t = text(situation, session)
    lab.save(book, known | {session: dict(situation=situation, run=run, files=lab.pin("try_edit.py"), template=hashlib.sha256((lab.HERE / "PROMPT-llm.md").read_bytes()).hexdigest())})
    print(t)
