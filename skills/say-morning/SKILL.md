---
name: say-morning
description: Generate FIFA kid avatar saying 早晨, random cartoon style.
version: 1.1.0
license: MIT
---

# Say Morning Avatar Generator

## When to Use

Use this skill when generating morning greeting cartoon avatars of kids wearing FIFA national football jerseys with a "早晨" speech bubble, or when the user invokes `/say-morning`.

Generate a 1:1 square (512x512) cartoon avatar featuring a 3-year-old chibi kid supporting a national football team from the FIFA Top 48, flashing a peace sign, with a cartoon speech bubble saying "早晨" (Good Morning). The character must look clearly cartoon, never photorealistic.

## Style Randomization

Each generation picks ONE style at random from these four (unless the user names a style):

1. **Chibi / super-deformed** — huge head, tiny body, big sparkly eyes, sticker look.
2. **Shojo manga** — soft delicate lines, huge glossy eyes with highlights, pastel colors, sparkles/flowers.
3. **Watercolor storybook** — soft painted edges, paper texture, gentle colors.
4. **Clay / felt stop-motion** — handmade polymer-clay/felt figure texture, craft background.

Tell the user which style was picked when delivering the image.

## Specifications

- **Engine**: your agent's image-generation tool. If none is available, an external image API such as Unorouter `gpt-image-2.5` (`https://api.unorouter.com/v1/images/generations`, key in `UNOROUTER_API_KEY` env) via `scripts/generate_avatar.py`.
- **Subject**: 3-year-old chibi anime kid (always use `chibi anime kid` in prompts to prevent safety filters). Chubby cheeks, joyful and authentic open smile. Gender randomized ~50/50 boy/girl unless specified.
- **Team Attire**: Randomly selected from FIFA Top 48 (or user-specified). Official national team jersey in accurate colors and crest, plus 1-2 themed accessories (flag hair tie, wristband, pin, or mini scarf).
- **Randomized Traits**: Guarantee unique combinations across runs: hair style, hair color, eye shape/color, distinct facial details (freckles, dimples, hair clips/bows).
- **Pose & Eye Direction**: Large expressive eyes looking toward viewer, hand flashing a clear peace sign (V-sign).
- **Speech Bubble**: Cartoon dialogue bubble containing crisp Chinese characters: `早晨`, and no other text.
- **Background & Lighting**: Clean, subtle patterns in team-complementary pastel tones; soft even lighting.
- **Output**: Square composition, crop/resize to 512x512 PNG, save locally (e.g. `./images/avatar_<team>_<timestamp>.png`).

## FIFA Top 48 Pool

Argentina, France, Spain, England, Brazil, Belgium, Netherlands, Portugal, Colombia, Italy, Uruguay, Croatia, Germany, Morocco, Japan, USA, Senegal, Iran, Denmark, Switzerland, Korea Republic, Austria, Australia, Ukraine, Turkey, Ecuador, Sweden, Wales, Poland, Hungary, Serbia, Egypt, Nigeria, Algeria, Qatar, Peru, Tunisia, Panama, Scotland, Canada, Czechia, Norway, Slovakia, Romania, Greece, Chile, Paraguay, Mali.

## Generation Script (external API route)

```bash
python3 scripts/generate_avatar.py [--team <team_name>] [--text 早晨] [--output <path>]
```

Requirements: Python 3, `Pillow`, and `UNOROUTER_API_KEY` exported in the environment.

## Mandatory Verification Workflow

1. Execute image generation.
2. Confirm image file exists on disk and size > 0.
3. Inspect image with your agent's vision tool / image read:
   - Verify the picked cartoon style (not photorealistic, not 3D CGI render).
   - Verify correct national jersey colors.
   - Verify peace sign hand pose.
   - Verify speech bubble clearly displays `早晨`.
   - Verify no watermarks or unwanted text.
   Re-roll once if the bubble text is wrong.
4. Deliver the image to the user (attach/show it) and name the style picked.

## Portability

Written agent-agnostic: any agent with image generation + vision tools can run
it; the bundled script covers the external-API route.
