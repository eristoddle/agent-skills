# Module: lint

Best-practice checks on skills. The mechanical half is a script; the judgment half is a short read. Read-only until a fix is approved.

**Inputs:** all skills in the source dir (default: `$TUNEUP_SKILLS_SOURCE`, else `~/.claude/skills`), one skill, or another skills dir. **Read:** `references/skill-best-practices.md`.

## Steps

1. Run, bounded:
   ```bash
   python3 <skill-dir>/scripts/lint_skills.py --top 60
   ```
   (`--skill <name>` for one, `--root <dir>` for a project's `.claude/skills`.)
2. **Split findings** into the user's own skills vs. upstream/plugin skills. Upstream gets one summary line and is not fixed here.
3. For the user's skills, **group by code** and order: L7 (broken script refs) and L6 (undeclared partial build) first, since those mislead; then L3, L1, L2, L4, L5, L8.
4. **Judgment pass** on any skill touched this run or named by the user: the judgment checks in the reference file. One line per finding.
5. **Offer fixes.** Mechanical ones (a `## Contents` block, an alias instead of a pinned model) can be batched as one approval. Anything that changes behavior (a description rewrite, a split) is one approval each. Apply to the skill's source, then re-sync if skills are synced from it.
6. Re-run the script on the fixed skills to confirm they're clean.

## Done when

Findings reported; approved fixes applied and re-linted clean; counts (before → after) in the run log.
