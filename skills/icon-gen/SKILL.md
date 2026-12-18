---
name: icon-gen
description: "icon-gen: generate an app icon from a prompt and export full Android/iOS/favicon icon sets. Trigger: icon-gen <prompt> (optional style word: flat, gradient, minimal-line, 3d-glossy, pixel, neon-dark, monochrome, mascot, letter). Default style: mascot."
version: 1.0.0
license: MIT
---

# icon-gen

Wrapper: AI icon generation + deterministic icon-set export
(bundled `scripts/icon_generator.py`, Pillow; from
anhao/icon-generator-skill, MIT, see LICENSE-icon-generator).

## Trigger

`icon-gen <prompt>` — e.g. `icon-gen image bed`, `icon-gen neon-dark music player`.
If prompt starts with a style word (flat, gradient, minimal-line,
3d-glossy, pixel, neon-dark, monochrome, mascot, letter), use that
style; otherwise **mascot style by default**.

## Workflow

1. Generate square icon artwork with the agent's icon/image generation
   tool (surface: app). Prompt template:
   "<subject> app icon, <style> style: <style description>".
   Style descriptions:
   - mascot (default): cute smiling kawaii mascot character holding /
     embodying the subject, cheerful cartoon
   - flat: flat design, solid colors, no gradients, clean vector
   - gradient: modern gradient, friendly flat shapes
   - minimal-line: thin elegant outline, black on white, negative space
   - 3d-glossy: puffy 3D render, shiny plastic, vibrant
   - pixel: retro 16-bit pixel art, chunky pixels, limited palette
   - neon-dark: glowing neon outline on dark navy/black, cyan/magenta
   - monochrome: single-color black/white silhouette, bold shapes
   - letter: bold letter monogram combined with subject symbol
2. View/verify the generated image (subject recognizable, no stray text
   unless letter style).
3. Convert to 1024x1024 PNG (Pillow). Also make favicon.ico +
   favicon PNGs 16/32/48/180/192/512.
4. Export sets:
   `python3 scripts/icon_generator.py <icon-1024.png> -o <out>/icon-sets --android-adaptive --extra-sizes 256 384`
   (Android mipmap/adaptive/Play Store 512, iOS AppIcon.appiconset).
5. Zip 1024 PNG + favicons + icon-sets. Deliver: show the icon image,
   attach/link the zip, name the style used.
6. Multiple styles requested: one generation per style (respect any
   per-response generation limit; state how many remain).

## Notes

- Requires Pillow (`python3 -m pip install 'Pillow>=10.0.0'`).
- Never overwrite an existing icon set without asking; use a new
  output directory per subject/style.
