# Module: checklist (and the run log)

Close the run by writing what the next one should look at first. It is also the run log format every module appends to.

**Output:** `~/.claude/tuneup/tuneup-log.md` (append-only, newest run at the bottom).

## The run log format

Each run is one section. Modules append their one line as they finish; this module writes the `Next time` block at the end.

```markdown
## 2026-11-19 — run all (global + ~/code/my-project)
- inventory — 54 artifacts, 9 flagged, candidate: quarterly-report
- lint — 59 findings (22 clean); fixed 2 (missing Contents blocks)
- retire — deliberate keep: quarterly-report — seasonal, used at quarter end
- harden — 6 clusters, 3 confirmed, 1 guardrail applied (blog-writer)
- skill-drift — audited note-taker: no drift
### Next time
- [ ] retire candidate: old-summarizer (unused 90d, overlaps summarize)
- [ ] tighten-rule: Stop hook fired twice on the same session
- [ ] skill-drift: blog-writer (most used, never audited)
```

## Steps

1. Read the **previous** run's `Next time` block (`grep -n '^## ' ~/.claude/tuneup/tuneup-log.md | tail -2`, then read from that line). Anything unchecked that this run didn't address carries forward.
2. Collect this run's leftovers: candidates not acted on, findings deferred, rebuilds queued, the next skill due for a drift audit.
3. Write the `Next time` block, 3–6 items, each one a concrete module + target.
4. Tell the user the log path, and **the one item that matters most next time**.

## Done when

The run's section is complete in the log, and the next-time list exists even if it says "nothing carried — run inventory."
