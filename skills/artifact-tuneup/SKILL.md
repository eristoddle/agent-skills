---
name: artifact-tuneup
description: |
  A tune-up utility for AI agent artifacts — CLAUDE.md files, skills, agents, slash commands, and hooks — in the spirit of an old PC optimizer: pick modules or run them all. Modules: inventory (what exists and when it last did anything), logs (hook and scheduled-job misfires), retire (fire / keep / rebuild, archive don't delete), tighten-rule, claude-md-prune, skill-drift (rules vs. recent output), lint (best-practice checks), harden (mine transcripts for recurring failures; formerly the standalone skill-hardener), and checklist (next run's to-do). Use when the user says "tune up", "artifact tuneup", "clean up my skills", "inventory my .claude", "what am I not using", "governance hour", "retire this agent", "audit my skills", "prune CLAUDE.md", "skill-hardener", "harden a skill", "learn from past sessions", "fix recurring mistakes", or "run the whole tune-up". Do NOT trigger for authoring a new skill (skill-creator / modular-skill-creator) or for a project's planning docs (living-plan).
---

# artifact-tuneup

Keeps a pile of agent artifacts honest. The shape is a weekly governance hour (inventory, logs, fire/keep/rebuild, tighten one rubric, audit one skill, write next week's checklist), adapted from the Sunday-night routine in *Claude Code for Non-Programmers* ch. 29, plus `skill-hardener`, which now lives here as the `harden` module. "skill-hardener" still routes here.

`<skill-dir>` below and in every workflow is the directory this skill was loaded from.

<essential_principles>

1. **Never auto-apply.** Every change to a skill, agent, hook, or CLAUDE.md is shown as a diff and approved first. Modules report; the user decides. This tool edits the things that steer every other session, so a quiet bad edit spreads everywhere.
2. **Archive, don't delete.** A retired artifact moves to a `retired/` folder with a one-line reason. It is reference for the next time a similar need shows up.
3. **One decision per module per run.** One retire call, one rule tightened, one skill audited. Small and every week beats big and never. `harden` keeps its own cap of 3.
4. **Edit the source, not a copy.** If the user's skills are synced into `~/.claude/skills/` (and other tools' skill dirs) from one source directory by a sync tool, a dotfiles repo, or symlinks, edit the source and re-run their sync; the copies get overwritten. Ask once where the source is if it isn't obvious, and see "Setup" below for telling the scripts about it.
5. **Bounded output.** Every script prints a capped summary and writes the full result to a file. Never dump a transcript, a full inventory, or a whole log into context.
6. **State lives in two places.** Run notes, the run log, and module outputs go in `~/.claude/tuneup/` (created on first run). The hardening ledger stays in this skill's directory (`<skill-dir>/hardening-log.jsonl`) because `report.py` reads it from there.

</essential_principles>

<intake>

Ask once, unless the request already names a module or says "run all":

> **Tune-up — what should run?**
> 1. **Run all** (the full tune-up, in order, one approval per change)
> 2. **Quick** — inventory + lint + checklist (read-only, ~5 min)
> 3. **Pick modules** — say which

Modules: `inventory` · `logs` · `retire` · `tighten-rule` · `claude-md-prune` · `skill-drift` · `lint` · `harden` · `checklist`

Also ask scope if it isn't obvious: global only (`~/.claude` plus the skills source dir, if there is one), or global plus the current project's `.claude/` and CLAUDE.md.

</intake>

<instructions>

## Routing

| Request | Read |
|---|---|
| Run all / quick / several modules | `workflows/full-tuneup.md` (it runs the others in order) |
| "what do I have", "what am I not using", inventory | `workflows/inventory.md` |
| hook / scheduled job misfiring, "read the logs" | `workflows/logs.md` |
| retire, fire/keep/rebuild, "is this agent still useful" | `workflows/retire.md` |
| a hook, rule, or guardrail that fires wrong | `workflows/tighten-rule.md` |
| CLAUDE.md is long, stale, or contradicts itself | `workflows/claude-md-prune.md` |
| a skill's rules no longer match what it produces | `workflows/skill-drift.md` |
| best-practice / structure check on skills | `workflows/lint.md` |
| skill-hardener, "harden", recurring failures in transcripts | `workflows/harden.md` |
| "what should I do next time", end of any run | `workflows/checklist.md` |

A single-module request reads only that module's file. Every module ends by appending one line to `~/.claude/tuneup/tuneup-log.md`; the format is in `workflows/checklist.md`.

## Setup

The scripts need only `python3` (3.9+, standard library) and read Claude Code transcripts from `~/.claude/projects`. If the user keeps skills in a source directory that gets synced or symlinked into `~/.claude/skills`, point the scripts at it once with `export TUNEUP_SKILLS_SOURCE=/path/to/skills` (several dirs: separate with `:`), or pass `--source DIR` to `inventory.py` and `--root DIR` to `lint_skills.py`. Without it, they scan `~/.claude/skills` and the project's `.claude/skills`.

## Scripts (read-only, stdlib-only, Python 3.9+)

- `scripts/inventory.py` — every artifact + last use from transcripts; flags unused, idle 6+ weeks, agents with no `model:` line, hooks calling a missing script. `--sessions NAME` lists transcripts where a skill/agent/command ran.
- `scripts/lint_skills.py` — mechanical best-practice checks (L1–L8).
- `scripts/report.py` — skill-first friction ranking from transcripts, ledger-aware.
- `scripts/mine_friction.py` — raw friction events for the harden diagnosis.

## Reference Materials

- `references/fire-keep-rebuild.md` — the three-question rubric and the archive procedure's paths.
- `references/skill-best-practices.md` — what each lint code means and why it matters, plus the judgment checks no script can do.
- `references/signatures.md` — friction signatures and their root-cause map (harden).
- `references/hardener-test-template.md` — regression test format for harden's guardrails.

</instructions>
