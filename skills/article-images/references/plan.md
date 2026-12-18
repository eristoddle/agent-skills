# The plan

## JSON (`WORKDIR/<slug>.plan.json`)

```json
{
  "article": "/abs/path/post.md",
  "slug": "my-post",
  "mode": "mixed",
  "interval": 500,
  "auto": false,
  "project": { "...": "output of detect_project.py" },
  "style": {
    "profile": "/abs/path/profile.md or null",
    "descriptor": "flat vector shapes, limited palette ...",
    "palette": { "background": "#fff", "text": "#111", "muted": "#999", "accent": "#e4572e" }
  },
  "rows": [
    {
      "id": 0,
      "kind": "header",
      "lane": "illustration",
      "slot": null,
      "purpose": "Card image: the post's central metaphor",
      "prompt": "A single lighthouse made of stacked server racks ...",
      "aspect": "16:9",
      "alt": "A lighthouse built from server racks shining over a dark sea of data",
      "caption": null,
      "file": "images/2026/my-post-header.jpg",
      "source_file": null,
      "replaces": null,
      "status": "planned"
    },
    {
      "id": 1,
      "kind": "body",
      "lane": "diagram",
      "slot": 7,
      "after": "Each request first hits the cache ...",
      "purpose": "Show the request path: cache, queue, worker, store",
      "spec": "flowchart LR\n  A[Request] --> B{Cache hit?} ...",
      "renderer": "mermaid",
      "alt": "Flowchart of a request checking the cache, then queueing to a worker that writes to the store",
      "caption": null,
      "file": "images/2026/my-post-body-1.png",
      "source_file": ".article-images/my-post/body-1.mmd",
      "status": "planned"
    }
  ]
}
```

- `slot` is the slot index from `slots.py`; `after` is the quoted start of the paragraph it follows, so a human can check it.
- `file` is relative to the project root. `insert_images.py` computes the ref URL from `project.url_prefix`.
- `status` moves `planned` → `generated` → `inserted`, or `failed` with a `reason`. Re-runs regenerate only rows that are `planned` or whose prompt/spec changed (the manifest stores a hash).
- `lane: screenshot` rows have no file; they become report TODOs (or an HTML comment if `placeholder: true`).

## What the user sees

```
Settings: mixed (technical: 6 code fences, latency numbers) · ~500 words · style: Editorial flat (locked from header) · palette #e4572e on white · out: images/2026/ (Jekyll) · 5 images

| # | Where (after...)              | Lane         | What it shows                                  |
|---|-------------------------------|--------------|------------------------------------------------|
| 0 | header                        | illustration | lighthouse of server racks over a data sea     |
| 1 | "Each request first hits..."  | diagram      | request path: cache → queue → worker → store   |
| 2 | "We measured p95 at..."       | chart        | p95 latency before/after, 3 configs (source: article) |
| 3 | "It felt like bailing..."     | illustration | a tiny boat bailing water with a coffee mug   |
| - | "Open Settings > API..."      | screenshot   | TODO for you: the API key screen               |

Prompts and alt text: say "show prompts" or "show row 2".
```

Keep the table to these columns. Prompts, specs and alt text are shown on request, or all at once if the user asks for the full plan.

## Edit vocabulary (examples, not a grammar)

- "row 3 as a flowchart" / "make 2 a bar chart" → change lane, rebuild spec
- "drop 4", "no header", "add one after the paragraph about X"
- "move 2 after 'We measured...'"
- "every 750 words", "hunt mode", "only diagrams"
- "different style", "option 3", "warmer", "darker palette"
- "show prompts", "show row 1", "rewrite the prompt for 3: <text>"
- "use defaults from here", "go"
