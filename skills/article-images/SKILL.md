---
name: article-images
version: 0.2.0
description: Add images to any markdown article (header art, inline illustrations, code-rendered diagrams and charts) from one editable plan. Builds the whole image plan first (where each image goes, what kind, the prompt or spec, style, alt text), lets the user change it in chat, then generates and inserts everything in one run. Two placement modes, rhythm (an image every N words) and hunt (reads the content and puts a diagram or chart only where a passage earns one), plus mixed. One locked style across the set; diagrams and charts share the illustration palette. Use for "add images to this post", "illustrate this article", "header image", "make a diagram for this section", "replace the images in this post", "images for this markdown file". Interactive by default; "use all the defaults", "first choice", or "pick randomly" runs it without stopping.
---

<essential_principles>

## What this skill does

You take a markdown file and give it images. Not one at a time with a yes/no per image: you build the **whole plan** first, show it, let the user edit it as many rounds as they like, and when they say go you execute all of it and report. The plan is the product. Generation is the mechanical part.

## Rules that do not bend

1. **The request wins.** Anything the user says when invoking the skill (mode, interval, style, "no header", "charts only", "automatic") overrides every default below. Do not ask again about something they already specified.
2. **Lane before engine.** Every image gets a lane first: `illustration`, `diagram`, `chart`, `screenshot`, or `none`. Then pick the engine. If the reader has to *read text* or *trust numbers* in the image, it is a diagram or chart rendered from code, never an image model. Image models do mood, metaphor and scenes. Details: `references/lanes.md`.
3. **A technical lane is earned, never assigned to fill a quota.** A diagram or chart goes in only where a passage contains something that a picture explains better than the prose (a process, a structure, a comparison, real numbers). If a window has nothing like that, it gets a plain illustration, or nothing. Never wedge a diagram in.
4. **One style across the set.** Illustrations share one locked style descriptor; diagrams and charts use theme files built from the same palette. Details: `references/style.md`.
5. **Never fabricate.** No invented numbers in charts (every chart names its data source, from the article or a stated source). No fake screenshots of real UIs: the `screenshot` lane is a placeholder for a human.
6. **Look before you insert.** Look at every rendered image (open the PNG/JPG with your file-reading or image-viewing tool) and check it against its plan row: clipped labels, misspelled text, wrong content. Retry once, then report.
7. **Never leave a broken image ref.** If an image fails, keep whatever was there before (or nothing) and say so in the report.
8. **Alt text describes what the image shows**, written from the plan row's purpose (or the diagram source), at least four words, never the heading alone, never the style-laden prompt.
9. **Do not touch the article's prose.** You insert image lines (and captions where the plan says so). Rewording text is someone else's job.

## Context discipline

Scripts write to disk and print short JSON. Never paste a whole long article into context when `scripts/slots.py` can give you the windows; read windows one at a time when analyzing. Never `cat` an image file; open it with a tool that shows you the image.

</essential_principles>

## Defaults

| Setting | Default | Notes |
| --- | --- | --- |
| Mode | `rhythm` for general posts; `mixed` when the article is technical (code fences, commands, APIs, architecture, numbers-heavy) | Say which one you picked and why in the plan's settings line |
| Interval | ~500 words | One body image per window; under 500 words, header only |
| Header | on | 16:9 illustration; goes in the frontmatter key sibling posts use for it (Jekyll `image:`, Hugo `images:`, Astro `heroImage`, ...), otherwise inline at the top |
| Style | ask (3-4 options) unless a saved profile exists for the project | Approving the header locks the descriptor |
| Illustration model | `gemini-3-pro-image-preview` | via `scripts/gen_image.py`; needs `GEMINI_API_KEY` |
| Captions | off, except charts (source + date read) | |
| Inline size | 1200px wide, JPEG q85 (rasters) / 2x PNG (diagrams, charts) | header kept at 2K |
| Output folder | detected convention, else same folder as the file | `scripts/detect_project.py` |

## Interactive vs automatic

Interactive is the default: ask only what blocks the plan, show the plan, iterate, wait for "go".

**Automatic** when the request says so ("use all the defaults", "just do it", "first choice", "pick randomly", "don't ask"). Then:
- At every choice point (mode, style option, lane option for an ambiguous slot) take the **first** option, or a **random** one if they said random.
- Still build the plan and still print it, but do not wait: execute immediately and report at the end.
- Everything else (read-back, no broken refs, alt rules) still applies.

## Workflow

### 1. Detect

