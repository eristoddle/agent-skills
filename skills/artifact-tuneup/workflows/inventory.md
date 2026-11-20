# Module: inventory

"List every CLAUDE.md, command, agent, skill, hook. For each one, tell me when it last did something useful." Read-only. Floor of every tune-up; other modules use its output.

**Inputs:** scope (global, or global + a project path). Window in days (default 90). **Output:** a short summary in chat + `~/.claude/tuneup/inventory-<date>.json`.

## Steps

1. Run, bounded:
   ```bash
   mkdir -p ~/.claude/tuneup
   python3 <skill-dir>/scripts/inventory.py \
     --days 90 --top 40 --json ~/.claude/tuneup/inventory-$(date +%F).json \
     [--project <path>] [--source <skills-source-dir>]
   ```
2. Read the printed table. Do not read the JSON whole; query it with `python3 -c` if you need a slice (e.g. every skill with `uses == 0`).
3. Summarize for the user in under 15 lines:
   - counts per kind;
   - **⚠ flags first**: broken hooks (missing script), agents with no `model:` line, then unused and idle-6+-weeks artifacts;
   - the **one** artifact most worth a look (longest idle that isn't upstream or seasonal), as the candidate for `retire`.
4. Say what the count can't see (see `references/fire-keep-rebuild.md`, "Things the transcript count misses"): usage in other tools, seasonal artifacts, plugin skills.

## Done when

Summary given, JSON path named, one candidate named. Append to the run log (format in `workflows/checklist.md`): `inventory — N artifacts, M flagged, candidate: <name>`.
