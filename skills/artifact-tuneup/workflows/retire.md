# Module: retire (fire / keep / rebuild)

Make **one** fire/keep/rebuild decision and, if it's a retire, archive the artifact. Writes files only after approval.

**Inputs:** a candidate, from `inventory` or named by the user. If neither, run `workflows/inventory.md` step 1 first and take its candidate. **Read:** `references/fire-keep-rebuild.md` (rubric + archive paths).

## Steps

1. **Gather evidence on the one candidate**, bounded:
   - its description and size (`head -20`, `wc -l`);
   - last uses: `inventory.py --sessions <name> --top 5`;
   - anything that overlaps it: grep other skills'/agents' descriptions for its key nouns.
2. **Walk the three questions** in order and write the reasoning in 3–5 lines, ending in `Recommendation: keep | retire | rebuild`. If the inventory can't see its real usage (other tools, seasonal), say so and lean toward keep.
3. **Ask.** "Retire it now?" (or "Rebuild?"). Wait.
4. **On retire:** follow the archive table for its kind exactly. Show the move command first. Then append the one-line reason to that `retired/README.md`. For a skill synced from a source dir, re-run the sync and verify it's gone from every target (`ls -d` each; remove leftovers).
5. **On rebuild:** don't rebuild here. Write the need into the run's checklist as a skill-creator / modular-skill-creator task, and archive the old one only once the new one exists.
6. **On keep:** record "deliberate keep: <name> — <why>" in the run log so the next inventory doesn't raise it again without new evidence.

## Done when

One decision made, recorded in the run log, and (if retired) verified absent from every target.
