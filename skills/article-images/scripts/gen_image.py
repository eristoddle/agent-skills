#!/usr/bin/env python3
"""Image-model helper (Gemini). Three subcommands, all print JSON.

  generate --prompt TEXT --out PATH [--descriptor TEXT] [--aspect 16:9] [--size 2K]
           [--ref IMG ...] [--max-width 1200] [--quality 85] [--original PATH]
      Render one illustration. The descriptor (locked style) is prepended.
      --max-width 0 keeps full size (use for headers). --original also saves
      the untouched render (e.g. into the work dir).

  style IMG
      Read the visual style off an existing image: a 20-40 word, subject-free
      descriptor to prepend to later prompts.

  palette IMG [--n 6]
      Dominant colors of an image as hex, most common first.

Needs GEMINI_API_KEY. Models: ARTICLE_IMAGES_MODEL (default gemini-3-pro-image-preview),
ARTICLE_IMAGES_TEXT_MODEL (default gemini-2.5-flash).
"""
import argparse
import io
import json
import os
import sys
from pathlib import Path

IMAGE_MODEL = os.environ.get("ARTICLE_IMAGES_MODEL", "gemini-3-pro-image-preview")
TEXT_MODEL = os.environ.get("ARTICLE_IMAGES_TEXT_MODEL", "gemini-2.5-flash")

STYLE_PROMPT = (
    "You are an art director. Describe ONLY the visual style of this image: rendering style, "
    "artistic technique, color palette, mood, lighting, and atmosphere. Ignore its subject matter "
    "entirely. Output a single concise style descriptor (20-40 words) that can be prepended to any "
    "unrelated subject to produce a consistent aesthetic. Respond with ONLY the descriptor."
)


def client():
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit(json.dumps({"ok": False, "error": "GEMINI_API_KEY is not set"}))
    from google import genai
    return genai.Client(api_key=key)


def mime(path):
    return "image/png" if str(path).lower().endswith(".png") else "image/jpeg"


def save(img, out, max_width, quality):
    from PIL import Image
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if max_width and img.width > max_width:
        img = img.resize((max_width, int(img.height * max_width / img.width)), Image.Resampling.LANCZOS)
    if out.suffix.lower() == ".png":
        img.save(out, "PNG", optimize=True)
    else:
        if img.mode in ("RGBA", "LA", "P"):
            img = img.convert("RGB")
        img.save(out, "JPEG", quality=quality, optimize=True)
    return img.size


def cmd_generate(a):
    from google.genai import types
    from PIL import Image
    c = client()
    text = "Create an image. No text, letters, labels, logos or watermarks anywhere in the image.\n\n"
    if a.descriptor:
        text += f"Visual style (apply faithfully): {a.descriptor}\n\n"
    text += f"Subject and composition: {a.prompt}"
    contents = []
    for r in a.ref or []:
        contents.append(types.Part.from_bytes(data=Path(r).read_bytes(), mime_type=mime(r)))
    if a.ref:
        text += "\n\nMatch the rendering style of the reference image(s); do not copy their subject."
    contents.append(text)
    cfg = types.GenerateContentConfig(
        response_modalities=["TEXT", "IMAGE"],
        image_config=types.ImageConfig(aspect_ratio=a.aspect, image_size=a.size),
    )
    last_err = None
    for attempt in range(2):
        try:
            resp = c.models.generate_content(model=IMAGE_MODEL, contents=contents, config=cfg)
            img, note = None, ""
            for part in resp.parts or []:
                if getattr(part, "inline_data", None):
                    img = Image.open(io.BytesIO(part.inline_data.data)).copy()
                elif getattr(part, "text", None):
                    note += part.text.strip()
            if img is None:
                last_err = f"no image returned. {note[:200]}"
                continue
            if a.original:
                save(img, a.original, 0, 95)
            size = save(img, a.out, a.max_width, a.quality)
            print(json.dumps({"ok": True, "out": str(a.out), "size": size, "model": IMAGE_MODEL,
                              "attempts": attempt + 1}))
            return
        except Exception as e:  # network / quota / safety
            last_err = str(e)[:300]
    print(json.dumps({"ok": False, "error": last_err, "model": IMAGE_MODEL}))
    sys.exit(1)


def cmd_style(a):
    from google.genai import types
    c = client()
    resp = c.models.generate_content(
        model=TEXT_MODEL,
        contents=[types.Part.from_bytes(data=Path(a.image).read_bytes(), mime_type=mime(a.image)), STYLE_PROMPT],
    )
    print(json.dumps({"ok": True, "descriptor": (resp.text or "").strip(), "model": TEXT_MODEL}))


def cmd_palette(a):
    from PIL import Image
    img = Image.open(a.image).convert("RGB")
    img.thumbnail((200, 200))
    q = img.quantize(colors=a.n, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[: a.n * 3]
    counts = sorted(q.getcolors(), reverse=True)
    out = []
    for count, idx in counts:
        r, g, b = pal[idx * 3: idx * 3 + 3]
        lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
        out.append({"hex": f"#{r:02x}{g:02x}{b:02x}", "share": round(count / (img.width * img.height), 3),
                    "luminance": round(lum / 255, 2)})
    print(json.dumps({"ok": True, "colors": out}))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate")
    g.add_argument("--prompt", required=True)
    g.add_argument("--out", required=True)
    g.add_argument("--descriptor")
    g.add_argument("--aspect", default="16:9")
    g.add_argument("--size", default="2K")
    g.add_argument("--ref", action="append")
    g.add_argument("--max-width", type=int, default=1200)
    g.add_argument("--quality", type=int, default=85)
    g.add_argument("--original")
    s = sub.add_parser("style")
    s.add_argument("image")
    p = sub.add_parser("palette")
    p.add_argument("image")
    p.add_argument("--n", type=int, default=6)
    a = ap.parse_args()
    {"generate": cmd_generate, "style": cmd_style, "palette": cmd_palette}[a.cmd](a)


if __name__ == "__main__":
    main()
