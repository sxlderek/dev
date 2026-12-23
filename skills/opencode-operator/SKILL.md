---
name: opencode-operator
description: Install and set up Operator Memory (aerovato/operator-memory) for OpenCode, including pre-answered User Partition Express setup defaults. Triggers - install operator, operator memory, operator-helper, user-init, project-init.
version: 1.0.0
---

# OpenCode Operator Setup

Install and configure [Operator Memory](https://github.com/aerovato/operator-memory)
(the self-improving context engine for coding agents) on OpenCode.

## Install

1. Helper CLI (npm global):

   ```sh
   npm install --global @aerovato/operator-helper
   ```

2. OpenCode plugin. The helper's own installer needs `opencode` on PATH of the
   shell it spawns:

   ```sh
   operator-helper install opencode
   ```

   If it fails with `Could not run opencode: NotFound`, install the plugin
   manually:

   ```sh
   cd ~/.config/opencode
   npm install @aerovato/operator-opencode-v2@latest
   ```

   The config entry (`"plugins": ["@aerovato/operator-opencode-v2@latest"]`) may
   already exist with the package missing from node_modules - `opencode plugin
   add ...` alone is not enough; run npm install.

3. Verify:

   ```sh
   opencode plugin list   # shows aerovato.operator-memory
   operator-helper memory check
   operator-helper preamble   # renders the Operator preamble
   ```

4. Restart OpenCode so the plugin loads.

## Partitions

| Partition | Location | Init |
|---|---|---|
| User (global) | `~/.operator/user/` | `/operator:user-init` (or `operator-helper user init`) |
| Project Private | `.operator/` | `/operator:project-init` (or `operator-helper project init`) |
| Project Shared | `.operator-shared/` | included in project-init |

The helper init commands print a guided setup for the agent to follow
(assess templates, interview the user, fill `operator.md`, build `catalog.md`).

## User Partition Express defaults

When running the user-init interview, apply these pre-answered defaults; only
ask about topics they do not cover:

- Setup mode: **Express**
- Existing cross-project doctrine to import: **None**
- Programming background: **Hobbyist / power user** (Windows 11, scoop, Git
  Bash; heavy multi-harness user; agent carries the implementation weight)
- Communication style: **Terse, result-first** (tables/bullets, no preamble or
  closers, structured questions when options exist)
- Autonomy: **High** - execute end-to-end; pause only for destructive or
  irreversible actions (publishing, deleting data, spending money)
- Plans: **No upfront plans** - do the work, summarize after if non-trivial
- Explanations: **Result-first** - explain only when asked or non-obvious
- Git commits: **Only on explicit request** - leave changes staged/unstaged
- Public publishing: confirm target and content once before pushing
- Testing/verification: **Verify when practical** - run what can be run,
  report verified vs. not, never claim success on unverified work
- Default stack: **none recorded** (varies per project)
- Skills port to User Partition: **skip** unless the user asks (harness-bound
  skills stay in the harness skills folder)

After the interview, write `operator.md` and a clean `catalog.md` (remove seed
placeholder examples), then confirm with `operator-helper user status`.

## Notes

- Project init on a non-git directory warns about git tracking; harmless.
- Run user-init once per machine; project-init once per project.
