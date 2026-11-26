# Archived experiment scripts

These scripts are from early milestones and from explorations that did not lead to a result in
the paper. They are kept so that every number in `results/summaries/` can be made again. No
other script imports them.

Run one from the repository root, as before, with the new path:

```bash
source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t47_matcher_check.py
```

`docs/EXPERIMENTS.md` lists every script, archived or not, with its purpose and its result file.
To bring a script back, move it with `git mv scripts/archive/NAME.py scripts/NAME.py`.
