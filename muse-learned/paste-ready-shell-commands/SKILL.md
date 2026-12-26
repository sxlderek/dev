---
name: paste-ready-shell-commands
description: "Write any command, one-liner, batch file or short script for the user's own machine, in bash, PowerShell or cmd.exe, that they will paste or run verbatim to install, configure, check or fix something, even in a short answer, wrapped in one guarded compound statement that checks the user and host inside the block and never as a bare whoami line followed by unguarded commands."
version: 1.3.0
license: MIT
---

# Paste-Ready Shell Commands

## Assume the block is pasted whole

- Treat every command block for the user's own machine as text they will paste verbatim into whatever shell is already open, possibly as the wrong user or in the wrong directory, and put every critical precondition inside the block itself rather than in prose above it, because prose is what gets skipped when pasting. Short and trivial looking blocks get no exception, because a two line kill process and update block pasted in the wrong shell still kills the wrong thing.

- Wrap the whole block in one compound statement so it runs as a unit, such as an `if` and `else` enclosing every line, a PowerShell script block invoked with `& { ... }`, or a bash subshell. Guard inside it on the user, testing `id -un` in bash or `$env:USERNAME` in PowerShell, change into the expected directory or guard on it, and print the expected and actual user, host, directory and session values with the one action that fixes a mismatch, such as leaving a root shell and pasting again. Never use a bare test joined to a brace block as the guard, such as a session type test followed by `&& { ... }`, because a failed test then prints nothing at all and reads as a broken command. Remember that a root shell reached through sudo usually loses session variables such as the session type, so an empty session variable in a root shell says nothing about whether the desktop session is Wayland or X11, and the mismatch message should name the root shell as the likely cause when the user is root.

- Never rely on a bare `whoami` line, a failing test on its own line, or a top level `return`, `break` or `continue` after a stop message to stop a pasted block. An interactive shell keeps executing the following pasted lines, including the writes the guard was meant to prevent, which is how a short install block with a bare `whoami` still runs its sudo step as whoever pasted it. Avoid `exit` for the opposite reason, because it closes the user's shell, and never put it as the first line of a block whose remaining lines are meant for the shell underneath. Tell the user in prose to leave the root shell first, then give the block for the normal user.

- Name the target host in the first comment even for a one-liner, and guard on the hostname inside the block when the command only makes sense on a remote server. A server path pasted into a local shell fails confusingly, and a server command pasted locally can succeed in the wrong place.

- Define every variable a block uses inside that same block. Never rely on a variable set by an earlier block or an earlier paste in the same session, because the user may paste only part of a block, open a new shell, or run the blocks in a different order.

## Match the shell that is actually open

- Write for the shell the user is most likely standing in, and name that shell in the block's first comment when the block is long enough to carry one, because a block labelled for one shell still gets pasted into another.

- Never send a cmd.exe built-in such as `mklink` bare into PowerShell, where it is not recognized. Give the native PowerShell command first, or wrap it as `cmd /c mklink ...` so it works from either shell.

- Remember that PowerShell aliases shadow external programs of the same name, so a `pwd.bat` on the path does not run as `pwd` until the alias is removed or the file is renamed. Say which name actually invokes a script you hand over.

- Treat cmd.exe pseudo-variables such as `%CD%` as values only cmd.exe expands, never as environment variables a child process can read. Pass `"%CD%"` as an argument instead of reading it from the environment in Python or PowerShell.

- Parse combined short flags when emulating a Unix tool, so `-LP` works as well as `-L` and `-P`, and state which flag wins when they conflict. Test the parser against the combined forms before sending.

## Use only tools the machine is known to have

- Check what the target machine actually has before choosing the implementation language, and never assume Python or `jq` is present just because it is present on your own machine.

- Prefer a pure bash or pure PowerShell solution with a heredoc or here-string when the user asks for one, or when the values are already known and can be hardcoded.

- Hardcode the values the user gave into the block and keep it as short as the task allows, instead of leaving placeholders or variables at the top for the user to edit.

- Say in one line before the block whether it overwrites a file or merges into it, and repeat that as a comment at the top of the block, because a heredoc write silently discards existing config.

- Keep bash compatible with the version the user named, and keep PowerShell compatible with both Windows PowerShell 5.1 and PowerShell 7 when the user may run either.

