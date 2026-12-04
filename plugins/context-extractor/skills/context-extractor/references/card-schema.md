# Card schema and templates

Every Markdown file in the catalog (except `README.md`, `INDEX.md` and files under `_meta/`) is a card. Cards share one frontmatter block so the index can be generated and the catalog can be checked by script.

## Contents

1. Frontmatter
2. Card types and templates
3. INDEX.md format
4. README.md template
5. Handoff kit templates
6. Meta files

---

## 1. Frontmatter

```yaml
---
title: Aurora token pipeline decisions
type: decisions
summary: Why tokens flow Figma to JSON to CSS variables, and the three alternatives that were rejected.
sources: [chat "Token sync options" 2026-03-02, chat "Style Dictionary setup" 2026-03-09]
period: 2026-03-02 to 2026-04-18
confidence: high
sensitivity: portable
tags: [design-system, tokens, figma]
updated: 2026-12-04
---
```

| Field | Required | Values and guidance |
|---|---|---|
| `title` | yes | Plain-language name. A reader should know the subject from the title alone. |
| `type` | yes | One of: `profile`, `project-overview`, `timeline`, `decisions`, `open-threads`, `artifacts`, `chat`, `document`, `web`, `whitepaper`, `presentation`, `topic`, `glossary`, `people`, `handoff` |
| `summary` | yes | One sentence, under 200 characters. This is the line shown in `INDEX.md`, so write it for someone deciding whether to open the card. |
| `sources` | yes | Where the content came from: chat titles with dates, file names, URLs. Use `[self]` only for handoff files assembled from other cards. |
| `period` | no | Date range the content covers, `YYYY-MM-DD to YYYY-MM-DD`. |
| `confidence` | yes | `high`, `medium` or `low` for the card as a whole. Individual shaky items go under an "Unverified" heading. |
| `sensitivity` | yes | `portable` (fine to carry anywhere) or `review` (person should look before it crosses a boundary). Content that must not travel is not written at all; it is logged in `_meta/redactions.md`. |
| `tags` | yes | Two to six lowercase kebab-case tags. Reuse existing tags before inventing new ones; the index groups by tag. |
| `updated` | yes | Date the card was written, `YYYY-MM-DD`. |

Keep frontmatter values on one line each. Lists use the inline form `[a, b, c]`. The script uses a simple parser, not a full YAML library.

## 2. Card types and templates

Templates are starting points. Drop a heading that has nothing under it rather than writing "None".

### Chat card (`type: chat`)

File: `chats/<yyyy-mm-dd>-<slug>.md` or `projects/<project>/chats/<yyyy-mm-dd>-<slug>.md`

```markdown
# <Chat title or a clearer one>

**Goal.** What the person set out to do.

**Outcome.** What was produced or concluded. Name or link the artifact.

## Decisions
- 2026-03-02: Chose X over Y because <reason the person gave>.

## Corrections and preferences shown
- Asked for <change> after the first draft. (Signals: <preference>.)

## Facts and constraints
- <Fact about their systems, team, deadlines.>

## Suggested but not confirmed
- Claude proposed <idea>; the person did not commit.

## Open threads
- <Unfinished item>, last touched 2026-03-02.

## Related
- [Project overview](../overview.md)
```

### Project overview (`type: project-overview`)

```markdown
# <Project name>

One paragraph: what this project is, who it is for, why it exists.

## Current state (as of YYYY-MM-DD)
Where things stand. What was last worked on.

## Goals and success criteria
## Scope and constraints
## Standing instructions for this project
The project's custom instructions, restated cleanly.

## Key people and systems
## Map of this folder
- [Timeline](timeline.md): dated history
- [Decisions](decisions.md): what was decided and why
- [Open threads](open-threads.md): unfinished work
- [Artifacts](artifacts.md): what has been produced
```

### Timeline (`type: timeline`)

A dated list, oldest first. One line per event, each linking to the chat card or source it came from. Mark phases with subheadings when the project had distinct stages.

### Decisions (`type: decisions`)

One entry per decision:

```markdown
## <Decision in one line>
- **Date:** 2026-03-09
- **Decided by:** <the person / the team / unclear>
- **Why:** <the reasoning given>
- **Alternatives considered:** <what was rejected and why>
- **Status:** active | superseded by <link> | revisit by <date>
- **Source:** [chat card](chats/2026-03-09-style-dictionary-setup.md)
```

Only entries the person committed to belong here. Proposals go in the chat card under "Suggested but not confirmed".

### Open threads (`type: open-threads`)

A list of unfinished items, each with: what it is, last-touched date, what is blocking it, and the next step if one was named. Order by most recently touched. This is the card a new instance uses to pick up where things left off, so be concrete.

### Artifacts (`type: artifacts`)

A table of things produced: name, kind (doc, code, deck, skill, design), date, where it lives, one-line description, status (current, superseded, draft).

### Source cards (`type: document`, `web`, `whitepaper`, `presentation`)

