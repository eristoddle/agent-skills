# Skill best practices — what lint checks and why

Source: Anthropic's skill authoring best practices (<https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices>) plus lessons from auditing a large personal skill collection.

## Mechanical checks (`scripts/lint_skills.py`)

| Code | Check | Why it matters |
|---|---|---|
| L1 | SKILL.md over 500 lines | Loaded whole at every invocation. Split into workflows. |
| L2 | workflow/reference over 100 lines, no `## Contents` | A partial read (`head -100`) silently loses the tail; a contents block shows the whole scope. |
| L3 | reference not named in SKILL.md | Reachable only through a workflow means two levels deep, which is how references get previewed, not read. |
| L4 | pinned dated model ID | Goes stale silently. Use an alias (`sonnet`, `haiku`) unless there's a stated reason. |
| L5 | description missing or <20 words | The description is the only thing that decides triggering. Short ones undertrigger. |
| L6 | body says partial/stub, description doesn't | The user scans descriptions and assumes a skill is complete. A partial build must say so in `description:`. |
| L7 | SKILL.md references a script that doesn't exist | Fails at the worst moment, mid-run. |
| L8 | frontmatter `name` ≠ directory | Breaks discovery in some tools. |

Upstream and plugin skills (skill-creator, anything installed from a plugin or someone else's repo) will show findings too. They are not the user's to fix. Report them in one line and move on.

## Judgment checks (no script; do these by reading)

- **Install line beside every script call**, so a fresh machine works on day one.
- **Degrees of freedom match the task.** Fragile steps (a write gate, a path resolver) are spelled out exactly; judgment steps are described, not scripted.
- **A human-gate skill must not run in a subagent.** If its contract is "pause and ask," it belongs in the primary agent only.
- **opencode `permission.skill`**: a `"*": "deny"` catch-all hides every later skill from the model with no error. Deny specific skills only.
- **No hardcoded user paths** in skills that run in more than one environment.
- **Per-model pass** on heavy-use skills: run the same task on Haiku, Sonnet, Opus. If Haiku skips a step, make it clearer or make it a script. If Opus does worse with the skill than without it, cut instructions.
