---
name: pet-tag-avatar
description: Manga baby pet avatar with huge silver ID tag showing a name, chibi style.
version: 1.1.0
license: MIT
---

# Pet Tag Avatar

Generate a 1:1 square (512x512) baby pet avatar wearing a collar with a huge
rectangular polished silver ID tag engraved with a user-provided name.

## When to Use

When the user asks for a pet avatar / ID-tag avatar, or invokes this skill.
Ask for the tag name if not provided.

## Specifications

- **Default style**: Chibi / super-deformed — huge head, tiny body, big
  sparkly eyes, sticker look — unless the user names another style.
- **Pet**: random pick from cat, dog, mouse, dragon, hamster, rabbit, fish,
  bird, unless the user specifies.
- **Tag**: huge rectangular polished silver collar ID tag, exact user-provided
  name in large bold dark text, clearly legible, correctly spelled.
- **Pose**: three-quarter head turn, side-glance (not direct stare).
- **Art**: Japanese manga/anime clean line art, vibrant warm colors, soft
  cell shading, pastel gradient background (peach/mint/lavender/cream).
- **Negatives**: no watermark, logo, signature, extra text, distorted
  lettering, direct stare, 3D CGI, photorealistic human look.
- **Engine**: your agent's image-generation tool. If none is available, an
  external image API (e.g. Pollinations flux with API key in env).
- **Output**: square composition, crop/resize to 512x512 PNG, save locally
  (e.g. `./images/baby_pet_<name>_<timestamp>.png`).

## Verification

Inspect the result with your agent's vision tool / image read: species,
chibi style, tag name legible and correctly spelled, side-glance, no
watermark. Re-roll once if the name is misspelled or the gaze is dead-center.
Deliver the image to the user (attach/show it) with one short line.

## Portability

Written agent-agnostic: any agent with image generation + vision tools can
run it.
