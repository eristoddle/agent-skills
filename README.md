# Agent Skills

A small, curated set of agent skills for AI coding tools: Claude Code, Codex, Cursor, OpenCode, GitHub Copilot, Gemini CLI, and anything else that reads the open `SKILL.md` standard.

Two things make this set different from most skill packs:

1. **Every skill is standalone.** Nothing here depends on anything else here. Grab the one folder you want, drop it in, done. You never have to take the whole pile to get one thing working.
2. **These are the ones I actually reach for.** They're a mirror of a slice of my personal shelf, cut down for sharing. I wrote about how I build and maintain skills in [The Agent Skills Guide I Wish I'd Had](https://www.stephanmiller.com/the-agent-skills-guide-i-wish-id-had/).

## What's a skill?

A skill is a folder with a `SKILL.md` inside: a little YAML frontmatter (a `name` and a `description`) on top, plain-markdown instructions underneath. The agent reads the description, decides on its own whether the skill is relevant to what you're doing, and loads the full thing only when it is. Conditionally loaded context. The long version is in [the guide](https://www.stephanmiller.com/the-agent-skills-guide-i-wish-id-had/).

## Install

Each skill is a self-contained folder under [`skills/`](./skills). To use one, copy its folder into your agent's skills directory:

| Tool | Drop the folder in |
|---|---|
| Claude Code | `.claude/skills/` (project) or `~/.claude/skills/` (global) |
| Codex | `.agents/skills/` |
| Cursor | `.cursor/skills/` or `.agents/skills/` |
| OpenCode | `.opencode/skills/`, `.claude/skills/`, or `.agents/skills/` |
| GitHub Copilot | `.github/skills/`, `.claude/skills/`, or `~/.copilot/skills/` |
| Gemini CLI | `.gemini/skills/` or `~/.gemini/skills/` |

For example, to use a skill in Claude Code globally:

```bash
git clone https://github.com/eristoddle/agent-skills.git
cp -r agent-skills/skills/<skill-name> ~/.claude/skills/
```

Or, if you manage skills across tools with [skillshare](https://github.com/runkids/skillshare):

```bash
skillshare install https://github.com/eristoddle/agent-skills
```

## Skills

### [fetch-anything](./skills/fetch-anything)

Turns a known URL into clean markdown, and refuses to accept "this page can't be scraped" as an answer. It climbs a three-rung ladder in cost order — [defuddle](https://github.com/kepano/defuddle) (free, cheapest tokens) → [crawl4ai](https://github.com/unclecode/crawl4ai) (free stealth browser, the workhorse) → [Firecrawl](https://firecrawl.link/stephan-miller) (hosted API, the paid backstop) — and only climbs when a rung actually fails, which it decides by pattern-matching the response for block pages, paywalls, login walls, and empty JS shells. If all three rungs are exhausted it doesn't report failure; it drops into a debug step that diagnoses the page and then picks a tool to match the diagnosis. Sites that need special treatment get a per-domain handler instead of a guess: Reddit ships as one, because you don't fight reddit.com, you quietly fetch `old.reddit.com` and take the clean HTML it still serves. Every fetch is written to a file and read back in bounded slices, so a 400KB page can't blow up your context.

**Reach for it when:** a page blocks you, a plain fetch returns junk, or you need a known URL turned into usable content while you're in the middle of something else.

### [ebook-research](./skills/ebook-research)

Researches a topic against your own ebook library instead of the web, for the cases where a real author spent 300 pages on what a blog post covers in 800 words. It drives a local [Recoll](https://www.recoll.org) index through a four-level ladder: which books cover the subject, where inside the book, the actual prose, and then a cited synthesis. It never quotes a search snippet, because snippets are ~40-character fragments that misquote the author. All output goes through a bundled stdlib-only Python script that caps what it prints and caches full extractions to disk, so a 600KB PDF can't blow up your context. It also knows its limits: for anything current (releases, versions, news) it sends you to the web, and if your library has nothing good on a topic it says so instead of stretching a weak book into a citation.

**Reach for it when:** you want depth rather than recency: philosophy, craft, history, psychology, "the theory behind X", or a real source to back up a claim.

### [angle-board](./skills/angle-board)

Turns one piece of raw material — a coding session, a research file, a topic, a pile of notes, or a single how-to — into a pyramid of distinct article angles instead of one obvious post. It walks a five-rung altitude ladder (weeds → tutorial → story → practice → thesis), gives each angle its own lens and a named reader in a specific moment, rates the evidence behind it, then designates a pillar and spokes that each carry a "don't restate" constraint so four posts off one session don't cannibalize each other. The rule that makes it honest: altitude has an evidence requirement. One session can only support the bottom of the pyramid, so a thesis needs three independent proof points from across your notes, and an empty rung is reported as empty instead of padded with a confident-sounding take. A second mode inverts one *how* into many *whys* (payoff, actor, signal) to fan a single technique into use-case posts. The board is saved as a plain markdown checklist, and the skill stops at briefs; it never writes the article.

**Reach for it when:** you finish a project or research pass and suspect there's more than one post in it, or you want a backlog of article ideas with real evidence behind each.

### [article-images](./skills/article-images)

Adds images to any markdown article (a header, illustrations, and diagrams and charts rendered from code) from one plan you edit before anything gets generated. It reads the article, decides where each image goes and what kind it should be, and shows the whole plan as a table: placement, lane, prompt or diagram spec, alt text. You change it in plain language ("row 3 as a flowchart", "drop 5", "every 750 words") until you say go, then it renders and inserts everything in one run. Two placement modes: rhythm (an image every N words) and hunt (a diagram or chart only where a passage earns one), plus a mix of both for technical posts. The rule underneath: if the reader has to read text or trust numbers in an image, it's rendered from code (Mermaid, D2, SVG, matplotlib), never drawn by an image model, and every chart names its data source. One style holds across the set: approving the header locks its style for every illustration after it, and diagrams and charts are themed from the same palette. It works out where images go by looking at the posts around the article (which folder, absolute or relative refs, which frontmatter key holds the header, YAML or TOML), so it fits Jekyll, Hugo, Astro, Eleventy, or a plain folder of markdown without configuration. It looks at every image before inserting it and never leaves a broken image ref.

**Reach for it when:** a post needs a header and a few images and you want to approve all of them at once instead of one at a time, or a technical post needs real diagrams instead of an image model's misspelled boxes.

### [living-plan](./skills/living-plan)

Owns the whole lifecycle of a project's planning docs: a hot, lean `PLAN.md` that's cheap enough to carry every session, a `TASKS.md` handoff contract, and an implementer agent that works the queue. It detects which state your project is in and routes to one of five actions. Four of them reshape what's already there — **scaffold** a fresh project, **adopt** the missing pieces into one that already half-does this, **rebalance** a bloated plan by relocating cooled material (old session logs, settled decisions, futures, reference) into linked `docs/` files and leaving one-line pointers behind, **evict** the finished task queues out of a `TASKS.md` that's quietly become an append-only log. The fifth, **grill**, is different in kind: it interviews you round by round until the design tree has actually been visited, and writes the answers into the decision record. That's the one that fixes the real failure — a decision record that records nothing, because scaffolding a project asks "what is this?" once and then never asks again. Greenfield now runs grill first, so the plan is born populated. It's portable across projects and tolerant of naming variance (`TASKS.md` vs `TASK.md`, `CLAUDE.md` vs `AGENTS.md`), every mutating step is propose-then-confirm with a manifest, and the process itself lazy-loads out of `workflows/` so the planning agent stays light. It also keeps fixes in a debug log indexed by symptom and repeated procedures in runbooks, both pulled out of session logs before those archive. The implementer can hand the token-heavy grind to another CLI ([pi](https://github.com/badlogic/pi-mono) or [opencode](https://opencode.ai)), and an optional reviewer re-checks finished work against a written contract, either in the same harness or as a second opinion from a different model family through one of those CLIs. For bigger projects there's an optional epics setup: the task queue gets grouped into epics, each with exit criteria, so you can stack up a lot of work in batches, and every epic goes through the same cycle (plan → build → review → QA → fix → docs → close). It adds two agents: a **qa** agent that writes and runs tests against the epic's exit criteria and reports findings without touching app code, and a **docs** agent that updates the user-facing docs once QA passes. That cycle lives in a runbook in your project, not in the skill, so the project can add its own steps (a commit rule, a review gate) by editing the runbook. You choose whether agents commit each piece or leave all commits to you. Epics can also be stacked: once several are fully specified, "run the stack" works through them one after another with fresh agents, without you in the loop. An epic that only needs your manual checks, or hits a problem that needs your call, gets set aside while the stack moves on to the next one that doesn't depend on it. The queue's state lives in the task doc, so a stack picks up where it left off if the session dies. Without a stack, it stops after each epic. The reviewer and epics are both opt-in; without them the setup is the same as before. Formerly named `plan-rebalance`; that name still routes here. For how I use it in practice, see [Two Files and a Skill: How I Plan AI Coding Projects Without a Framework](https://www.stephanmiller.com/two-files-and-a-skill-how-i-plan-ai-coding-projects-without-a-framework/).

**Reach for it when:** `PLAN.md` has gotten heavy to read every session, `TASKS.md` is 90% checked boxes, you're starting something and don't know its shape yet, you want someone to poke holes in a design before you build it, you want a second model to check finished work, or you have enough queued work to ship in batches and want each batch tested and documented before it closes.

### [artifact-tuneup](./skills/artifact-tuneup)

A tune-up utility for the pile of agent artifacts that builds up over time (`CLAUDE.md` files, skills, agents, slash commands, hooks), in the spirit of an old PC optimizer: pick the modules you want or run them all. **inventory** lists everything and when it last did anything, using your Claude Code transcripts as the usage record. **logs** reads what your hooks and scheduled jobs wrote and finds the misfires. **retire** makes one fire/keep/rebuild call and archives instead of deleting. **tighten-rule** fixes the condition on one rule that fired wrong. **claude-md-prune** finds stale references and contradictions in your standing instructions. **skill-drift** checks one skill's rules against what it actually produced lately. **lint** runs mechanical best-practice checks on your skills. **harden** mines transcripts for recurring failures and writes a guardrail plus a regression test for each. **checklist** writes the to-do list the next run starts from. Every module reports and nothing changes without your approval, one decision per module per run. Its four scripts are stdlib-only Python and print bounded summaries, so a big `.claude` folder can't flood your context.

**Reach for it when:** your skills folder has grown past what you can keep in your head, you suspect half of it never runs, the same friction keeps coming back, or you want a short weekly maintenance routine instead of a big cleanup that never happens.

> **Looking for skill-hardener?** It's now the `harden` module of artifact-tuneup, and asking for "skill-hardener" or "harden a skill" routes there. The old [skill-hardener](./skills/skill-hardener) folder is still here, deprecated, so existing links and installs keep working, but new fixes only go into artifact-tuneup.

### [modular-skill-creator](./skills/modular-skill-creator)

Builds a skill — or converts one you already have — as a lazy-loading router: a thin `SKILL.md` under ~150 lines that holds only frontmatter, principles, and routing rules, delegating the actual prose to self-contained files under `workflows/` and `references/` that load only when they're needed. That's the difference between a skill that costs you a few hundred tokens to have available and one that costs you several thousand every time it triggers.

**Reach for it when:** you're authoring a skill with more than one distinct path through it, or splitting a monolith that's gotten expensive to load.

### [verbalized-sampling](./skills/verbalized-sampling)

A skill version of the [Verbalized Sampling](https://www.verbalized-sampling.com/) technique ([paper](https://arxiv.org/abs/2510.01171)). Instead of the single safest answer, it asks the model for several candidates *with explicit probabilities attached*, which sidesteps the mode collapse that makes AI brainstorms come back samey — the same five ideas everybody else's agent also produced. Training-free, no tooling, and it applies itself when it detects ideation rather than waiting to be summoned.

**Reach for it when:** you want real options out of brainstorming, naming, or creative work, not the most-likely one.

## Requirements

Four of these are pure-prompt skills with no external dependencies: drop the folder in and they work (**angle-board**, **living-plan**, **modular-skill-creator**, **verbalized-sampling**).

**ebook-research** needs [Recoll](https://www.recoll.org) installed and an index built over your ebook folder (macOS DMG or `apt install recoll` on Linux; indexing a big library is slow, so run `recollindex` yourself). Its script is stdlib-only Python.

**artifact-tuneup** ships four Python scripts (standard library only, Python 3.9+, so `python3` is all you need) that read Claude Code session transcripts from `~/.claude/projects`. If you keep your skills in a source directory that gets synced or symlinked into `~/.claude/skills`, set `TUNEUP_SKILLS_SOURCE` to it so inventory and lint see the originals. The deprecated **skill-hardener** has the same requirements, minus that setting.

**article-images** ships Python 3 scripts. Install `pip install google-genai Pillow matplotlib pyyaml`. Illustrations use Gemini's image model and need `GEMINI_API_KEY` (override the model with `ARTICLE_IMAGES_MODEL`); without a key you still get the diagram and chart lanes. Mermaid diagrams render with `npx @mermaid-js/mermaid-cli` (Node), [D2](https://d2lang.com) diagrams need `d2` installed, and hand-written SVG diagrams need Python Playwright (`pip install playwright && playwright install chromium`). Run `scripts/render_diagram.py --check` to see which renderers it found.

The last exception is **fetch-anything**, which drives real tools. It degrades gracefully — it checks each one and skips any that's missing — so it does something useful with nothing installed, but the ladder is only as good as the rungs you give it. For the full thing:

- **defuddle** — rung 1, clean article extraction to markdown, no browser. [kepano/defuddle](https://github.com/kepano/defuddle): `npm install -g defuddle` (or let the skill run it on demand with `npx defuddle parse <url>`).
- **crawl4ai** — rung 2, the stealth-browser workhorse where most of the real success rate lives. [unclecode/crawl4ai](https://github.com/unclecode/crawl4ai): `pip install crawl4ai && crawl4ai-setup`.
- **Firecrawl** — rung 3, the hosted backstop that handles rendering, proxy rotation, and blocking on somebody else's machine. [Sign up here](https://firecrawl.link/stephan-miller) (affiliate link), then `npm install -g firecrawl-cli` and put the key in `FIRECRAWL_API_KEY`.

On Firecrawl specifically, two notes.

The free tier is 1,000 credits a month — a thousand scrapes, no credit card, reset every month. That's the real selling point here, because of what this skill is for. It isn't a crawler grinding through a sitemap overnight; it's the thing an agent reaches for when *one* page won't open while you're busy doing something else.

Install it with plain `npm install -g firecrawl-cli`. **Not** the `curl … install.sh` one-liner, and **not** `firecrawl init` — those push Firecrawl's own agent skills, and optionally its MCP server, into every editor they can detect on your machine. This skill drives the CLI directly and wants none of that. (Also: `firecrawl config` reports `Status: ✓ Authenticated` and `API Key: Not set` at the same time when you authenticate by env var. Both lines are correct and you should ignore the panel entirely — verify auth by running an actual scrape.)

Two more tools sit *below* the ladder, in the debug step that only runs after all three rungs are exhausted. Neither is required, and neither is tried by rote — the skill diagnoses the page first and reaches for one only if the diagnosis calls for it:

- **playwright-cli** — a stock-Chromium render, for the specific case where a site blocks patchright but not vanilla Chromium. [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli): `npm install -g @playwright/cli@latest`.
- **browser-act** — captcha solving, proxies, persistent sessions, and a hand-the-user-the-wheel mode. [browser-act/skills](https://github.com/browser-act/skills). Fair warning: in two months of use it was invoked zero times, and I still haven't tested it.

## Compatibility

Everything here follows the open `SKILL.md` standard, so the same folder loads unmodified across the tools above. Two things lean toward Claude Code: **artifact-tuneup** (and the deprecated **skill-hardener**) mine Claude Code's transcript format, so their usage and friction modules only have material to work with there, and two skills mention Claude Code conventions: **modular-skill-creator** uses `AskUserQuestion` and **living-plan** looks in `.claude/agents/` (it also checks for the tool's own agent directory), which other tools will treat as plain instructions or substitute with their own equivalent.

## License

MIT. See [LICENSE](./LICENSE). Use them, fork them, ship them.
