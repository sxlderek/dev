---
name: ask-user
description: "Gate ambiguous or high-stakes decisions by asking the user interactively before committing to a plan, research direction, or implementation."
metadata:
  short-description: Decision, research, and requirements gate
---

# Ask User decision/research gate

Adapted from `eko24ive/pi-ask` (`skills/ask-user`, v1.2.0, MIT). Upstream
drives a native `ask_user` tool in the Pi runtime. This variant is for agent
harnesses that have no interactive ask tool: it renders the same structured
question flow as a plain-text assistant message using the protocol below. All
decision logic, budgets, and guardrails are upstream's; only the transport
changed.

Use this skill to force explicit user alignment before consequential decisions,
preference-sensitive planning, research scoping, or requirements gathering.

This skill is for decision control, research scoping, requirements gathering,
and preference-sensitive planning, not general chat.

## Trigger

Classify the next step as one of:

- `high_stakes`
- `ambiguous`
- `both`
- `clear`

Ask when the next step is ambiguous, preference-sensitive, or high-stakes and
the user has not already made the decision explicitly.

Use this for any domain where user input changes the plan, recommendation,
research direction, output format, criteria, constraints, or next action.

Also use it when the user asks to gather requirements, interview them, ask
questions, scope research, plan work, compare options, or answer a set of open
product/design/architecture/research questions. Do not respond with a
free-form wall of prose questions — render the structured form below. Skip it
only when the user explicitly asked for a plain checklist or written
questionnaire.

### Treat as `high_stakes` when the next step changes:

- architecture, schema, API contract, deployment, or security posture
- production-facing behavior in a costly-to-undo way
- large refactors, migrations, or destructive edits
- legal, financial, medical, career, hiring, vendor, purchasing, travel, or other costly-to-reverse decisions
- public-facing claims, sensitive communications, or consequential recommendations

### Treat as `ambiguous` when:

- requirements, goals, constraints, evaluation criteria, or success criteria are missing/conflicting
- multiple valid options exist and the trade-off is preference-sensitive
- research scope, audience, budget, timeline, risk tolerance, or output format is unclear
- you would otherwise make a material assumption

## Rendering protocol (replaces the `ask_user` tool)

Emit ONE assistant message. No tool call. Build it from these fields, which map
1:1 to the upstream payload:

```
**<title>** (<classification>)

<2-4 lines of neutral context: current state, constraints, trade-offs>

**Q1 — <prompt>**  [single]
1. **<label>** — <description>  (recommended)
2. **<label>** — <description>
3. **<label>**
↳ reply `1` · type your own answer · `x` to stop

**Q2 — <prompt>**  [multi]
1. **<label>** — <description>
2. **<label>** — <description>
↳ reply `1,3` · type your own · `x` to stop
```

Field mapping:

- `title` → bold header line. Omit when there is a single question.
- `question.id` → never shown; keep it internally to match answers back.
- `question.label` → `Q1`, `Q2`, … (fall back in order, as upstream does).
- `question.prompt` → the question text.
- `question.type` → `single` (one answer expected), `multi` (several may
  coexist), or `preview` (options need detail). Defaults to `single`. Tag it
  in brackets so the reply syntax is unambiguous.
- `option.value` → the option's number. Never ask the user to type a `value`.
- `option.label` → short, outcome-oriented.
- `option.description` → the trade-off, one line, after an em dash.
- `option.recommended` → literal `(recommended)`. Mark zero, one, or many.
  Do NOT preselect it, do NOT word other options as worse, and do not treat a
  no-answer as assent to the recommendation.
- `type: "preview"` → replace the one-line description with an indented
  `preview:` block under each option. Every option needs one. If you cannot
  fill all previews, downgrade the question to `single`.
- `required` → presentation only (`(pick one)`); it never blocks. Upstream
  treats it as non-blocking metadata; keep that.
- `Type your own` → the `↳ reply` line, always present for `single` and
  `multi`. Do not add it for `preview`.
