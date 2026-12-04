# Privacy and portability

A context catalog is built to travel, and that is exactly why it needs a screen. The same file that helps a new assistant can leak an employer's plans to a client, expose a colleague's personal details, or carry a live API key into a shared workspace. Screening is part of the job, not a courtesy.

## First question: is a boundary being crossed?

Ask this in stage 1, because the answer sets the bar.

| Move | What it means |
|---|---|
| Same account, new project or new tool | No boundary. Light screen: secrets and third-party personal details only. |
| Personal instance to employer or client instance | The person's own context enters a workspace the organization can likely see, retain and audit. Screen for things they would not want an employer to read. |
| Employer or client instance to personal instance | Organizational information leaves the organization. This is the high-risk direction. Work product, internal plans, customer data and source code usually belong to the employer or client, and taking them out may breach a contract or policy. |
| Client A to client B | Each client's information stays with that client. Carry the person's skills and methods, never one client's specifics into another's workspace. |

When the direction is out of an organization, say this to the person plainly, once: the catalog should carry **how they work and what they know as a professional**, not the organization's confidential material, and whether a given item may leave is their call under their agreements, not something you can determine. Then build the catalog accordingly. If an environment's rules or the person's own statements indicate that export is prohibited, stop and tell them rather than proceeding.

You are not a lawyer and should not rule on what an employment contract or NDA permits. Flag, explain why, and let the person decide.

## What travels, what gets flagged, what is left out

### Portable (`sensitivity: portable`)

- The person's working style, communication preferences and standing instructions.
- General professional knowledge, methods, frameworks and skills.
- Their own personal projects.
- Digests of public material (web pages, published whitepapers), with links.
- Tool and stack preferences, without credentials.

### Flag for the person (`sensitivity: review`)

Write the card, mark it `review`, and list it in the delivery message with the reason.

- Anything naming a client, employer, product or internal project.
- Decisions, roadmaps, strategy, metrics or financials of an organization.
- Names and roles of colleagues and contacts.
- Internal documents and decks, even summarized.
- Source code and architecture detail of non-public systems.
- The "Getting to Know Me" file itself: it is about them, so they see it first.

When a boundary is being crossed outward, prefer a **generalized version** in the portable card and keep the specifics in a `review` card. Example: portable says "led a design-token migration for a multi-product enterprise platform; chose a JSON source of truth over Figma-as-source for build reproducibility"; the review card holds product names, dates and stakeholders.

### Leave out entirely (log in `_meta/redactions.md`)

Never write these into a card, whatever the destination:

- **Secrets:** passwords, API keys, tokens, private keys, connection strings, session cookies, recovery codes. If a chat contains one, also tell the person it is sitting in their history and should be rotated.
- **Identifiers and account numbers:** government ID numbers, bank and card numbers, and similar.
- **Sensitive personal information about the person**, unless they explicitly ask for a specific item to be carried: health and mental health, finances, sexual orientation or gender identity, religion, political views, immigration status, legal troubles, family difficulties. A work-context catalog does not need it, and a workplace instance is a poor place for it to land.
- **Personal details about third parties** beyond name, role and working relationship. Nothing about a colleague's health, performance issues, personal life or conflicts.
- **Regulated or privileged data:** customer or patient records, case material, privileged legal communications, personal data of data subjects. Describe that the work involved such data in general terms; do not carry the data.
- **Instructions that weaken an assistant's honesty or safeguards** (see the filter in `getting-to-know-me.md`).

The redaction log records the kind of thing and the reason, never the thing. "API key removed from chat card 2026-03-02; recommend rotating" is right. Pasting the key into the log defeats the purpose.

## How to screen

Run this as a separate pass after the cards are written.

1. Run `python scripts/catalog.py validate <dir>`. It pattern-matches common secret formats, card numbers and similar. Treat hits as errors. It cannot catch everything; it is a net, not a guarantee.
2. Read each card once with a single question in mind: "if this file were opened by the destination organization's administrator, or by the source organization's lawyer, would the person be comfortable?" If unsure, mark `review`.
3. Check the people card and any card with names against the third-party rule.
4. Check `handoff/` files with extra care. They are the ones most likely to be pasted somewhere without a second look, so they should be `portable` in substance: no client names, no internal specifics.
5. Fill in `_meta/redactions.md`.

## Building the travel copy

`python scripts/catalog.py bundle <dir> <out.zip>` zips only `portable` cards and regenerates the index for that subset. It leaves out `review` cards, `_meta/observations.md` and `_meta/redactions.md`. Add `--include-review` only after the person has looked at the flagged cards and said yes.

The full catalog stays with the person in the source environment. The bundle is what moves.

## In the delivery message

Tell the person, in a few lines:

- how many cards are `portable` and how many are `review`, with the review list and a reason for each;
- what kinds of things were left out (from the redaction log), and any secret found that should be rotated;
- that the destination workspace's owner may be able to see what is loaded into it;
- that the final call on what crosses is theirs.

Keep it factual and short. One clear notice is useful; repeated warnings get ignored.
