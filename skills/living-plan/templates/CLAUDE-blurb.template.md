## Development workflow — planning vs implementation

Planning and implementation run in two layers by design.

- **Planning (the main thread).** Question/answer and exploration, landing on decisions
  recorded in `{{PLANNING_DOC}}`. Reads test output, makes design calls, owns live testing.
  When the shape of something isn't clear yet, that exploration has a structured form: the
  **`living-plan`** skill's `grill` workflow interviews round-by-round until the design tree
  has been *visited*, so whatever stays undecided lands in Open questions or the Parking lot
  instead of staying invisible. Ask for it ("grill me", "what am I missing"); offer it in one
  line — never launch it — when the user is thinking out loud without a question.
- **Implementation (the `{{AGENT}}` agent).** Once a decision is concrete enough to build,
  the planning thread writes the active task into `{{TASK_DOC}}` and launches the `{{AGENT}}`
  agent. It runs in its own context window (keeping planning context clean) and can run in the
  background while planning continues. On return, the planning thread reviews the diff and
  oversees testing.

`{{TASK_DOC}}` is the handoff contract. The active task is a **serial queue of numbered
pieces** — stack as few or as many as you like, which serves both **pacing** (queue a little,
plan ahead while the agent grinds) and **unattended** (queue a lot and walk away). The default
is synchronous: one agent works the queue top-to-bottom and reports once at the end; a blocked
piece is skipped (not halted on) so the run finishes everything it legitimately can, and the
agent **logs run-state into `{{TASK_DOC}}` on every stop** (per-piece status + a ▶ Run state
note) so a killed or forgotten session is recoverable from the file on disk. Standing "how we
implement here" knowledge lives in the **agent definition**, not in every task. Only
fully-specified, mechanical work is delegable; design decisions, open questions, and live
testing stay in the planning thread.

**Synchronous is the default on purpose — the objective is pacing, not raw throughput.** The
agent's serial grind is the *gap* the planning thread spends deciding the next batch (often on
another project). Running *parallel* agents across disjoint files is a separate, explicit
**opt-in burst tactic** chosen per-task — never the default, and not a change to this
single-queue structure; the agent itself never self-parallelizes. Reach for concurrency only
when a run is truly unattended and the file-sets are disjoint; otherwise it just floods the
planning thread with all the verification work at once, which defeats the pacing it exists to
give you.

**Epics, QA and docs.** Pieces in `{{TASK_DOC}}` are grouped into **epics**, each with exit
criteria. When an epic's pieces are built and reviewed, the planning thread launches the
**`{{QA_AGENT}}`** agent (tests against the exit criteria, contract `{{QA_DIR}}/QA.md`), routes
its findings back to `{{AGENT}}` as fix pieces (at most {{MAX_FIX_ROUNDS}} rounds, then the user
decides), then launches the **`{{DOCS_AGENT}}`** agent. The planning thread is the only message
bus between agents. Ready epics can be **stacked** in the Epic queue at the top of
`{{TASK_DOC}}`; "run the stack" runs them one after another, each with fresh agents, moving
past epics that only wait on the user. Without that, the default is to stop after each epic.
Full procedure: `docs/runbooks/epic-lifecycle.md`, which is also where any new process step
for this project goes.

**External task mirror — `{{MIRROR}}`.** A second copy of this project's task list lives
outside the repo, so items can be captured away from the machine and read back here.
**Reconcile it before starting a queue and again after finishing one** — otherwise it drifts
silently and gets forgotten, which is the failure this line exists to prevent. An item present
on one side and missing from the other is **not** a decision to delete it: absence means "not
yet mirrored," never "dropped." Nothing in `{{PLANNING_DOC}}` or `{{TASK_DOC}}` exists to serve
the mirror — the mirror side owns the pointer and the reconciliation, and these docs stay
standalone without it.

`{{PLANNING_DOC}}` is the **hot** decision record — keep it lean. Cooled material (old
session logs, settled/superseded decisions, deferred ideas) is progressively disclosed into
`docs/` with one-line pointers left behind. When `{{PLANNING_DOC}}` grows heavy to read each
session, invoke the **`living-plan`** skill — it detects what has cooled and relocates it,
propose-then-confirm.

**Before debugging, grep `docs/debug-log.md` for the symptom** — it holds past fixes indexed by
what you saw, not by date. When a fix was non-obvious, add an entry there (the implementer
flags candidates in its report; the planning thread writes them). When a procedure has been
done by hand twice, write it up in `docs/runbooks/` and list it under the planning doc's
`## Runbooks`. Both are standing reference and never archive.

That skill both **fills** these docs and **maintains** them: `grill` generates decisions and
questions, while `rebalance` and `evict-tasks` relocate what has gone cold. Items ripen along
one ladder — parking lot → open question → decision → task queue — and only a grill moves one
up it, always propose-then-confirm. Nothing is lost by cutting a grill short; whatever is
unfinished is written out as a question or a parked item first.
