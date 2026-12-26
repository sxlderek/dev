---
name: deploy-and-verify-web-app
description: "Deploy, upgrade, migrate or mirror a web app, Worker, site or CI workflow to a host, CDN or repository and verify the rendered result, the destination copy and the exact session, credential and permissions the user actually uses, preserving existing configuration and behavior."
version: 1.5.0
license: MIT
---

# Deploy and Verify a Web App

## Inventory the current deployment first

- List what the live deployment already has before upgrading or redeploying it. Cover storage and bindings, secret and variable names without their values, domains and routes, scheduled jobs, and the data migration path to the new version.

- Identify the exact variant and version in Settings or About before declaring what a deployment can do. A fork or platform port can reuse the upstream frontend and terminology while replacing runtime features with build-time presets, so a familiar landing page proves the interface, not the capability. Open the editor menu that would hold the feature and confirm the control exists before promising a configuration path or asking the user to choose between options that depend on it.

- Read a write-capable helper's source or documentation before probing it with a help flag. A helper with no help handling can treat the flag as its payload argument and create a real record, so learn its usage from the code or docs first, and verify and remove any record a probe creates before doing the intended write.

- Separate build-time settings from runtime settings, and carry build-time values into the new build explicitly. A flag that was set as a runtime secret on the old version may need to be set at build time on the new one, and the deploy succeeds either way while the behavior silently disappears.

- Name every existing client of the service before changing it, such as a bookmarklet, a dashboard, an API consumer or a mobile app. Note the contract each one relies on, including cross-origin access, authentication headers, request and response shapes, and input rules such as which characters an identifier may contain.

- Compare upstream defaults against the current configuration instead of assuming the new version preserves behavior. Validation rules, authentication middleware and CORS handling are the defaults most likely to tighten between versions.

- Generate a separate credential for each role, such as admin and upload or API access, and never reuse one across roles. Prefer a flow where the user sets or enters it themselves, and when a generated value must be handed over, say plainly to change and split it and never record or repeat it.

- Probe the target runtime before migrating onto it, not after copying. Compare the version and paths the panel or platform is configured to use against the runtime actually installed, and serve one throwaway dynamic page through the real handler. Static files returning 200 and a certificate issuing cleanly prove nothing about the application runtime, and the source copy stays live until dynamic routes pass on the target.

## Probe the permission the task actually needs

- Treat a connected account as unproven until a harmless read of the exact resource type the task needs succeeds. A connection can be healthy and still hold only read-only scopes that cannot list or deploy the resource in question.

- Read the scope names in a permission error and check the connector doc for whether the user can grant them at all before offering a grant or reconnect step. OAuth consent scopes are the user's to tick, but app installation permissions are fixed by the app developer with only resource selection editable, and some app tokens have no scopes to upgrade. Verify the option exists on the actual settings page or in the doc first, because sending the user to a toggle that is not there wastes the round trip and looks like their mistake.

- Verify a credential route end to end before offering it, naming the exact consumer and how the value reaches it. A store that accepts a value for website sign in may never return it to a script, daemon or environment variable, so offering it as retrievable storage sends the user to rotate and enter a password that still cannot feed the process that needs it. Check the store documentation or tool surface for a read back path the consumer can actually use, and when none exists lead with that limitation before asking for the value, because the user expects a secure form by default and will ask for one. Offer the routes that do work first, such as transient entry or a private file the user supplies or writes themselves with restricted permissions, say what each one loses on restart, and treat pasting the value in chat as the user's choice after the tradeoff rather than the opening suggestion.

- Offer the route the user controls when the connector cannot grant the scope, such as an API token with the named permissions entered through secure entry. State the exact permissions to add, and say to add them to the token rather than replace the permissions it already has.

- Separate the user's standing approval from runtime approval cards when automating a publish or deploy. The user can grant the first and cannot waive the second, so never flatly refuse the automation. Prepare, scan and batch the work into as few writes as possible, attempt it under the standing approval in a turn where an approval card can appear, and report any card blocked step as pending with what remains, rather than claiming it done or refusing the whole request. An approval card cannot appear during proactive, private or scheduled delivery work, and a write attempted there is denied without the user ever seeing a choice, so in those turns present a staged publish as a decision with its staged and scan verified state, report it as pending, and leave the attempt to the user's answering message or to the next scheduled run whose task already authorizes it. Do not convert the offered choice into an immediate retry, and do not retry a write the runtime denied for that reason until the user has answered.

- Before starting or restarting a daemon that contacts dynamic endpoints, read its configuration for relays, global or local discovery, NAT traversal and peers with dynamic addresses. Each distinct address can raise its own runtime approval card, so a vague warning that cards may pop is not enough. Pin or disable those routes down to one fixed endpoint before starting when the task allows it, or warn concretely that approval is per address and roughly how many cards to expect and get the user's go ahead first. Never write or offer an auto clicker for approval cards, and when the user asks for one explain in the same reply why the approval has to stay a deliberate tap and give the configuration fix that removes the clicks instead of a bare refusal.

- When the user says stop a service, stop every copy of it. Check for stray processes, auto restart helpers in skills or scripts, and other workers or chats that might start it again, then verify no process remains and nothing recreates its folders or connections before reporting it stopped. Report already queued approval cards separately, since stopping the service does not clear them.

## Verify through the user's own path

- Verify the deployed result the way the user reaches it, not only from the server side. A homepage returning 200 and old links still redirecting does not prove the bookmarklet, the dashboard or the API client still works.

- Exercise one full round trip with a throwaway item when the service allows it. Create it the way the user's client creates it, read it back through the public route, then delete it and confirm the count or state is back where it started. When the feature is URL parameters, test them through the outermost shell, router or frame the user actually opens rather than the tool page directly, because an embedding layer can drop the query string on the way in while the tool itself handles it correctly, and a documented parameter that never arrives looks identical to a broken tool.

