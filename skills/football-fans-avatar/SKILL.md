---
name: football-fans-avatar
description: Generate FIFA national football fan 2D cartoon avatars.
---

# Football Fans Avatar

Generate consistent, high-quality, 2D Miyazaki-style cartoon avatars of a chibi anime kid supporting national football teams from the FIFA Top 48.

## Mandatory Specifications

- **Engine / Model**: Use your agent's image-generation tool if it has one; otherwise Pollinations with model `black-forest-labs/flux.2-klein-4b` (API key from `.env` as `POLLINATIONS_API_KEY`).
- **Target Resolution**: 1:1 square, 512×512 pixels.
- **Team Selection**: Randomly select from current FIFA Top 48 teams unless explicitly specified.
- **Seeded Randomization**: If the engine supports seeds, append a unique random numeric seed (`seed=<random_int>`); otherwise vary the trait combination each run. Either way, guarantee non-duplicate trait combinations.

## Enhanced Prompt Construction Guidelines

### 1. Directional Gaze & Eye Angle (Q1: A)
Do not rely on abstract degree math like "15 degrees". Use concrete anatomical & spatial tokens:
- `"large expressive eyes looking away toward the character's left side (viewer's right), pupils distinctly shifted toward the left border of the eyes, subtle side-glance, three-quarter gaze, not looking directly at camera, off-center eye focus"`

### 2. Authentic Ghibli / Miyazaki Aesthetic (Q2: C)
Anchor both artistic medium and character lineage:
- `"classic 1980s-1990s Studio Ghibli cel animation, in the character design style of Mei from My Neighbor Totoro or Ponyo (girl), or Sosuke from Ponyo or Kanta from My Neighbor Totoro (boy), authentic Hayao Miyazaki watercolor and ink character art, traditional hand-drawn gouache background, flat cel shading, soft hand-inked lineart, matte paper texture finish, zero 3D digital gloss, no CGI plastic sheen"`

### 3. Trait Randomization & Character Specs
- **Subject**: chibi anime kid, chubby rosy cheeks, bright cheerful open smile. **Gender is randomized each run (boy or girl, ~50/50) unless the user specifies** — never default to always girl or always boy.
- **Randomized Traits**: Hair style — girl: pigtails, bob, buns, wavy shoulder-length, side ponytail; boy: short spiky, messy fringe, buzz-side crop, floppy mop, mini topknot. Hair color, eye color, distinct details (freckles, subtle dimples; girl: hair clips/ribbons; boy: cap worn backwards, sweatband, cheek flag sticker).
- **Attire**: Official national team jersey in accurate colors and crest, with 1-2 themed accessories (flag hair tie, mini wristband, scarf pin).
- **Background & Lighting**: Soft natural studio lighting, gentle diffused shadows. Clean, subtle muted geometric patterns in team-complementary pastel tones.
- **Negative Constraints**: `"no watermark, no logo, no signature, no text, no 3D render, no plastic skin, no centered direct camera stare, no distorted face"`

## Generation & Verification Workflow

1. **Construct Prompt**: Combine the enhanced gaze tokens, Ghibli character anchors, randomized traits, team details, and randomized seed (`seed=<random_int>`).
2. **Execute Generation**: Call your image-generation tool (or Pollinations `black-forest-labs/flux.2-klein-4b` with `POLLINATIONS_API_KEY` from `.env`), explicitly requesting a square 1:1 composition. If the result is not 512×512, center-crop/resize to 512×512 PNG before delivery.
3. **Save**: Save image bytes to `./images/<team_slug>_<timestamp>.png` (`chmod 644`).
4. **Mandatory Vision Verification** (your agent's vision tool / image read):
   - Inspect the downloaded image.
   - Confirm pupils and gaze are shifted toward the character's left / viewer's right (off-camera side glance), and the gender matches the randomized/specified choice for this run.
   - Confirm authentic 2D Ghibli/Miyazaki style (not glossy 3D/CGI).
   - Confirm accurate team jersey colors and zero watermarks.
   - *If gaze is staring the wrong way or dead-center at the camera, or a watermark is present, re-roll once with a different seed / changed traits and stronger direction tokens.*
5. **Display**: Attach/show the final PNG to the user with one short line naming the team and traits.

## Portability

Assumes the host agent has: an image-generation tool (or network access to Pollinations with an API key), a vision tool for verification, and a writable `./images/` directory.
