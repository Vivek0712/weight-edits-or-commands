# Audit of the 15 LLM sessions

Written on 30 December 2026, after all sessions ended and before any scoring start was drawn.

- Model: claude-opus-5-6 in every message. Sessions were run as separate agents with no shared conversation.
- Commands: each session made one `cat` of its prompt and then only calls of `try_edit.py`. Two sessions (sill-1, sill-4) also ran the empty command `true` once. No session read another file, searched or wrote a program.
- One call at a time: 12 sessions sent one extra call in parallel. **low-bar-4 sent 34 of its 60 tries in parallel batches.** The prompt forbids this. It gives less feedback per try, not more starts or tries.
- Tries used: low-bar 29, 12, 42, 39, 60; sill 36, 57, 51, 55, 36; shove 40, 44, 53, 28, 8.
- Limit of this audit: the sessions ran inside a coding assistant with its own system text, which the logs do not contain. Sessions were told to ignore project notes. No text that names or describes the published edits appears in what the logs show the sessions receiving.

**Treatment, fixed now:** all 15 sessions count in the main analysis. The low-bar contrast is also printed without low-bar-4.
