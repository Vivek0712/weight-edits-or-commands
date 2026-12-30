"""Clean copies of the LLM sessions and a check that each used its one tool only.   python transcripts.py <folder of session logs> <llm or llm-command>"""
import glob, json, pathlib, re, sys
import lab
src, name = sys.argv[1:]; out = lab.OUT / "E1" / name / "transcripts"; out.mkdir(parents=True, exist_ok=True); home = str(pathlib.Path.home())
for f in sorted(glob.glob(src + "/agent-*.jsonl")):
    rows, who, tries, odd, at = [], None, 0, [], []
    for l in open(f):
        d = json.loads(l); m = d.get("message") or {}; c = m.get("content")
        if d.get("type") not in ("user", "assistant"): continue
        for b in [dict(type="text", text=c)] if isinstance(c, str) else c or []:
            if b.get("type") == "text": rows.append(dict(role=m["role"], text=b["text"]))
            elif b.get("type") == "tool_use":
                q = b["input"].get("command") or json.dumps(b["input"]); rows.append(dict(role="call", message=m.get("id"), text=q)); k = re.match(r"cat .*/prompts/(.+)\.txt\s*$", q)
                if k: who = k.group(1)
                elif re.search(r"(try_(edit|command)|spanning)\.py", q) and not re.search(r"&&|;\s|\|", q.split("'{")[0]): tries += 1; at.append(m.get("id"))
                elif b["name"] != "SubagentHandback": odd.append(q[:120])
            elif b.get("type") == "tool_result": r = b.get("content"); rows.append(dict(role="result", text=r if isinstance(r, str) else " ".join(x.get("text", "") for x in r or [])))
    (out / f"{who}.jsonl").write_text("\n".join(json.dumps(r).replace(home + "/c2microduck/papers", "PAPERS").replace(home, "HOME") for r in rows) + "\n"); print(who, "tries", tries, "sent in parallel", len(at) - len(set(at)), "anything else", odd)
