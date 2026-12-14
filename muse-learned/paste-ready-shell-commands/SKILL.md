---
name: paste-ready-shell-commands
description: "Write short bash or PowerShell blocks the user can paste verbatim into a shell on their own machine to install, configure or check something, with the right user, tools and values baked in."
version: 1.0.0
license: MIT
---

# Paste-Ready Shell Commands

## Assume the block is pasted whole

- Treat every command block for the user's own machine as text they will paste verbatim into whatever shell is already open, possibly as the wrong user or in the wrong directory.

- Put every critical precondition inside the block itself, never only in prose above it, because prose above the block is what gets skipped when pasting.

- Open a user-scoped block with a guard inside the block that prints the actual user and stops the rest of the block when it is not the expected user, for example an `if` wrapper in bash testing `id -un`, or the equivalent `if` wrapper in PowerShell testing `$env:USERNAME`.

- Change into the expected directory inside the block, or guard on the current directory the same way, when relative paths in the block depend on where the user is standing.

- Never rely on a bare `whoami` line or a failing test on its own line to stop a pasted block, because an interactive shell keeps executing the following pasted lines.

- Avoid `exit` as the guard in an interactive paste, because it closes the user's shell instead of just skipping the block.

- State the expected user and host in the guard message itself, with the one action that fixes it, such as leaving a root shell and pasting again.

## Use only tools the machine is known to have

- Check what the target machine actually has before choosing the implementation language, and never assume Python or `jq` is present just because it is present on your own machine.

- Prefer a pure bash or pure PowerShell solution with a heredoc or here-string when the user asks for one, or when the values are already known and can be hardcoded.

- Hardcode the values the user gave into the block and keep it as short as the task allows, instead of leaving placeholders or variables at the top for the user to edit.

- Say in one line before the block whether it overwrites a file or merges into it, and repeat that as a comment at the top of the block, because a heredoc write silently discards existing config.

- Keep bash compatible with the version the user named, and keep PowerShell compatible with both Windows PowerShell 5.1 and PowerShell 7 when the user may run either.

- Use a quoted bash heredoc or a single-quoted PowerShell here-string for literal JSON, so dollar signs in keys such as `$schema` are not expanded.

- Put the closing marker of a PowerShell here-string at column zero, and write pure ASCII config with an ASCII encoding so Windows PowerShell 5.1 does not add a byte order mark.

## Validate before sending

- Validate any embedded JSON or other structured text locally before sending the block, and say it was validated only when you actually ran that check.

- Re-check field nesting when editing a block the user pasted back, because a merged fragment such as a settings key followed by a limit key is invalid JSON even when each fragment looked right alone.

- End the block with the verification command that proves the result, such as listing models or printing a version, so the pasted output answers the next question without another round trip.

## Ask for output that cannot leak secrets

- Name the exact commands whose output you want back, instead of asking for terminal output in general.

- Warn against pasting output that expands secrets, such as an expanded compose config, a full environment dump or a config file containing keys, and ask for the specific lines that settle the question instead.

- Flag it once and advise rotation when pasted output does contain real keys, and never repeat the values back.
