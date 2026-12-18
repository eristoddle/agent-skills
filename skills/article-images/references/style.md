# Style

## How consistency works

Two mechanisms, used together:
1. **Locked style descriptor** for illustrations. A 20-40 word description of rendering technique, palette, lighting and mood with **no subject**, prepended to every illustration prompt. It comes from the approved header: once the header exists, `gen_image.py style <header file>` reads the style off the actual image ("the concept is what we asked for, the image is what we got"). Optionally also pass the header as a reference image (`--ref`) on later calls; the descriptor is the part that reliably works, the reference is a bonus.
2. **Palette** for diagrams and charts: 5-7 hex colors (background, surface, text, muted, accent, plus 1-2 secondary). `render_chart.py` and `render_diagram.py` read it from the profile, so charts and diagrams match the illustrations.

When there is no profile, derive the palette from the header too: `gen_image.py palette <header file>` returns dominant colors; pick accent/background from those and show them in the settings line.

## Style presets (offer 3-4, adapted to the article)

Offer as one line each, numbered, first one being your pick for this article. These are starting points; rewrite them for the topic.

1. **Editorial flat illustration**: flat vector shapes, limited palette of 4-5 colors, subtle paper grain, generous negative space, soft directional light.
2. **Isometric tech**: clean isometric 3D objects, soft pastel palette with one saturated accent, studio lighting, white or very light background.
3. **Retro print / risograph**: two or three ink colors with misregistration, halftone texture, bold silhouettes, warm off-white paper.
4. **Ink and watercolor sketch**: loose ink linework, watercolor washes, muted earth tones, hand-drawn feel.
5. **Dark neon schematic**: deep navy background, glowing cyan and magenta line art, blueprint-like, high contrast.
6. **Painterly concept art**: textured digital painting, dramatic lighting, cinematic composition, rich but controlled palette.
7. **Paper cutout / collage**: layered cut paper with soft shadows, tactile, playful, bright primaries.

Users can also describe a style in their own words or point at an existing image ("match the header of my last post"); run `gen_image.py style` on that image.

## Saved profiles

A profile is a small markdown file with YAML frontmatter:

```markdown
---
name: white-coral-editorial-flat
descriptor: "<20-40 word style descriptor>"
palette:
  background: "#ffffff"
  surface: "#f5f5f4"
  text: "#1c1917"
  muted: "#a8a29e"
  accent: "#e4572e"
  secondary: ["#2e86ab", "#f2c14e"]
font: "system-ui"
reference_images: [images/2026/some-header.jpg]
model: gemini-3-pro-image-preview
---
Notes: anything else (no people, always a single object, etc.)
```

Optional keys: `border` (diagram node borders, defaults to accent), `mermaid_look: handDrawn` (sketchy Mermaid rendering for cartoon or hand-drawn styles), `diagram_font`.

**Name profiles by what they look like, not where they were used**: palette plus rendering, e.g. `dark-navy-cyan-orange-holographic-3d`, `cream-olive-copper-retro-cartoon-handdrawn`. The filename is the name. Where it was first used goes in the notes. Variety is the point: a site can have many profiles, and a new post can pick any of them or make a new one.

Where they live (checked in this order; `detect_project.py` reports what it finds):
1. `<project root>/.article-images/styles/*.md` (this project)
2. `SKILL_DIR/styles/*.md` (shared across projects)

New profiles are saved to the project (option 1), only after the user agrees. If a project has exactly one profile, use it without asking; mention it in the settings line.

## Theme files

`render_diagram.py` and `render_chart.py` take `--profile <file>` and build their themes from the palette:
- Mermaid: `themeVariables` (primaryColor = surface, primaryBorderColor = accent, lineColor = muted, primaryTextColor = text, background).
- D2: closest built-in theme (light or dark by background luminance); the palette is applied through style classes when the source uses them.
- matplotlib: background, text, grid in muted, highlight bar in accent, the rest in muted/secondary.
