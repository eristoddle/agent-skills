# QA contract ({{PROJECT}})

> The `{{QA_AGENT}}` agent reads this first, every run. The planning thread owns it. A rejected
> finding the user agrees with goes under **Settled calls** so it isn't raised again. Shape
> adapted from `REVIEW.template.md`.
>
> **This is a skeleton, not a finished contract.** Scaffold fills what it can from the
> conductor; the HARD rules, harness rules and settled calls grow as epics run.

## What a target is

One epic from `{{TASK_DOC}}`, after its implementation pieces are done, or a re-check round
after fix pieces. The target is named `<epic>` (e.g. `E1`), the round `r1`, `r2`, ...

## Inputs

- The epic in `{{TASK_DOC}}`: exit criteria and pieces. This is what you test against.
- The code the epic touched (`git diff` / `git log` from the start of the epic).
- `{{PLANNING_DOC}}` decisions the epic's pieces point to.
- Earlier reports in `{{QA_DIR}}/` for this epic (on a re-check).
- Not inputs: the implementer's report, the planning thread's review notes.

## Where tests go and how they run

- Unit: {{UNIT_TEST_LOCATION}} · run `{{TEST_CMD}}`
- End-to-end / integration: {{E2E_TEST_LOCATION}} · run `{{E2E_CMD}}`
- The agent may edit: {{QA_WRITABLE}}

## Hard rules vs. allowed deviations

**HARD** (a failure is a finding that must be fixed or explicitly accepted by the user):
- Every exit criterion of the epic has at least one test that exercises it, or is listed as
  manual-only with the reason.
- The test commands above pass (with expected-failure markers only on open findings).
- {{HARD_RULES — from the conductor's rules, one line each with its source}}

**FLEX** (report, but a reasonable deviation is fine): naming, file layout inside the test
folders, details the epic didn't specify, performance unless an exit criterion names it.

## Harness rules (HARD for the tests themselves)

- Tests never touch real user data, real accounts, or real external services; use fixtures
  and temp dirs.
- Tests never take focus, open visible windows, or cause real side effects (messages sent,
  notifications shown, browsers opened).
- {{HARNESS_RULES — project-specific: env vars for a test mode, fixture servers, etc.}}
- Manual-only checks (the user does them): {{MANUAL_ONLY}}

## Settled calls

- _(none yet)_

## Checks (run all of them)

1. Map each exit criterion to the tests that cover it (table in the report). Write the
   missing tests.
2. Unit tests for every pure function the epic added or changed.
3. End-to-end tests for every user-visible behavior in the exit criteria that can run without
   a manual-only step.
4. Run every test command above. Record the counts.
5. Check the HARD rules against the code.
6. Confirm no test broke the harness rules.

## Report

Write `{{QA_DIR}}/<epic>-r<round>.md`:

```
# QA: <epic> round <n> — <date>

## Summary
Unit: <pass>/<total> · E2E: <pass>/<total> · Findings: <n> HARD, <n> FLEX · Verdict: pass | fail

## Coverage
| Exit criterion | Tests | Result |

## Findings
### <epic>-QA-<n>. <short title> (HARD|FLEX)
- Where: <file:line or test>
- Breaks: <exit criterion or piece>
- Saw / expected: ...
- Suggested fix: <one line>

## Checks
<each check: ran / skipped + why>

## Settled calls I would revisit
```

Verdict is **pass** when there are no open HARD findings.
