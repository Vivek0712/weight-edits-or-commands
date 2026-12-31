# Reproduce

## Set up

The scripts expect the two other repositories in `~/c2microduck`. They check the physics files and the policy by hash and stop if one differs.

```sh
mkdir -p ~/c2microduck && cd ~/c2microduck
git clone https://github.com/cagataycali/quack-the-microduck && git -C quack-the-microduck checkout 583ab98
git clone https://github.com/Vivek0712/microduck-move-lab move-lab && git -C move-lab checkout a020b58
git clone https://github.com/Vivek0712/weight-edits-or-commands
cd weight-edits-or-commands
python3.12 -m venv .venv
.venv/bin/pip install -r experiments/requirements.txt
```

## Recompute the tables from the stored results

This scores nothing.

```sh
cd experiments
../.venv/bin/python -B analyse.py          # first plan, narrow bar and sill, and the shove
../.venv/bin/python -B follow_up.py show   # second plan
../.venv/bin/python -B spanning.py show    # third plan, repaired bar and sill
../.venv/bin/python -B decide.py           # the four statements
```

`git status` should then show no change.

`paper/build.sh` writes the numbers, the figures and `paper/main.pdf` from the stored results. It needs [uv](https://docs.astral.sh/uv) and [Tectonic](https://tectonic-typesetting.github.io).

## Run it again

Set `EDIT_RESULTS` to an empty folder first, so that the stored results stay as they are. Finished runs are skipped.

| Step | Command in `experiments/` |
|---|---|
| Check the edits | `python -B check.py` |
| Check the repaired obstacles | `python -B spanning.py check` (reads the stored first runs) |
| Searches, repaired bar and sill | `python -B spanning.py search <processes>` |
| Searches, first tasks and shove | `python -B search.py <processes>` |
| Open an LLM session | `python -B spanning.py open <edit or command> <situation> <run>`; `prompt.py` for the first tasks |
| Draw unseen starts | `python -B spanning.py seeds`; `seeds.py <part>` for the first tasks |
| Score | `python -B spanning.py score <processes>`; `score.py <part>` for the first tasks |

The 160 searches on the repaired tasks took a little over two hours with 96 processes on a rented machine. LLM sessions do not repeat exactly. Searches with the same seeds can differ between machines, because small differences in floating-point results grow over a rollout.

LLM sessions ran on a laptop with an M4 Pro chip. Most searches ran on rented Linux x86 machines. For the repaired tasks, scoring ran there too; for the first tasks and the shove, it ran on the laptop.

## Commits

This history was filtered from a private working repository that also holds another study. The paper was added at the end, without its draft versions. Order, dates and messages are kept; hashes are new. The seed files name the original commits:

| In the seed files | Here |
|---|---|
| `cb2acda` | `eed6d06` |
| `e49286c` | `511a5c5` |

The session prompts and logs show folder names of the author's machine. In the logs they are shortened to `PAPERS` and `HOME`.
