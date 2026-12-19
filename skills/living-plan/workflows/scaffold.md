# Workflow: scaffold (greenfield)

Drop the planning/implementation workflow into a project that has none. **Interview first**,
then emit tailored boilerplate. Never overwrite an existing file — if one is present, this is
the wrong workflow (use `adopt.md`).

## Contents

- Step 0 — Design first, plumbing second
- Step 1 — Interview (brief; interpret intent, don't interrogate)
- Step 2 — Emit boilerplate (from `templates/`, with substitutions)
- Step 3 — Confirm + report

## Step 0 — Design first, plumbing second

Scaffold's interview is about **plumbing** — file names, agent names, a mirror. It is
deliberately brief. The *design* comes from `workflows/grill.md`, which runs first on
greenfield and hands over a disposed tree.

- **Arriving from a grill** — you already hold the tree. Skip Q1 below (the Overview and the
  decisions come from the grill), ask only the plumbing questions, and emit a **populated**
  planning doc in Step 2.
- **Arriving cold** — offer it once, in one line: *"Want to grill the design first, or scaffold
  empty docs now?"* Accept "scaffold now" immediately and move on; a grill can run any time
  afterward. Do not pitch it twice.

An empty Decisions section is the default failure mode of this workflow: the doc claims to be
an authoritative decision record while recording nothing, and every real decision then gets
made ad hoc in whatever session collides with it — or silently, by the implementer agent.

## Step 1 — Interview (brief; interpret intent, don't interrogate)

Ask only what you can't infer from the repo:

1. **What is this project?** (one or two sentences — becomes PLAN.md's Overview. Skip if a
   grill already produced it.)
2. **Doc naming preference** — default `PLAN.md` + `TASKS.md` + `CLAUDE.md`. Offer the
   variants you support (`TASK.md`, `AGENTS.md`) if the repo already leans that way
   (e.g. an `AGENTS.md` exists, or it's a non-Claude tool).
3. **Implementer agent?** — almost always yes; confirm the agent name (default
   `implementer`), its model (default Sonnet), and its **engine** — who does the grind:

   | Engine | What it is | When |
   |---|---|---|
   | `claude` (default) | The subagent does all the work itself on its own model. | Small projects, or no other CLI installed. |
   | `pi` | The subagent plans and reviews; `pi -p` does reads, inventories and repetitive edits (on whatever model pi is configured for). | Token-heavy grinding where cost and context matter. |
   | `opencode` | The subagent plans and reviews; `opencode run --model <provider/model>` does the grind. | You want the grind on a different model family or route. |

   For a delegating engine the subagent's model still matters — it writes the instructions
   and reviews the diff, so do not drop it below Sonnet without saying why. **Preflight**:
   `command -v pi` / `command -v opencode`. If the tool isn't installed, say so and offer
   `claude`; never write an agent that calls a binary that isn't there. Ask for the model
   names (pi's default + bulk model, or opencode's `provider/model`) rather than reading the
   provider config — those files hold API keys, and reading them prints the key into the
   transcript.
4. **Any other agents** from the catalog now, or just the implementer? (Catalog today:
   `implementer`, plus the optional `reviewer` and the optional **epics** set, `qa` + `docs`.
   Extensible — see adopt.md.) **The reviewer
   is opt-in: offer it in one line, default no.** It re-checks finished work against a
   written contract and writes a findings-only report; the planning thread triages it. If
   yes, ask its **engine**:

   | Engine | What it is | When |
   |---|---|---|
   | `claude` | Same harness: the reviewer subagent reviews on its own model. Pick a different model from the one that builds, where you can. | No other harness installed, or a cheap second look is enough. |
   | `opencode` | Second opinion: the subagent hands the review to `opencode run --agent <name>` / `--model <provider/model>`. | You want a different model family checking the work. The more tested of the two second-opinion engines. |
   | `pi` | Second opinion through `pi -p --tools read,bash`; pi prints the report and the shell saves it. | Same, through pi. Untested as of 2026-11-28. |

   Preflight the binary as in Q3, and ask for the model/agent name rather than reading a
   provider config. Also ask the review folder (default `review/`; `second-opinion/` reads
   better when the engine is another harness).

   **Epics are also opt-in: offer them in the same line, default no.** The epics option adds a
   `qa` agent (writes and runs tests against each epic's exit criteria, findings only) and a
   `docs` agent (user-facing docs after QA passes), groups the task doc's pieces into epics,
   and writes the whole cycle as a runbook (`docs/runbooks/epic-lifecycle.md`: plan → build →
   review → qa → fix → docs → close). It suits a project big enough to ship in batches; a side
   project that plans and builds in small loops doesn't need it. If yes, ask only:
   - **Test commands**: unit (default = the `{{TEST_CMD}}` already inferred) and end-to-end, if
     any. Where each kind of test lives. What QA may never automate (real logins, hardware,
     pairing): those become the manual-only list.
   - **What `docs` owns**: user guide, API reference, README, in-app help files. Ask, don't
     guess; "README only" is a fine answer.
   - **Commit mode**: `none` (default: the user commits, as everywhere else in this skill) or
     `per-piece` (the implementer commits each finished piece, the planning thread pushes after
     reviewing each stage).
   - Agent names and models default to `qa` / `docs` on the implementer's model; max fix rounds
     defaults to 2.
5. **Is there an external task mirror?** — a second copy of the task list kept outside the
   repo (a note in a notes app, a shared doc, a tracker export) that gets edited when the
   user is away from the machine. Ask for a path or identifier, and accept "no." Ask it
   **at scaffold time**, because a mirror bolted on later is one nobody remembers exists.

Infer language/build/test commands from the repo where possible; ask only if unclear.

## Step 2 — Emit boilerplate (from `templates/`, with substitutions)

Fill the template placeholders (`{{PROJECT}}`, `{{TASK_DOC}}`, `{{CONDUCTOR}}`,
`{{TEST_CMD}}`, `{{AGENT}}`, `{{MODEL}}`, `{{MODEL_LABEL}}`, etc.) with interview answers,
then write:

**`{{MODEL}}` is not optional and must never be dropped.** It carries Q3's answer (default
`sonnet`) into the agent's frontmatter, and a `model:` line that is missing — not merely
unfilled — silently inherits the *host session's* model, so the implementer runs on the
expensive model it exists to avoid. That failure is invisible: the agent works fine, it just
bills like the planning thread. Verify after writing: `grep '^model:' <agent-file>` must
return a real model name, never `{{MODEL}}` and never nothing.

- `<planning-doc>` ← `templates/PLAN.template.md` (Overview filled, the `docs/` pointer
  header, the foundational-flag + rebalance-threshold notes). **If a grill preceded this**,
  the Decisions / Questions / Parking Lot sections are written from its disposition rather
  than left empty: decided nodes become `Dxx` records inline (marked `🔨` for work not yet
  built, `🔒` where the grill established a decision is foundational), and open/parked nodes
  become one-line pointers with their thread files written from
  `templates/QUESTION.template.md`. Otherwise those sections start empty as before.
- `<task-doc>` ← `templates/TASKS.template.md` (the handoff contract — the serial-queue
  shape with an empty active task + ✅ Done archive).
- A **blurb appended** to `<conductor>` ← `templates/CLAUDE-blurb.template.md` (the
  planning-vs-implementation workflow + "invoke `living-plan` when the planning doc gets
  heavy"). If no conductor exists, create one with just this blurb.
  **The External task mirror paragraph is conditional:** include it, with `{{MIRROR}}`
  replaced by the answer to interview Q5, only if a mirror was named. If not, delete that
  paragraph outright rather than leaving an unfilled placeholder or an empty promise. The
  **Epics, QA and docs** paragraph is conditional the same way: keep it only if epics were
  chosen (Q4).
- `.claude/agents/<agent>.md` (or the tool's agent dir) ← `templates/agents/implementer.template.md`.
  `{{ENGINE_SECTION}}` is replaced by the chosen engine: **`claude` → delete the placeholder
  line**; `pi` → the full contents of `templates/agents/engines/pi.md`; `opencode` →
  `templates/agents/engines/opencode.md` (drop the `<!-- ENGINE … -->` comment, fill its
  placeholders). For a delegating engine, append to the agent's `description:` "It delegates
  the token-heavy grind to `<pi|opencode run>`." so the planning thread knows. Verify:
  `grep -c '{{' <agent-file>` must be 0. For `opencode`, add `.implementer/` to `.gitignore`.
- **Only if the reviewer was chosen (Q4):** `.claude/agents/reviewer.md` ←
  `templates/agents/reviewer.template.md`, with `{{ENGINE_SECTION}}` from the chosen engine
  (`claude` → delete the placeholder line; `opencode` → `templates/agents/engines/review-opencode.md`;
  `pi` → `templates/agents/engines/review-pi.md`; drop the `<!-- … ENGINE … -->` comment);
  `<review-dir>/REVIEW.md` ← `templates/REVIEW.template.md`; for `opencode`/`pi`,
  `<review-dir>/run.sh` ← `templates/review-run.template.sh` with the unused ENGINE block
  deleted, `chmod +x`. Add `<review-dir>/logs/` to `.gitignore`. **The REVIEW.md template is a
  skeleton, not a finished contract:** fill what you can from the conductor (its rules become
  HARD/FLEX lines, each with its source) and tell the user the Checks and Settled calls sections
  still need them. Record `reviewer_engine` and `review_dir` in the Config block.
- **Only if epics were chosen (Q4):**
  - `.claude/agents/<qa>.md` ← `templates/agents/qa.template.md`; `.claude/agents/<docs>.md` ←
    `templates/agents/docs.template.md` (`{{DOCS_TARGETS}}` = one bullet per thing it owns,
    `{{DOCS_TARGETS_SHORT}}` = the same as a comma list; `{{E2E_CMD_SUFFIX}}` = "` and
    `<e2e command>" when there is one, empty otherwise). Same `{{MODEL}}` rule and `{{`-grep
    as the implementer: every new file must end with zero `{{` left.
  - `docs/qa/QA.md` ← `templates/QA.template.md`. Like REVIEW.md it is a **skeleton**: fill
    test locations, commands and the manual-only list from the answers, turn conductor rules
    into HARD lines with sources, and tell the user the HARD and harness rules will grow as
    epics run. `{{QA_DIR}}` defaults to `docs/qa`.
  - `docs/runbooks/epic-lifecycle.md` ← `templates/runbooks/epic-lifecycle.template.md`. Keep
    the one Commits section matching `commit_mode`; `{{CLOSE_COMMIT_LINE}}` is
    " Commit any remaining planning-doc changes and push." for `per-piece`, " Nothing is
    committed: the user commits." for `none`. If the reviewer was also chosen, turn its
    commented role line into a real one. This is the one runbook written at scaffold time: it
    is a process the user chose, not a procedure discovered by hand.
  - Task doc: add the Epics note from `templates/EPIC.template.md` to the header and use its
    ACTIVE EPIC block (with the Upcoming epics list) instead of NEXT ACTIVE TASK.
  - Implementer: insert `templates/agents/addons/implementer-epics.md` at the top of "How you
    work"; for `per-piece`, also `addons/implementer-commits.md` as its comment says.
  - Conductor blurb: keep the **Epics, QA and docs** paragraph. Planning doc: one line under
    `## Runbooks` for the epic lifecycle.
  - Record `epics: on`, `qa_agent`, `docs_agent`, `qa_dir`, `commit_mode`, `max_fix_rounds` in
    the Config block.
- `docs/{decisions,questions,parking-lot,sessions,runbooks}/` empty dirs, plus
  `docs/debug-log.md` ← `templates/DEBUG-LOG.template.md`, plus an empty
  `docs/rebalance-log.md` seeded with the `## Config` block (recording the chosen names,
  threshold, and `implementer_engine`) so future runs are deterministic. Runbooks start
  empty; they are written the second time a procedure is done by hand
  (`templates/RUNBOOK.template.md`), not invented at scaffold time.

## Step 3 — Confirm + report

Show the file list you're about to create, get approval, write, and report. Suggest the
first commit (`chore: scaffold planning workflow (living-plan)`) but let the user run it.

The **process itself is not copied into the project** — the project gets pointers; the
process stays in this skill. That's deliberate (keeps the project's hot docs light).