- Send the cross-origin preflight request and the actual request shape when any client runs on another origin. Preflight requests carry no credentials, so authentication middleware that rejects them breaks browser clients while direct API calls keep working.

- Check every place the user asked the app to live, such as a host, a Worker and a repository, and confirm the served content matches what was deployed. Name any place that could not be updated, such as a binary file a connector cannot push, instead of claiming the mirror is complete. Apply the same listing to duplicated logic, such as an embedded page, a standalone site and a repository file carrying the same code, and verify each served copy after a fix, since fixing the copy in front of you leaves the others running the old behavior.

- Distinguish a stale client cache from a failed deploy before redeploying. Compare the bytes or headers the server returns now against the new version, and say plainly when the server is correct and the old copy is a browser cache or service worker. Prevent the repeat by versioning or cache busting changed static assets and serving a self unregistering service worker where an old one may still control the origin, then verify with a normal load in the user's browser rather than a hard refresh, because a hard refresh passes while the user's next ordinary visit still gets the stale copy.

- Property test any generator or converter against every rule it claims, at volume and at the boundaries, before calling it done. Sample enough outputs to catch a rule that fails only sometimes, such as a required character class missing from a fraction of generated values, and round trip the largest allowed input through both directions, because an encode limit can produce output that the decode limit then rejects.

- Verify the rendered page and the count of each element, not merely that a URL returns 200 and contains the expected asset. A theme or template can render the same image, banner or block from a featured slot and again from the content, so count occurrences of the asset or heading on each page against the expected number, or look at a screenshot, before calling the placement done.

- For a size or layout change, measure the innermost element the user sees and not only its container or frame, because widening the frame while the card inside keeps its maximum width and centering leaves the gutters the user asked to remove. Hold the done report until that rendered check returns.

- Name the browser, profile and account a check actually used. A pre-existing signed-in session in the user's own browser proves what that session can see, not that a saved login works, so verify a credential claim in a fresh session or report the credential itself as untested.

- Confirm work assigned to the user's own desktop browser landed in that browser before asking for a sign-in. A sign-in card from the wrong profile is a routing failure to retry, not an action for the user.

- Verify the destination copy where the user will look for it, with its size, hash or listing read back from the destination. A successful upload command and a correct source file still leave a stale or missing copy when the destination folder, account or sync state is not the one the user is watching.

- For a remote access or authentication service, verify the credential landed in the config of the process that authenticates, not the interactive user who set it. A service account and a GUI user often keep separate configs, so require the setter's success output plus a password entry in the service profile, and call it ready only after an actual client connect or label that connect untested. An issued ID, a sent notification and a keep-alive step prove none of it.

- Treat public repository and CI logs as public. Mask connection IDs and generated passwords in log output, deliver them only through a private channel, and re-audit that exposure before copying a workflow or deployment to a new operating system or host, because the copy carries the exposure with it.

- Put a timeout on install and configure steps that wait on a service or IPC call. A step that hangs without one burns the full job limit, and comparing its duration with a sibling variant that finished in seconds is what shows it is stuck.

- Make process detection in a workflow or install script unable to match itself. A full command line search pattern appears in the searching shell's own command line, so prefer an exact process name, a pidfile or a bracketed pattern, and log the match it found.

- Keep one owner for a daemon a setter talks to over IPC. Run the setter as the same user with the same runtime directory as the daemon, and stop a service manager copy before starting a manual one, because two owners or a mismatched user leave the setter with no active IPC.

- Prove a persistence claim by exercising the failures that end sessions before calling a wrapper or daemon persistent. An immediate status check after connecting proves only that moment, so also survive a client that times out or disconnects mid reply, a second client connecting, and an idle gap, and handle a broken pipe on the reply path as well as the request path, because one timed out control client can kill a daemon that looked healthy seconds earlier. State where the credential lives and what a daemon or machine restart loses in the same report, since a password held only in the dead daemon environment means the next request fails on authentication until the user supplies it again.

- Read the failing step log before each new fix round. Stacking guessed fixes on a configure step hides which change mattered and burns a full run per guess.

- Before scheduling a recurring automation, run it once end to end through the exact route the schedule will use and confirm the success state on the target. When that route is already blocked, for example by a captcha, a bot check or an expired login, do not schedule it as the primary route hoping it clears. Schedule a verified alternative route instead, or a reminder and alert only, and label the blocked route as a fallback with its known failure.

## Clean up and report what was and was not proven

- State which client paths were exercised and which were only checked from the server side. Call a result verified live only for the paths actually tested.

- Name any step only the user can do, such as signing in once to trigger a data migration, and say what stays limited until they do it. Do not bury that step under a success headline.

- Track every temporary artifact created while building or debugging, such as setup scripts, staging folders, extra users, scheduled jobs and custom server directives. Remove each one, verify it is gone, and name any that remain, because a workaround left in place becomes the next migration's mystery configuration.

- Record deployment quirks that a future rebuild must preserve, such as build-time flags, middleware patches and relaxed validation, in the project notes beside the build. An unrecorded patch is lost on the next upgrade and the same client breaks again.

## Available connectors

- [Cloudflare](/opt/hatch/connectors/cloudflare/CONNECTOR.md) for Cloudflare resources and documentation. Check its granted scopes against the exact resource before relying on it to deploy.

- [GitHub](/opt/hatch/connectors/github/CONNECTOR.md) for publishing the deployed source to a repository and reading it back to confirm the mirror.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Deploy to a preview or staging route first when the platform offers one and the change touches data storage or authentication. Promote only after the client round trip passes there.

- Keep the previous version deployable until the new one passes verification, so a broken client contract can be rolled back instead of patched forward under pressure.
