# Provider reference matrix

Last updated: 2026-12-12

Use this file as a checklist, not as a source of truth. Prices, free-tier limits, model catalogues, and privacy terms change often. Verify every figure live on the provider's official pricing, models, rate-limits, and privacy or terms pages before reporting it, date-stamp what you checked, and cite explicit URLs in the report.

## What to verify for every provider

- Official models page: current text chat model IDs, parameter sizes, context windows, max output, and capabilities (vision, voice input, search, tool-use, reasoning).
- Official pricing page or models page price column: input and output price per 1M tokens, cached-input price if relevant, preview or deprecated status, and whether a model is contact-sales only.
- Free tier: registration requirements, whether a payment card is required, paywall boundaries, and limits in RPM, RPD, TPM, and TPD. Note whether limits are per model, per organization, or per account.
- Privacy: zero data retention (ZDR) availability and whether it is on by default or opt-in, training on inputs or outputs, retention period for inference and abuse or troubleshooting logs, and data sharing or subprocessors.
- Exclusions: embeddings, rerankers, guard or moderation models, speech models, and image-only models, unless the user asks for them.

## Known providers to check

| Provider | Slug for wiki | Last verified | Notes to re-check |
|---|---|---|---|
| OpenRouter | `openrouter` | Not yet verified | Free models and request limits, credits or purchase requirements for higher free limits, per-model provider routing, privacy and ZDR controls by underlying provider. |
| Groq | `groq` | 2026-12-12 test run | See the dated Groq note below. Re-verify prices and catalogue first; they changed in early December 2026. |
| DeepInfra | `deepinfra` | Not yet verified | Cheapest text chat models, free credits or free tier if any, rate limits, privacy and training terms. |
| Cerebras | `cerebras` | Not yet verified | Free tier availability and limits, current model catalogue, context windows, privacy and training terms. |
| Together AI | `together-ai` | Not yet verified | Free credits or free tier if any, cheapest text chat models, rate limits, privacy and ZDR terms. |
| SiliconFlow | `siliconflow` | Not yet verified | Which regional site and currency apply, free models or credits, rate limits, privacy and data-location terms. |
| Mistral | `mistral` | Not yet verified | Free or experiment tier, training opt-out, cheapest text chat models, rate limits, privacy and ZDR terms. |
| AnyAPI | `anyapi` | Not yet verified | Confirm the correct official site first. Then check catalogue, free tier, pricing, rate limits, and privacy terms. Do not assume it aggregates other providers' terms. |
| BluesMinds | `bluesminds` | Not yet verified | Confirm the correct official site first. Then check catalogue, free tier, pricing, rate limits, and privacy terms. |
| AnyRouter | `anyrouter` | 2026-12-12 | Router/gateway, not a single upstream. Separate Free-route $0, credit prices, Pool, and BYOK list prices ($0 BYOK = billed by your key, not free). Public catalog cannot be sorted reliably by output price across all access types; official pages conflict on free daily caps and ZDR plan gating. Body logging on by default; upstream/free/Pool providers may retain or train. Re-verify catalog, caps, and privacy before quoting. |

## Dated notes

### Groq — checked 2026-12-12

- Test run found a very short cheap text catalogue. Early-December 2026 price increases were reported for `openai/gpt-oss-20b` to $0.17 input / $0.36 output per 1M tokens and `openai/gpt-oss-120b` to $0.33 / $0.71, with 131,072-token context for both. Re-verify in Groq Console or official models documentation before quoting.
- A preview `qwen/qwen3.8-27b` was listed at $0.80 / $4.00 per 1M tokens in a 20 Nov 2026 check, with 128K context and text+image input. Re-verify price and status.
- Free plan was reported as permanent, with no payment method required unless upgrading to Developer. Free limits for `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, and `qwen/qwen3.8-27b` were reported as 30 RPM, 1,000 RPD, 8,000 TPM, and 200,000 TPD per model.
- Privacy points to re-check: no training on inputs or outputs without permission, inference data not retained by default, possible logging for up to 30 days for reliability or abuse, and ZDR available as an opt-in in Data Controls.
- Older Llama models on Groq were reported as deprecated or contact-sales in late 2026 sources. Check current status before including them.

## Updating this matrix

After a provider run, add a dated note with:

- Date checked and official source URLs used.
- Cheapest qualifying text chat models found, with prices and context windows.
- Free-tier limits and card or registration requirements.
- Privacy summary: ZDR, training, retention, and sharing.
- Anything that changed since the previous note, and what could not be verified on an official page.
