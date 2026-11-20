# Module: tighten-rule

Take **one** rule that misfired (a hook, a guardrail line in a skill, a CLAUDE.md rule, an agent's rubric) and fix its condition. Writes only after approval.

**Inputs:** the misfire, from `logs` or `harden`, or named by the user. Needs one concrete instance: what fired, when, and why that was wrong (or what didn't fire).

## Steps

1. **Read the rule itself**, the exact lines only (`grep -n` then a bounded read).
2. **Diagnose in one sentence**, in the form: "it fires on X, but should only fire on X when Y." Name the missing precondition. If the rule is right and the input was strange, say so and stop. Not every misfire is a rule bug.
3. **Propose the smallest change** that adds the precondition, as a diff. Prefer narrowing the condition over adding a second rule that cancels the first.
4. **Check it against the instance**: walk the misfire through the new rule (it shouldn't fire) and one normal case (it still should). For a hook script, run it with a sample input if that's safe and read-only.
5. **Show the diff. Wait for approval.** Then apply it. Synced skills source → re-run the sync; `settings.json` → remind that hooks reload on the next session.

## Done when

The rule is changed (or explicitly left alone, with the reason), and the change plus the instance it fixes are in the run log.