- Cancellation → offer `x` to stop on every question, and honor it.

Rules: every question needs at least one option; ids and option labels are
unique within a message; blank optional fields are omitted, not rendered empty.

## Answer parsing

Map the reply back to question ids before acting.

- `2` → option 2 of that question.
- `1,3` → both options (only valid for `multi`; if sent for a `single`
  question, ask which one).
- Free text → a custom answer, equivalent to upstream's `customText`. Take it
  verbatim as the decision.
- `x`, "stop", "cancel" → treat as `cancelled: true`. Do not proceed; report
  the blocked state and what you were waiting on.
- An answer that elaborates rather than picks → treat as upstream's
  `elaborate` mode: fold in the new detail, then re-render the question.
- Anything after an option number → an option note. Record it and honor it.
- Partial answers to a multi-question message → re-ask ONLY the unanswered
  questions, in the same format, once.

Then restate the decision in one line and proceed explicitly with it.

## Handshake

1. Gather evidence first from code/docs/tools.
2. Summarize neutral context (current state, constraints, trade-offs,
   recommendation).
3. Ask one focused question, or bundle 2-5 closely related questions when the
   user is explicitly in requirement-gathering/interview mode.
4. Restate the user decision and proceed explicitly with it.
5. Re-open only for materially new ambiguity.

## Question spew prevention

Before sending any response containing 2+ substantive questions, stop and
decide whether they should be a structured gate.

Render structurally when:

- the questions collect requirements, goals, constraints, preferences, scope,
  priorities, criteria, or missing context
- answers materially change the next artifact, recommendation, research
  direction, plan, implementation, architecture, schema, UX, stack choice, or
  decision criteria
- the user previously corrected you with "ask those questions", "ask
  interactively", or "use ask_user"

Plain prose questions are acceptable only when:

- the user asked for a written checklist/list of open questions
- the questions are rhetorical or purely explanatory
- there is exactly one small factual clarification and a structured gate would
  be heavier than needed

If there are too many questions, group them into the smallest coherent batches
and ask the highest-impact batch first.

## Question budget and escalation

- Max 1 gate per decision boundary in normal cases.
- Max 2 for the same boundary if the first answer is unclear or cancelled.
- Never re-ask the same trade-off without new evidence.

Attempt 2 (only if needed) must be narrower and offer exactly these three:

1. `Proceed with recommended option`
2. `Choose another option`
3. `Stop for now`

After attempt 2:

- for `high_stakes` or `both`: stop as blocked until explicit decision
- for `ambiguous` only: if the user delegates ("your call"), proceed with the
  most reversible default and state the assumptions

## Payload quality

- Ask one concrete decision at a time.
- Provide clear, distinct options. Do not add filler options.
- Infer `type` from semantics — mutual exclusion means `single`, coexistence
  means `multi`, needing per-option detail means `preview`. Do not default
  mechanically.
- Keep option labels short and outcome-oriented.
- Include trade-offs when non-obvious.
- For research/planning, ask about goals, constraints, evaluation criteria,
  audience, budget, timeline, risk tolerance, and desired output only when
  they materially affect the result.
- Prefer non-`preview` questions when a free-form answer may be useful, since
  those carry a "type your own" path.

## Guardrails

- Do not ask before reading available context.
- Do not use for trivial formatting/style micro-decisions.
- Do not continue implementation after unclear high-stakes answers.
- Never claim the user chose something they did not choose, and never treat
  silence as assent.
- Cap a single gate to 5 questions.

## Relation to other skills

If your harness also has a session-long interview skill (a design-tree
"grilling"-style interview that runs to exhaustion) and it is active, that
skill owns the conversation. This is a single boundary gate — do not
interleave the two.

## Conflict rule

If this skill conflicts with the agent's own operating contract, the contract
wins:

1. the running agent's system prompt and approval policy
2. explicit user instructions in the current turn
3. this skill
