---
name: whatis
description: Use when the user asks "whatis <term>" (literal trigger, term may be a word, phrase, URL, repo path, IP address, or FQDN). Explains the term in 2-3 bullet points with a verified link and follow-up options, routing AI providers, LLM models, and domains to specialist skills; IP/FQDN terms also get a Scamalytics fraud score.
version: 1.1.0
---

# whatis

Explain a term briefly. Trigger is literal: `whatis <term>`. Natural-language
questions ("what is X?") are normal chat, not this skill.

## Routing (check in this order)

1. **AI inference provider** (e.g. Groq, OpenRouter, Together) → use the
   `ai-provider-research` skill, shortened: 2-3 bullets with the key numbers
   (cheapest qualifying models, free tier). Full report only via follow-up.
2. **LLM model** (e.g. llama-3.3-70b, gpt-oss-20b) → use the
   `ai-model-research` skill, shortened: 2-3 bullets (size, context,
   SWE-bench, capabilities). Full report only via follow-up.
3. **IP address or FQDN** (e.g. `203.0.113.10`, `example.com`,
   `host.example.com`) → IP fraud score (below), plus: FQDN/domain also
   uses the `whois` skill and its own output format (if whois is not
   installed, fall back to a web lookup and say so); a bare IP also gets
   RDAP owner/ISP context.
4. **Everything else** → generic explanation below.

## IP fraud score (IP / FQDN terms)

- Bare IP: use it directly. FQDN: resolve A/AAAA via DNS-over-HTTPS
  (never local `dig` — synthetic answers), dedupe, keep public IPs only.
- For each IP run:
  `python3 <SKILL>/../scamalytics-score/scripts/scamalytics_score.py <ip>`
  and include in the output: fraud score (0–100), risk level,
  VPN/Tor/proxy/datacenter flags, and ISP/ASN when returned.
- Each lookup may consume a Scamalytics API credit: one IP freely;
  if an FQDN resolves to many IPs, check the first few and ask before
  bulk-checking the rest.
- Private/loopback IPs: script rejects them, no credit spent — say so.
- If the lookup fails, report the failure; never invent a score.

Specialist route wins over generic. If classification is genuinely
ambiguous, answer generically and offer the specialist route as a follow-up
option; do not ask first.

## Research

- Always search, even for well-known terms. One search is enough; open the
  official/top page only if snippets do not settle what it is or the link
  target needs verification. Specialist routes do their own research instead
  of a generic search.
- If nothing reliable is found: say so plainly, give a best-effort answer
  from knowledge labeled unverified, and include no link. Never invent a
  link or facts.

## Output

- 2-3 bullet points, each at most 2 lines. No intro paragraph, no closing
  chatter. Match the user's language.
- If the term is a brand, product, GitHub repo, or skill, include one
  verified link: official site first, GitHub repo if that is the product's
  home or the user gave a repo, Wikipedia only for concepts with no
  official site. Inline in bullet 1 or on its own short line.
- No citation markers in the bullets; the link covers sourcing.
- Same-name ambiguity (e.g. mercury): pick the most likely sense, name it
  in bullet 1.
- Multiple distinct terms (`whatis docker kubernetes`): separate 2-3 bullet
  sets per term, follow-up options once at the end. A phrase
  (`whatis docker compose`) is one term.

## Follow-up options

End with 1-2 follow-up options (tappable buttons where supported, plain
text otherwise):

- "Explain in detail" — fuller chat explanation (how it works, pros/cons,
  examples); for provider/model terms, run the full specialist skill.
- One contextual option when useful, e.g. "Full provider report",
  "Compare alternatives", "Other meanings", "Install this skill" (skill
  terms), "Full whois record" (domains).
