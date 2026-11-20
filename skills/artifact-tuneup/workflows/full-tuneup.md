# Workflow: full tune-up (run all, quick, or a picked set)

Runs the modules in a fixed order, each from its own workflow file. Read-only modules run straight through; every change still gets its own approval. The order is: look first, decide second, change last.

**Inputs:** the mode from intake (all / quick / list of modules) and the scope.

## Order

| # | Module | In "all" | In "quick" | Changes files? |
|---|---|---|---|---|
| 0 | read last run's `Next time` (see `workflows/checklist.md` step 1) | ✓ | ✓ | no |
| 1 | `inventory` | ✓ | ✓ | no |
| 2 | `logs` | ✓ | | no |
| 3 | `lint` | ✓ | ✓ (report only) | on approval |
| 4 | `retire` | ✓ | | on approval |
| 5 | `claude-md-prune` | ✓ | | on approval |
| 6 | `skill-drift` | ✓ | | on approval |
| 7 | `harden` | ✓ | | on approval |
| 8 | `tighten-rule` | ✓ (only if 2 or 7 named a misfire) | | on approval |
| 9 | `checklist` | ✓ | ✓ | writes the log |

A picked set runs in this same order, plus `checklist` at the end.

## Steps

1. `mkdir -p ~/.claude/tuneup` and open the run's section in `tuneup-log.md` (header line only).
2. Step 0, then each module in order: **read that module's workflow file at the moment you reach it**, not all up front, and follow it. Carry forward only what the next module needs (the inventory JSON path, a candidate name, a misfire). Not the module's raw output.
3. **Context budget.** Each module's report to the user stays under ~15 lines. If the session is getting heavy by module 5, say so and offer to finish the rest in a fresh session. The run log is what makes that resumable: the next session reads it and starts at the first module without a log line.
4. Between modules that change files, **don't batch approvals across modules.** One module's changes are approved and applied before the next module starts.
5. After the last change, if anything in a synced skills source changed, run the user's sync once (see SKILL.md principle 4). Don't commit on the user's behalf.
6. Finish with `checklist`. End with a 5-line summary: what ran, what changed, what's next.

## Done when

Every selected module has its line in the run log, the `Next time` block is written, and the skills source is re-synced if anything there changed.