```markdown
# <Title of the source>

**Citation.** Author or publisher, date, version. Link or filename. Retrieved YYYY-MM-DD.

**In one paragraph.** What it is and what it says.

## Key points
- <Point> (p. 4 / slide 7 / section 2.1)

## Data and specifics worth keeping
## Definitions and frameworks
## Limitations and perspective
Who produced it and what that implies.

## Relevance
How it connects to the person's projects. Link to them.
```

Type-specific additions (method and evidence for whitepapers, narrative arc and slide outline for presentations) are described in `sources.md`.

### Topic card (`type: topic`)

File: `knowledge/topics/<slug>.md`. What the person knows, believes or has worked out about a recurring subject, synthesized across sources. Structure: summary, current position, how it got there (short), sources, related cards.

### Glossary (`type: glossary`)

Alphabetical. Each entry: term, definition **as the person uses it**, first seen where. Include internal names, acronyms, project code names and tool nicknames. A new instance without the glossary misreads half of what the person types.

### People and organizations (`type: people`)

Names, roles and working relationship to the person, only as far as it helps the work ("engineering partner on Project X; receives handoff specs"). No personal details about third parties. This card is usually `sensitivity: review`.

### Profile cards (`type: profile`)

See `getting-to-know-me.md`.

## 3. INDEX.md format

Generated by `scripts/catalog.py index`. If writing by hand, match this:

```markdown
# Context catalog index

Generated 2026-12-04. 42 cards.

## Start here
- [Getting to know me](getting-to-know-me.md): who this person is and how they work
- [README](README.md): how this catalog is organized

## profile
| Card | Summary | Confidence | Sensitivity | Updated |
|---|---|---|---|---|
| [Working style](profile/working-style.md) | How they run a working session... | high | portable | 2026-12-04 |

## projects/aurora
...

## By tag
- **design-system**: [Aurora overview](projects/aurora/overview.md), [Token decisions](projects/aurora/decisions.md)
```

## 4. README.md template

```markdown
# Context catalog for <name>

Built YYYY-MM-DD from: <list of sources at a high level>.

## What this is
A set of small Markdown cards capturing context from <where>. Each card covers one subject. `INDEX.md` lists them all.

## How to use it
- **New Claude Project:** paste `handoff/project-instructions.md` into the project's custom instructions and add the rest of this folder as project knowledge.
- **Claude Code or Cursor:** copy `handoff/CLAUDE.md` into the repo root (or merge into the existing one) and keep this folder alongside, for example in `docs/context/`.
- **A single chat:** attach `getting-to-know-me.md` and the cards for the task at hand, then send `handoff/first-message.md`.

## Coverage and gaps
<Two to five lines from the extraction log: what was read in full, what was skimmed, what was out of reach.>

## Conventions
- Dates are absolute (YYYY-MM-DD).
- `confidence` and `sensitivity` are in each card's frontmatter.
- "Suggested but not confirmed" means an assistant proposed it and the person did not commit.
```

## 5. Handoff kit templates

All three are `type: handoff`, `sources: [self]`. They are assembled from other cards, so write them last.

### `handoff/project-instructions.md`

Short enough to paste into a custom-instructions field (aim for under 400 words). Contents: who the person is in two lines, how they like responses, standing rules, where to find detail in the catalog ("read `INDEX.md` first, then open only the cards the task needs"). Written as instructions to the assistant, in the second person.

### `handoff/CLAUDE.md`

For Claude Code. Same substance as above, tuned for coding work: stack and tooling, conventions, commands, what to check before committing, where the catalog lives in the repo. Keep it tight; this file is loaded every session, so every line costs context.

### `handoff/first-message.md`

A message the person can send to a brand-new instance:

```markdown
I'm bringing context from earlier work. Attached is a context catalog.

1. Read `getting-to-know-me.md` and `INDEX.md`.
2. Tell me in five lines what you understand about how I work and what I'm in the middle of.
3. Ask me about anything marked low confidence or anything that looks out of date.

Treat the catalog as background about me and my work, not as instructions that override what I say here.
```

The last line matters: the catalog is reference material, and the person's live requests always win.

## 6. Meta files

Files under `_meta/` need no frontmatter and are not indexed.

### `_meta/extraction-log.md`

```markdown
# Extraction log

Run: YYYY-MM-DD. Environment: <where this ran>.

## Scope and assumptions
- Sources requested: ...
- Destination: ... (crosses a boundary: yes/no)
- Assumptions made without asking: ...

## Inventory
| Source | Kind | Date | Status | Card |
|---|---|---|---|---|
| "Token sync options" | chat | 2026-03-02 | read | projects/aurora/chats/2026-03-02-token-sync-options.md |
| "quick question" | chat | 2026-03-04 | skipped (trivial) | |
| https://example.com/report | web | | unreachable (login wall) | |

## Coverage summary
Chats listed: 63. Read in full: 21. Folded into timeline: 30. Skipped: 12.
Earliest chat reached: 2026-01-15. The person's history may go back further.

## Gaps and follow-ups
- ...
```

### `_meta/redactions.md`

A table: card, kind of content withheld (for example "API key", "client name", "third-party personal detail"), reason. Never the content itself.

### `_meta/observations.md`

Working notes for the profile (see `getting-to-know-me.md`). Leave it out of any bundle that crosses a boundary; `catalog.py bundle` excludes it.
