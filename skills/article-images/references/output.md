# Output: where files go, how refs look, what gets checked

## Project detection (`detect_project.py`)

Detection learns from the posts around the article first and falls back to a per-generator default only when there is nothing to learn from.

**1. Observed convention (preferred).** The script reads up to 40 sibling markdown files (the article's folder, plus its parent when the folder is thin) and records:
- **Where their images live.** Each sibling's image folder becomes a template: the sibling's own slug becomes `{slug}` and a year segment becomes `{year}`. So `/images/2025/` across posts means "a folder per year", `/images/<post>/` means "a folder per post", `./cover.jpg` means "next to the article" (Hugo page bundles), and `../../assets/<post>/hero.jpg` means "an assets folder per post" (Astro). The most common template is filled in for this article. Absolute or relative refs: whichever the siblings mostly use.
- **Which frontmatter key holds the header image.** Any top-level key whose value is an image path counts, in three shapes: a single value (`heroImage: ...`, `featured_image: ...`, `cover = "..."`), a list (`images: [...]`), or a nested block (`image:` with `feature`/`teaser`/`thumb` children, `cover:` with `image:`). YAML (`---`) and TOML (`+++`) are both read and written. It needs 3 matching siblings (2 when there are fewer than 5 sibling posts). It also learns how the value is written: a site URL (`/images/x.jpg`), a path relative to the article (`../../assets/x.jpg`), or a bare path relative to some folder (`2026/x.jpg` under `images/`), and writes the new header the same way.

An absolute URL folder is mapped to disk through the generator's static folder: Hugo `static/` (or `assets/`), Astro `public/`, Eleventy the site root or `src/`, Jekyll the site root.

**2. Defaults, when siblings show no convention:**

| Project | Detected by | Image dir | Ref | Header |
| --- | --- | --- | --- | --- |
| Jekyll | `_config.yml` at a parent | `images/<year>/` if it exists, else `images/<slug>/` | `/images/.../<file>` | inline |
| Hugo | `hugo.toml` / `hugo.yaml` / `config.toml` at a parent | page bundle (`index.md`): same folder as the article; else `static/images/<slug>/` | relative for bundles; `/images/<slug>/<file>` otherwise | inline |
| Astro | `astro.config.*` | `public/images/<slug>/` | `/images/<slug>/<file>` | inline |
| Eleventy | `.eleventy.js` / `eleventy.config.*` | `src/images/<slug>/` when content is under `src/`, else `images/<slug>/` (the site's passthrough copy has to include it) | `/images/<slug>/<file>` | inline |
| Plain | none of the above | `images/<slug>/` if the folder has an `images/` dir, else the article's folder | relative | inline at the top |

The JSON's `why` list says which rule produced each choice. Repeat it in the plan's settings line so the user can correct it ("put images in assets/ instead", "header inline, not in frontmatter"): update `project` in the plan JSON and carry on.

## Naming

- Slug comes from the **filename** (date prefix stripped), not the title, capped at 50 characters, so a retitled post keeps its images.
- `<slug>-header.jpg`, `<slug>-body-<n>.jpg` for illustrations, `<slug>-body-<n>.png` for diagrams and charts.
- Never overwrite an existing file unless its row says `replaces`; otherwise bump the number.

## Work dir

`.article-images/` at the project root (a dot folder, so Jekyll and most static-site generators ignore it; add it to `.gitignore` if you don't want plans in the repo):
- `<slug>.slots.json`, `<slug>.plan.json`, `<slug>.manifest.json`
- `<slug>/` with diagram sources (`.mmd`, `.d2`, `.svg`), chart specs (`.json`) and full-size originals

## Alt text and captions

- Classify each image: **informative** (diagram, chart, explanatory illustration) gets alt describing what it shows; **decorative** (pure mood) still gets a short honest alt on blogs, since most themes do not support empty alt well; **complex** (dense diagram/chart) gets alt with the takeaway plus a caption.
- Alt: at least four words, not equal to the heading, none of the lazy words alone (image, picture, diagram, chart, figure, illustration, screenshot), no "image of". For diagrams and charts, write it from the source: what connects to what, which value is highest.
- Caption carries the takeaway or the source; alt carries the content; they do not repeat each other. Caption format: an italic line directly under the image: `*Source: ..., read 2026-10-24.*`

## Manifest

`insert_images.py` writes one entry per row: id, lane, file, ref, alt, caption, prompt or spec hash, source file, style descriptor, model, timestamp, status. It is what makes re-runs incremental, and what a later build or publishing step can read.

## Failure handling

- A row whose file is missing or zero bytes is not inserted; it is marked `failed` and reported.
- After insertion, every image ref in the article is checked against disk. A ref that does not resolve is reported (and, for refs this run added, removed).
- Image-model calls retry once on error. A diagram that fails to render gets one fix attempt on its source, then is reported with the source path so the human can fix it.
- Previously existing images are never deleted. `replaces` swaps the ref only; the old file stays.