- Use a quoted bash heredoc or a single-quoted PowerShell here-string for literal JSON, so dollar signs in keys such as `$schema` are not expanded.

- Put the closing marker of a PowerShell here-string at column zero, and write pure ASCII config with an ASCII encoding so Windows PowerShell 5.1 does not add a byte order mark.

## Validate before sending

- Validate any embedded JSON or other structured text locally with `muse.exec` before sending the block, and say it was validated only when you actually ran that check.

- Copy an exact configuration string the user must reproduce, such as a filename encoded host and key or a connection string, from the vendor documentation character for character, including required fields and trailing delimiters. A near miss is often ignored silently rather than rejected, so the user sees a working program on the wrong server and no error to report.

- Verify a disable or config mechanism against the version actually installed before putting it in a block. A legacy marker file or setting can be ignored by the current release while looking correct.

- Verify the exact package name, binary, background service, config locations and shell startup PATH lines for the named major version from the official documentation before writing an uninstall or cleanup block. A major version can rename its package, add a background service and add a PATH line to a shell startup file, so a removal block built from the previous version can delete the config while leaving the new binary installed and running. Prefer the built in uninstall command when one exists, send its dry run and the install method inventory as the check block first, and end the removal block by verifying the binary is gone from the path and the service is stopped rather than trusting the package manager exit code.

- Count every reference to a changed name before proposing a search and replace patch, including sub-namespaces and helper classes. Patching the obvious occurrences leaves the rest fatal.

- Re-check field nesting when editing a block the user pasted back, because a merged fragment such as a settings key followed by a limit key is invalid JSON even when each fragment looked right alone.

- End the block with the verification that proves the result, such as listing models, printing a version, or reading back each changed value and comparing it with the expected value. Print a success line only when that comparison passes, because an unconditional success line prints even when an earlier write failed in a shell that was not elevated. Set the shell to stop on error inside the compound block and check the exit code of native commands explicitly.

- Never suppress stderr on a state-changing command the user pastes, such as `systemctl disable --now ... 2>/dev/null`, because the hidden error is the difference between done and silently still running. Suppress it only on read-only probes where a missing item is an expected answer, and even then prefer printing that answer.

- Label every line of diagnostic output with the item it describes, for example by looping and echoing each unit name beside its state, because an unlabeled positional list forces the user and you to count lines to map results back to inputs.

- Treat empty output from a search pattern as unproven, never as a false or off result, because a guessed config key or a pattern that cannot match also prints nothing. Check the pattern against the real file structure first, or print the whole relevant section so the answer is visible either way.

- Keep destructive steps out of a check block. A purge, move-then-delete, change plus verification print plus restart, or reboot pasted in the same block as its own check runs before the user can read the check result, so send the check first and the destructive block only after its output confirms the precondition.

- Search later scripts and snippets for the old name whenever an earlier step renames an executable, a path or a setting. A follow-up script that still launches the pre-rename name fails on exactly the machines where the earlier fix was applied.

- Verify platform semantics before claiming what a command returns, especially path resolution, link targets and current-directory APIs, where a plausible call can silently return the logical path or nothing. When you cannot test on the user's operating system, label the block untested there and give the expected output for their exact case so a wrong result is obvious.

- Verify how a long-running copy or sync command actually stops and resumes before advising an interrupt, because one interrupt can mean reconnect and continue rather than stop. Confirm the stop keystrokes, and prove a rerun is idempotent with its dry-run mode and skipped count, before telling the user to interrupt and rerun.

## Ask for output that cannot leak secrets

- Name the exact commands whose output you want back, instead of asking for terminal output in general.

- Treat a partial paste as partial evidence. When the user sends only the tail of a block's output, ask for the missing lines or send a short read-only check of the values that matter, instead of calling the phase clean from a success line that may print unconditionally.

- Warn against pasting output that expands secrets, such as an expanded compose config, a full environment dump or a config file containing keys, and ask for the specific lines that settle the question instead.

- Flag it once and advise rotation when pasted output does contain real keys, and never repeat the values back.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Offer a merge version only when preserving existing config matters, because the short overwrite block is easier to paste and audit.

- Split a long install into a check block and an install block when a precondition such as CPU features or an existing runtime decides whether the install can work at all.
