# Skills

Published, generalized skills in this repo. Each lives in its own
subdirectory; all are sanitized (no PII, no secrets, no absolute paths) so they
are safe to reuse in any agent.

| Skill | Description |
|---|---|
| [agent2api-search-fetch](agent2api-search-fetch/) | Web search + URL fetch via agent2api (Tavily search, Firecrawl fetch); 1-10 batched queries per call. |
| [ai-model-research](ai-model-research/) | Research AI models, parameter sizes, context windows, pricing, and agentic suitability. |
| [ai-provider-research](ai-provider-research/) | Research AI inference providers, verified pricing tables, capabilities, and privacy/ZDR policies. |
| [ask-user](ask-user/) | Gate ambiguous or high-stakes decisions with a structured plain-text question (adapted from eko24ive/pi-ask, MIT). |
| [baby-girl-name](baby-girl-name/) | Generate cute, wholesome, brandable 8–12 letter social media usernames for baby-girl persona. |
| [blood-pressure-measure](blood-pressure-measure/) | Log home blood pressure readings to a CSV database, daily measurement reminder, email the database after each new record, and summary reports on request. |
| [cdn-checker](cdn-checker/) | Passive detection of CDN edge networks, WAF, bot challenges (Turnstile/CAPTCHA), and deep asset inspection. |
| [chaturbate-payout](chaturbate-payout/) | Extract Chaturbate token history into a clean Google Sheet or TSV table. |
| [cheatsheet-maker](cheatsheet-maker/) | Research a topic or URL and save a one-page cheat sheet to a SilverBullet space, linked from the space index. |
| [cli-install](cli-install/) | Generate verified, single-path Windows PowerShell installation scripts without fallbacks. |
| [docren](docren/) | Rename scanned/digital documents via vision into structured filenames, make them searchable (ocrmypdf), sort, sync to OneDrive via rclone, and email the results. |
| [football-fans-avatar](football-fans-avatar/) | Generate FIFA national football fan 2D cartoon avatars with Ghibli/Miyazaki styling and directional gaze. |
| [glados-checkin](glados-checkin/) | Local GLaDOS (glados.cloud / railgun.info) daily check-in: earn points, track remaining days, optional auto-exchange and push notifications — no GitHub Actions. |
| [hermes-ispconfig](hermes-ispconfig/) | Manage ISPConfig servers via the Remote JSON API: sites, DNS, mail, databases, SSL, cron, backups, and one-command site provisioning. |
| [i-have-adhd](i-have-adhd/) | ADHD-friendly output: action-first, numbered steps, no preamble or closers. (MIT — re-published from ayghri/i-have-adhd) |
| [icon-gen](icon-gen/) | `icon-gen <prompt>`: generate app icon (mascot style default, 9 styles) + export Android/iOS/favicon sets. |
| [icon-generator](icon-generator/) | Generate Android/iOS app icon sets (mipmap, AppIcon.appiconset, adaptive icons) from one source image with a bundled Pillow script. |
| [idocr](idocr/) | Multi-country identity document (national IDs, passports) OCR using vision models and image pre-processing. |
| [ispconfig-website-archive](ispconfig-website-archive/) | Archive a whole ISPConfig website (web/private/webdav + database dumps) into a dated zip and deliver via Syncthing or OneDrive. |
| [linkding-tag](linkding-tag/) | Clean up Linkding bookmarks: dedupe normalized URLs, tag untagged with 1-3 tags, trim >3 tags, verify by re-export. |
| [memos](memos/) | Memos instance helper: list/search/add memos, `memos add <url>` page-to-markdown with key images hosted on ImgBed and embedded, and tagging keeping every memo at 2-4 tags in H1/tags/blank-line format. || [muse-ssl-checker](muse-ssl-checker/) | SSL/TLS certificate expiry checker with persistent host list (list/add/del), proxy CONNECT and SSH jump-host fallback for blocked hosts. |
| [pet-tag-avatar](pet-tag-avatar/) | Generate 1:1 manga baby pet avatars wearing prominent rectangular silver name ID tags. |
| [picx](picx/) | PicX-style image hosting and management via GitHub API with CDN linking (jsDelivr, Statically). |
| [pwgen](pwgen/) | Generate a 17-character custom pattern password starting and ending with lowercase, with mixed case, digits, and underscores. |
| [renew_asusim](renew_asusim/) | Renew the asus.im free plan by monthly coupon (¥999 → ¥0.00) through a Cloudflare-protected v2board panel, 3 days before expiry. |
| [rewrite](rewrite/) | Rewrite or translate an email or message into polite, simple language for a target region (us/uk/hk/tw/cn). |
| [say-morning](say-morning/) | Generate FIFA kid cartoon avatar saying 早晨 via gpt-image-2.5. |
| [selfcheck](selfcheck/) | System health diagnostic checking availability of required CLI tools, media libraries (ffmpeg, ImageMagick), and workspace hygiene. |
| [siliconflow-skill](siliconflow-skill/) | SiliconFlow API workflows for chat, image generation, TTS, and ASR audio transcription. |
| [sink](sink/) | Shorten URLs on a self-hosted Sink instance with auto comment/tags from the target page; list/search/edit/delete links. |
| [skill-publish](skill-publish/) | Sanitize, generalize, and publish an agent skill to a public repo. |
| [sort-alphalist](sort-alphalist/) | Sort a list pasted between `<alphalist>` tags in ascending order, keeping the format and tags, output in a code block. |
| [ssl-checker](ssl-checker/) | Check SSL/TLS certificate expiry across hosts and ports (HTTPS, SMTPS, IMAPS, POP3S, custom) as an expiry-sorted markdown table. |
| [stripchat-payout](stripchat-payout/) | Extract Stripchat token history into a clean Google Sheet or TSV table. |
| [opencode-unorouter-provider](opencode-unorouter-provider/) | Refresh UnoRouter's non-free text model inventory into OpenCode's selectable model configuration. |
| [opencode-operator](opencode-operator/) | Install and set up Operator Memory (aerovato/operator-memory) for OpenCode, with pre-answered User Partition Express setup defaults. |
| [whatis](whatis/) | `whatis <term>`: 2-3 bullet explanation with verified link, routing AI providers/models/domains to specialist skills. |
| [whois](whois/) | Domain WHOIS, DNS records (A, AAAA, NS, MX, TXT/SPF/DMARC), SSL certificates, web screenshots, and free-domain expiry checks (*.pp.ua, *.eu.org, *.us.kg). |
| [yoursafe-transfer](yoursafe-transfer/) | Check Yoursafe balance and prepare SEPA transfers to a saved beneficiary. |
