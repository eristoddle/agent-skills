# Module: skill-drift

Audit **one** skill against what it actually produced lately. Do its rules still match the output that's being accepted and shipped? Think of it as a QA regression suite: check the sessions where a skill ran against the skill's own rules. Writes only after approval.

**Inputs:** one skill. Default: the most-used skill in the inventory window that hasn't been drift-audited in the run log for 4+ weeks.

## Steps

1. **Pull the rules.** Read the skill's checkable rules: bans, required steps, format requirements, gates. List them (5–12) as one line each.
2. **Pull 3 recent instances**:
   - `inventory.py --sessions <skill> --top 3` for transcripts where it ran;
   - and/or the artifacts it produced (files written in those sessions, e.g. drafts, notes). Read the **artifacts** where possible. For transcripts, grep the relevant slice; never read one whole.
3. **Score** as a table: instance × rule → followed / broken / broken deliberately. "Broken deliberately" means the user accepted or kept the break, or the user did it themselves.
4. **Read the pattern**, not single misses:
   - a rule broken the same way in 2–3 instances that the user kept → **the rule is out of date**; propose updating the rule;
   - a rule broken and then corrected by the user → **the skill isn't enforcing it**; hand that to `harden` (it needs a guardrail, not a rule change);
   - a required step skipped silently → make it clearer, or make it a script.
5. **Propose one change** with its evidence (which instances). Show the diff. Wait.

## Done when

One skill scored, one change proposed (or "no drift" stated), and the audit date logged so the next run picks a different skill.
