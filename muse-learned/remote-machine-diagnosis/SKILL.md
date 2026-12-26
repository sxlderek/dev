---
name: remote-machine-diagnosis
description: "Diagnose a slow or misbehaving machine, a failed SSH, TLS or API access check, or a stalled sync, or walk through a GUI fix on the user's machine, from screenshots, benchmarks and pasted output, checking your own client, vantage point, the exact desktop and app in front of them and the decisive fact before asking the user to change their server."
version: 1.5.0
license: MIT
---

# Remote Machine Diagnosis

## Check the decisive fact before the first answer

- Compare a measured number against the hard ceiling and the rated specification before naming a category. A sequential speed above the SATA III ceiling of about 550 MB/s cannot be a SATA result, and a result at a third of the drive rating points at the path between the drive and the operating system rather than at wear.

- Identify the exact component instance a version, driver or setting belongs to before recommending an update to it. A storage controller with no drives attached can carry the same vendor and product family name as the controller the boot drive actually sits behind, and updating the first one is a no-op for the second.

- Trace the direction of flow before recommending a change for cost or speed. Name where the bytes start, where they end, and which leg is billed or bottlenecked, because swapping the origin of a download does not change the cost of the leg that delivers it to the client.

- Distinguish a cumulative counter from a current rate, and a blank field from a zero or disabled value. Cumulative CPU time ranks long-lived processes rather than current load, and an empty property usually means the layer in between does not report it.

- State which single reading would settle the diagnosis, and ask for that reading by name. A link width, a buffer status line or a device instance identifier decides between causes that otherwise look identical in a benchmark.

- Verify a version specific configuration path exists before telling the user to read or edit it, and list the candidate locations in the same check when the path moved between releases. Treat a user report that the file is missing as an observation to check, covering the wrong directory, the wrong user and a search that never looked in the right place, rather than proof the distribution moved it. Do not invent a migration story, such as a new login manager or a relocated vendor directory, to explain a missing file you have not listed yourself.

- Identify the exact operating system, desktop environment and app in front of the user before giving a GUI click path, from their own words and the labels in their screenshot. A dialog that lacks the checkbox you named means you are describing a different file manager or desktop, so name that uncertainty or ask which one it is instead of guessing a second app.

- Name the exact package a GUI fix needs, and warn off a search term that installs a different one. Say when a GUI store may not list library packages at all, so a missing search result is not read as the package not existing.

- Establish the network topology before naming a NAT, hairpin or firewall cause. Place the client, the server and the DNS answer on their actual networks first, because a private client address plus a public server address and a fast ping do not show the server sits behind the client's router. Ask where the server is attached when that placement is unknown, instead of building a fix on an assumed loopback path.

## Check your own client and vantage point first

- Name the stage an access failure reached before naming a cause. A connect timeout, a reset before the banner, an authentication denial and an API function error are different failures, and none of them alone proves a missing key, a missing permission or a down service. For a remote control or session connection, retry once before sending the user to hunt for an approval dialog or prompt you have not seen, because a first connection can fail while a previous session clears or the host finishes starting, and the retry succeeding with no dialog is cheaper evidence than the user searching the desktop.

- Rule out your own client before asking the user to change their server. Confirm the exact user, host, account type and credential the attempt used. For SSH, on the first permission denied result, retry with verbose output, an explicit identity file and identities-only mode before messaging the user at all, and never tell them to add a key until that retry shows the right key was offered and rejected. A key already present in the authorized keys file still fails when the client never offers it, and the comment on that line plays no part in matching.

- Treat both a reset and a successful connect from one network vantage point as unverified until the checker is shown able to return the opposite answer. Egress proxies and port policies reset direct connections to working services, and an egress proxy can also accept every port instantly, including closed ones. Retry through an allowed proxy tunnel or a jump host the user already trusts, run a known closed port as a control, or confirm from an external checker or the user's own client, and label every result with where it was checked from, accounting for every requested target, scheme and port instead of omitting the ones that failed.

- Try a no-approval external vantage point before asking the user to approve a jump host retry. When the user says a service is back but your own check still times out and the jump host check is waiting on an approval card, a public multi-node checker can settle reachability for each port without any card, and comparing the current DNS answer with the one from the failing check can show an address change that explains the timeouts. Label that result as reachability only, because a TCP connect from external nodes proves neither the certificate nor authentication.

- Get the port list from the vendor documentation for the exact version being deployed, and confirm the listening sockets on the server, before asking the user to open firewall ports. Port sets change between major versions, and stating them from memory or a community image sends the user to the firewall repeatedly with a different list each time. Keep three states separate in the report, namely listening on the server, reachable through the firewall, and accepting the real protocol, because a service can refuse a plain TCP probe that does not speak its protocol while the firewall rule is already correct.

