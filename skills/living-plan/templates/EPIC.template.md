<!-- EPICS option (living-plan). Two parts:
     (1) the note below goes into the task doc's header, after the existing contract note;
     (2) the Epic queue table and the ACTIVE EPIC block replace the template's "NEXT ACTIVE TASK" block. The section
     shape inside it (Goal … Report back) is unchanged; an epic adds Stage, Exit criteria and
     an Upcoming epics list. -->

> **Epics.** Pieces are grouped into **epics**: a batch of pieces with exit criteria, tested
> as a whole at the end. Each epic moves through the stages in
> [docs/runbooks/epic-lifecycle.md](docs/runbooks/epic-lifecycle.md):
> plan → build → review → qa → fix (max {{MAX_FIX_ROUNDS}} rounds) → docs → close. The
> `{{AGENT}}` works only the active epic's open pieces; `{{QA_AGENT}}` and `{{DOCS_AGENT}}` run
> at the epic's end. Default is to stop after each epic; the user can say "chain". Upcoming
> epics are outlines until a grill makes their pieces concrete.

---

# 📚 Epic queue (the stack; the planning thread keeps this current)

| Epic | State | Depends on |
|---|---|---|
| E<n> <title> | active | — |
| E<n+1> <title> | outline (needs grill) | E<n> |

States: **outline** (not yet specified) → **ready** (fully specified, can be stacked) →
**active** → **waiting on the user** (only manual checks or an escalation left) → **closed**
(moved to ✅ Done). Several **ready** epics can sit below the active one, each as a full block
like it (heading `# 📦 READY EPIC — …`, with a `**State:** ready · **Depends on:** …` line).
How a stack runs: docs/runbooks/epic-lifecycle.md, "Stacking epics".

---

# ⏭ ACTIVE EPIC — E<n> <title>

**Stage:** plan · **Fix rounds used:** 0/{{MAX_FIX_ROUNDS}} · **QA reports:** — · **Docs:** —

## Goal

## Why (pointer)

## Exit criteria (QA tests against these)

- <one observable outcome per line>
- Manual only (the user): <checks QA must not automate, with piece numbers>

### ▶ Run state (the agent keeps this current on every stop)

## Design — numbered pieces (status: `[ ]` not started · `[x]` done · `[!]` blocked)

<!-- Fix pieces from QA are added here, tagged with the finding ID: **17.** (E1-QA-3) … -->

## Files

## Tests (add; keep the suite green)

## Out of scope (do NOT do)

## Report back

---

# 🗺 Upcoming epics (outlines; a grill turns each into pieces before it goes ready)

- **E<n+1> — <title>** (<decision pointers>). Needs: <what must be decided first>.
