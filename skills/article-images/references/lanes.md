# Lanes: what kind of image, and what makes it

## The decision test

If the reader has to **read text** or **trust numbers** in the image, render it from code. If the reader only needs to **feel** or **recognize** something, use an image model.

## Lane table

| Lane | Engine | Use for | Never for |
| --- | --- | --- | --- |
| `illustration` | image model (`gen_image.py`) | header, mood, metaphor, analogy, story beat, concept | anything with labels, numbers, code, UI |
| `diagram` | Mermaid / D2 / hand-authored SVG (`render_diagram.py`) | process, flow, architecture, layers, hierarchy, timeline, cycle, before/after | decoration; a diagram that restates one sentence |
| `chart` | matplotlib from a JSON spec (`render_chart.py`) | real numbers: prices, benchmarks, counts, trends, comparisons of quantities | numbers you would have to invent |
| `screenshot` | a human | real product UI, "click Settings > ..." steps | never generated, never faked |
| `none` | leave it | code (stays a fence), comparisons that are already a markdown table, short lists | |

## Signal to visual

| Signal in the passage | Lane and form |
| --- | --- |
| Ordered steps, "first / then / finally", numbered lists, pipelines | diagram: flowchart (Mermaid `flowchart LR` or `TD`) |
| Components, services, layers, "talks to", "sits on top of", "calls" | diagram: architecture (D2 for nesting/containers; Mermaid for simple) |
| Request/response between actors over time | diagram: Mermaid `sequenceDiagram` |
| Hierarchy, taxonomy, "types of" | diagram: tree or Mermaid `mindmap` |
| Version history, dates in order | diagram: Mermaid `timeline` |
| Feedback loops, cycles | diagram: cycle (SVG or Mermaid) |
| Before/after, old way vs new way | diagram: side-by-side (SVG) |
| Three or more numbers close together (prices, %, ms, tokens, counts) | chart: bars / hbars / line / grouped |
| X vs Y across several attributes | `none` (markdown table) unless there are numbers worth a chart |
| Metaphor or analogy ("like a librarian who...") | illustration: conceptual |
| Emotional beat, failure story, the "3am and it broke" moment | illustration: scene |
| UI instructions | screenshot (human TODO) |
| Code block | `none` |

## When a window earns a technical lane

Earned means all three:
1. The passage describes something with **structure or quantity** (steps, parts, relations, numbers).
2. A picture would let the reader see it **faster than rereading the prose**. A diagram earns its place by showing a mechanism the prose cannot state in one sentence.
3. You can build it **from what the article says** (or a source you name). No inventing nodes or numbers.

If any fails, it is not earned. Fall back to an illustration (rhythm/mixed) or nothing (hunt).

## Diagram rules

- Prefer Mermaid (renders anywhere, and the source is readable). Use D2 when there is nesting or containers and `d2` is installed. Hand-write SVG for things neither does well: side-by-side comparisons, anatomy/annotated layouts, stat callouts.
- Labels use the article's own words. Five to twelve nodes; past twelve, split or simplify.
- Apply the profile's theme (`references/style.md`): Mermaid via the generated `mermaid-config.json`, D2 via `--theme`, SVG via the palette tokens.
- Hand-written SVG: set `viewBox`, explicit `width`/`height`, system-ui or monospace font, no gradients unless the profile has one, no drop shadows, no emoji.
- Keep the source next to its render in `WORKDIR/<slug>/` so edits are text edits.

## Chart rules

- Spec format is in `scripts/render_chart.py --help`. `source` is required; the script refuses without it.
- Highlight one entry (the one the passage is about) in the accent color, the rest muted. A chart should argue a point.
- Data comes from the article text, or from a source you fetch and name. If the article says "about 3x faster" with no numbers, that is not chart material.
- Caption: `*Source: <source>, read <YYYY-MM-DD>.*` under the image.

## Illustration rules

- No text, no watermarks, no logos, no UI chrome (image models misspell and fabricate).
- One subject, one idea. The prompt names subject, composition, and the locked style descriptor; nothing about camera brands or lens jargon.
- Header: 16:9. Inline: 16:9 by default, 1:1 or 4:3 if the plan row says so.
- Avoid photoreal stock-photo people. Decorative images near core content hurt comprehension; keep illustrations about the idea, not generic "person at laptop".