```bash
python3 SKILL_DIR/scripts/detect_project.py <article.md>
```
Returns JSON: project type (jekyll/hugo/astro/eleventy/plain), image dir, URL prefix for refs, slug, whether the header goes to frontmatter, existing images in the article, saved style profiles found, and the work dir (`.article-images/` at the project root) where plans, sources and manifests live. Rules: `references/output.md`.

Then get the windows:
```bash
python3 SKILL_DIR/scripts/slots.py <article.md> --interval 500 > WORKDIR/<slug>.slots.json
```
Each window is ~N words with its heading, word range, a list of legal insertion slots (paragraph boundaries outside code fences, lists, tables, blockquotes, HTML blocks), and cheap signal counts (steps, numbers, comparisons, components, code). Print only the summary line; read the JSON in slices.

### 2. Settle what blocks the plan

Only ask what you cannot default (skip all of this in automatic mode, and skip anything the request already answered):
- **Style**, if there is no saved profile: offer 3-4 options from `references/style.md` presets, adapted to this article (each one line). Or let the user describe one or point at an image.
- **Mode**, only if it is genuinely unclear whether the article is technical.

Existing images in the article: the default is to **keep them** and plan around them. Replace only when asked ("replace the images", "redo the header").

### 3. Build the plan

Read `references/placement.md` for the mode you are in, `references/lanes.md` for lane rules. For each window, read the **whole window** (not just the text around one slot) and decide: does anything in it earn a diagram or chart? If yes, that lane, placed right after the passage that earned it. If no, an illustration (rhythm/mixed) or nothing (hunt).

Write the plan to `WORKDIR/<slug>.plan.json` (schema in `references/plan.md`) and show it as a table. Format and the edit vocabulary are in `references/plan.md`.

### 4. Iterate

User edits in plain language ("row 3 as a flowchart", "drop 5", "every 750 words", "warmer palette", "move 2 after the paragraph about caching"). Update the JSON, reprint only what changed plus the settings line. Repeat until "go".

### 5. Execute

In plan order, header first (its style descriptor locks the rest):
- **illustration**: `scripts/gen_image.py generate` with the style descriptor prepended. After the header, `scripts/gen_image.py style <header>` extracts the descriptor from the actual image if one was not already locked.
- **diagram**: write the source (`.mmd`, `.d2`, or `.svg`) into `WORKDIR/<slug>/`, render with `scripts/render_diagram.py`.
- **chart**: write the JSON spec into `WORKDIR/<slug>/`, render with `scripts/render_chart.py`.
- **screenshot**: insert nothing; list it in the report as a TODO for the human (or insert an HTML comment placeholder if the user asked for placeholders).

Read back each output (rule 6). Then:
```bash
python3 SKILL_DIR/scripts/insert_images.py WORKDIR/<slug>.plan.json
```
Inserts all refs bottom-up, writes the header into frontmatter if the project uses a frontmatter key for it, checks every ref resolves on disk and every alt passes, and writes the manifest `WORKDIR/<slug>.manifest.json`. It refuses to insert a row whose file is missing.

### 6. Report

Short: images inserted (row, lane, path), anything skipped or failed and why, screenshot TODOs, manifest path, total image-model calls. Offer to save the style as a named profile if it is new (`references/style.md`).

## Reference index (load on demand)

- `references/lanes.md`: lane table, signal-to-visual map, engine choice, chart and diagram rules.
- `references/placement.md`: rhythm, hunt, mixed, passage mode; window analysis; spacing.
- `references/style.md`: style presets, descriptor locking, palettes, theme files, saved profiles.
- `references/plan.md`: plan JSON schema, the table the user sees, edit vocabulary.
- `references/output.md`: project detection, naming, alt/caption rules, manifest, failure handling.

## Scripts

All in `SKILL_DIR/scripts/` (`SKILL_DIR` is the folder this file is in), Python 3, print JSON. Dependencies: `google-genai`, `Pillow`, `matplotlib`, `pyyaml`; diagrams use `npx @mermaid-js/mermaid-cli` (Mermaid), `d2` if installed ([d2lang.com](https://d2lang.com)), and Playwright (Python) for raw SVG. `render_diagram.py --check` reports which renderers are available. Only the illustration lane needs `GEMINI_API_KEY`. If it is not set, say so in the settings line and plan with the other lanes only (diagram, chart, screenshot, none); diagrams and charts need no API key. `ARTICLE_IMAGES_MODEL` and `ARTICLE_IMAGES_TEXT_MODEL` override the Gemini image and text models.