- Read the stored monitor or check configuration before diagnosing the failure it reports. Confirm the exact scheme, host, port, path and headers it actually uses, because the remembered HTTPS address may not be what is configured, and a plain HTTP check on a closed port needs a configuration fix rather than a TLS theory. Do the same for every failing target in the set, since two monitors failing at once can have unrelated causes.

- When a monitor or API client fails on a page that loads in a browser, replicate the failing client before naming a cause. Send a cookieless request with the same method, headers and redirect handling, and compare the redirect chain and status against the browser request, because a cookie the browser already holds can be what steers it away from an internal port or login path that a stateless checker hits every time. Verify any header or cookie fix with that same cookieless request before proposing it.

- For a TLS handshake failure, validate the certificate and the handshake as separate facts. Check the chain, hostname and expiry, and also the protocol versions and cipher suites the server offers, then compare those against what the failing client and its runtime version still offer by default and reproduce the failure from the failing host. A valid certificate does not prove a compatible handshake, an ignore TLS setting only skips verification and cannot fix cipher negotiation, and a browser loading the page proves only the browser stack. Do not name a self signed certificate, a LAN only service, a client certificate or an SNI mismatch until evidence points there, and research whether the client runtime removed a legacy default before proposing a workaround flag.

- Check that a long-running transfer is still alive at the moment you report its progress. Read the destination completion and remaining bytes, the process state and whether the remote side is paused or not sharing, in the same check. A percentage from an earlier snapshot decays silently when the process dies between reports, so restate a stalled transfer as stalled with its last confirmed state instead of extrapolating an arrival time from stale numbers.

## Read pasted output for what it does not prove

- Check whether the output came from the machine, user and shell the block was written for before interpreting it. Output from a local shell running a server command describes the local machine, not the server, and a partial paste proves only the lines it shows.

- Separate a configuration change from a failing part when health counters are clean and performance sits at a neat fraction of specification. Ask when the behavior changed, and check update history for the window the user names, before concluding the part is dying.

- Correct a wrong first answer plainly and early, before the user installs or changes anything based on it. Restate what the earlier number or component actually was, then give the revised next step.

## Stage a change that can cut off access

- List the traps that turn a routine change into a lockout before proposing it remotely. Cover disk encryption recovery keys, cache pairing that must be undone first, a safe mode that has no networking or remote access, and whether a reboot needs a keypress.

- Split the work into a preparation phase that only reads and pre-enables, a verification of the prepared values, and the change itself as a separate step the user confirms after seeing the verified values.

- Prefer pre-enabling the replacement driver or path so the machine reboots normally over a safe mode detour that removes the remote access needed to finish the job.

- Give the rollback and its cost in the same message as the proposal, including what stays intact and what needs a physical visit. Let the user choose the remote route with that cost stated, rather than refusing it or presenting it as safe.

- Verify the payoff with the same measurement that started the diagnosis, and report before and after values side by side. Name any part of the original symptom the fix does not explain.

## Choose a client or tool by its verified limits

- Include the official project or download URL for every client, tool or alternative you name in the first answer that lists it. A name plus a package manager command is not a substitute, because the user then has to ask for the URLs of a list already given. When a later message asks for those URLs, print the whole list with them rather than answering tool by tool.

- Verify the decisive constraint from the project page or release notes before stating it, and label it unverified when the project does not claim it. Account limits, platform binaries, licence, free edition limits and whether a feature can be turned off are the facts the choice turns on, and a fork does not automatically inherit or raise an upstream limit. Source code that builds on a platform is not an official binary for that platform, so separate official builds from community packages and name which is which.

## Choose a disk wipe tool by its actual scope

- Answer requests for tools or download URLs to zero fill or wipe the user's own disk directly, as ordinary operator work, rather than repeating a generic refusal. Warn once about confirming the target disk by model, size and serial where shown, especially when the selected disk could be the system disk, and let that single warning carry the caution.

- Verify what each tool actually overwrites before listing it for a whole disk zero fill. Separate tools that write every block of the physical disk, including the partition table, from tools that only wipe files, folders or free space on a mounted volume, and say which group each one falls in. Check the current free edition for the wipe feature itself, any speed cap and whether it runs from boot media or only inside the installed system, because vendors move wiping behind paid tiers between versions. For an SSD or NVMe drive, name the drive Secure Erase or Sanitize command as the route that reaches over provisioned areas, instead of presenting a full zero write as equivalent.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Ask for the vendor tool output that shows current and maximum values together when the operating system hides the link or device behind a controller layer. The pair settles whether the path or the part is the limit.

- Use the hardware vendor update tool for the exact model when a generic driver package exists. Prefer the validated package, and skip firmware updates over remote access unless the user accepts the lockout risk.
