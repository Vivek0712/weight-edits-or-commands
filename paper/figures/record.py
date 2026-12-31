"""Records the frames of the picture strip: the unedited walk and the published edits from practice start 0, bar and sill spanning the whole way (../../experiments/spanning.py).
Writes ../data/strip.json. These rollouts are pictures only and enter no table.   QUACK_REPO=... ../../../.venv/bin/python -B -P record.py   (-P: numbers.py here must not hide the standard module)"""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "experiments"))
import spanning, lab, score, space          # noqa: E401, E402  spanning first: it widens the obstacles
KEEP = ("passed", "fell", "touched", "ahead", "aside", "seconds", "upright", "things", "fps", "frames")
out = {}
for s in ("low-bar", "sill", "shove"):
    r = score.published(s); out[s] = {}
    for who, policy, command in (("walk", lab.base(), [lab.world.BEST[s], 0, 0]), ("move", space.policy(r["edits"]), r["command"])):
        t = lab.world.trial(policy, list(command), s, 0, lab.base(), film=True); t["floor"] = lab.World.last.floor
        if t["things"]: assert t["things"][0]["half"][1] == spanning.HALF
        t["frames"] = [[round(v, 3) for v in f] for f in t["frames"]]; out[s][who] = {k: t[k] for k in (*KEEP, "floor")}; print(s, who, {k: v for k, v in out[s][who].items() if k != "frames"}, len(t["frames"]))
(HERE.parent / "data/strip.json").write_text(json.dumps(out, separators=(",", ":")) + "\n")
