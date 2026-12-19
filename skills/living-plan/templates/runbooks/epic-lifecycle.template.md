# Runbook — epic lifecycle

> How an epic goes from plan to closed. The planning thread (the main session) runs this and
> is the message bus: agents never talk to each other, every handoff goes through the
> planning thread and through files on disk.
>
> Standing reference, like every runbook: it never archives and gets edited in place. **This
> is where the project's process lives.** When a piece of process is missing (a commit rule,
> a review step, a new agent), add a decision to `{{PLANNING_DOC}}` and a section here; the
> living-plan skill doesn't need to change.

## Roles

- **Planning thread** (main session): plans, writes pieces, reviews diffs, routes findings,
  owns manual and live checks, updates `{{PLANNING_DOC}}` / `{{TASK_DOC}}`, writes debug-log
  entries.
- **{{AGENT}}** ({{MODEL_LABEL}}): builds the epic's pieces, then any fix pieces.
  `.claude/agents/{{AGENT}}.md`.
- **{{QA_AGENT}}** ({{MODEL_LABEL}}): writes and runs tests against the epic's exit criteria,
  reports findings, never fixes app code. `.claude/agents/{{QA_AGENT}}.md`, contract
  `{{QA_DIR}}/QA.md`.
- **{{DOCS_AGENT}}** ({{MODEL_LABEL}}): user-facing docs. `.claude/agents/{{DOCS_AGENT}}.md`.
<!-- If the optional reviewer is installed, add: **reviewer** — re-checks a stage against
     <review-dir>/REVIEW.md when the planning thread asks; findings go through step 5 triage. -->

## Stages (the epic's `Stage:` line in {{TASK_DOC}} tracks this)

1. **plan** — the epic's pieces and exit criteria are written in `{{TASK_DOC}}`. Only fully
   specified pieces; anything undecided goes through a grill first and stays out of the
   queue.
2. **build** — launch `{{AGENT}}` on the epic's open pieces. It works them top to bottom,
   skips blocked ones, keeps ▶ Run state current.
3. **review** — the planning thread reviews the diff and runs `{{TEST_CMD}}`. Problems it
   finds become numbered fix pieces in the same epic, and `{{AGENT}}` runs again. Manual
   checks only the user can do are listed for them; they don't block QA unless an exit
   criterion depends on them.
4. **qa** — launch `{{QA_AGENT}}` with the epic and round (`r1`). It writes tests, runs them,
   writes `{{QA_DIR}}/<epic>-r<n>.md`.
5. **fix** — the planning thread triages each finding: accept → a fix piece in the epic
   (tagged with the finding ID); reject → a reason, and if the user agrees, a line under
   Settled calls in QA.md. `{{AGENT}}` runs the fix pieces, then `{{QA_AGENT}}` re-checks
   (`r2`). **At most {{MAX_FIX_ROUNDS}} fix rounds.** Anything still failing after that is
   marked `[!]` and brought to the user.
6. **docs** — once QA passes (no open HARD findings), launch `{{DOCS_AGENT}}` on the epic.
7. **close** — the planning thread checks the exit criteria one last time, collapses the epic
   to a summary under ✅ Done in `{{TASK_DOC}}`, adds a session-log line to
   `{{PLANNING_DOC}}`, and reports to the user.{{CLOSE_COMMIT_LINE}}

<!-- COMMITS: keep exactly one of the two sections below, per the Config block's
     `commit_mode`, and delete the other along with this comment. -->

## Commits (commit_mode: none)

Nobody but the user commits. Agents and the planning thread leave changes in the working tree;
the user commits when they choose. QA's inputs are therefore the working-tree diff since the
epic started.

## Commits and pushes (commit_mode: per-piece)

- **{{AGENT}}**: one local commit per finished piece (tests green), never pushes.
- **planning thread**: after reviewing a build or fix run, pushes. After a QA round or the
  docs stage, commits that agent's output (tests and report, or docs) plus the
  `{{TASK_DOC}}` stage line, then pushes. `{{QA_AGENT}}` and `{{DOCS_AGENT}}` never commit.
- Never force-push or rewrite pushed history. A review that finds a problem gets a new fix
  commit, not an amended one.

## Between epics

**Default: stop after each epic** and wait for the user. If they say "chain" (for this run
or until told otherwise), start the next epic automatically when it is fully specified, and
stop at the first one that needs a decision, a grill, or a manual check from them.

## Context discipline

Agents write reports to disk and reply with a few lines (path + counts). The planning thread
reads report files with bounded reads. Never run more than one agent on the same files at
once; QA and the implementer never overlap on an epic.
