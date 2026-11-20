# Fire / keep / rebuild

Adapted from *Claude Code for Non-Programmers* ch. 29, "Practice B". An artifact earns its place by getting used. One that hasn't been used in 4–8 weeks is a candidate for retirement, rebuild, or a deliberate keep.

## The three questions (ask in order)

| # | Question | Yes → | No → |
|---|---|---|---|
| 1 | Used in the past 4–8 weeks? | **Keep.** It's earning its place. | next |
| 2 | Superseded by a newer artifact doing the same job better? | **Retire.** Archive with a one-line reason. | next |
| 3 | Is the need still real, but the implementation fits the work poorly now? | **Rebuild.** Write a new one for the current shape of the work; archive the old. | **Keep.** You'll need it again; leave it in place. |

"Keep" from question 3 is a deliberate keep. Record it, so the next inventory doesn't raise the same artifact again without new information.

## Things the transcript count misses (check before calling something unused)

- Skills that load **automatically** by description match still show up as Skill tool calls. Ones that only run inside **other tools** (opencode, Codex, Cursor, and so on) do not: their usage is not in Claude Code transcripts.
- Seasonal artifacts (a quarterly report skill, a yearly tax agent) look idle most of the year.
- Plugin and upstream skills are not yours to retire. Uninstall them instead.

## Archive locations

| Artifact | Archive to | Then |
|---|---|---|
| Skill synced from a source dir | a `retired/<name>/` folder beside the source skills dir (move the whole dir) | re-run the sync, then confirm it's gone from every target (`~/.claude/skills/`, plus `~/.agents/skills/`, `~/.config/opencode/skills/` or whatever else the sync writes to); remove any leftover copy by hand. |
| Claude-only skill / agent / command | `~/.claude/retired/<kind>/<name>` | nothing else |
| Project artifact | `<project>/.claude/retired/<kind>/<name>` | tell the user it's an uncommitted change in that repo |
| Hook | don't move a file. Remove the entry from `settings.json` and paste the removed JSON into `~/.claude/retired/hooks.md` | |

Each archive gets one line appended to `retired/README.md` in that folder: `YYYY-MM-DD: retired <name> (<kind>) — <reason>; superseded by <x>`.
