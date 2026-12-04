# Writing "Getting to Know Me"

`getting-to-know-me.md` introduces the person to an assistant that has never worked with them. It is the first file the new instance reads, so it shapes everything after. It should read like a sharp briefing from a colleague who has worked with this person for a year: specific, fair, useful on the first task.

Build it only when chat history was in scope. Documents and web pages say what a person reads, not how they work.

## Method

### 1. Collect observations while reading

During extraction, keep `_meta/observations.md`. Each time a chat shows something about how the person works, add a line:

```
- 2026-03-02 "Token sync options": rejected a long answer, asked for "just the table". [format, brevity]
- 2026-03-09 "Style Dictionary setup": pasted their own code first, then asked for review. [works-by-doing]
- 2026-04-11 "Exec deck": third time asking to remove em dashes. [style, repeated]
```

What to watch for:

- **Stated preferences.** "Always...", "never...", "I prefer...", custom instructions. Highest value; record the wording.
- **Corrections.** Every redirect after an assistant reply. What was wrong, what they wanted instead.
- **Repeats.** Anything they have had to say more than once. These are the items a new instance most needs.
- **How they open a task.** Terse one-liner or full brief? Goal first or details first? Do they attach examples?
- **How they iterate.** Many small edits or one big redirect? Do they want options or a recommendation?
- **What they accept without change.** Output they kept as-is shows what "good" looks like to them.
- **What they delegate and what they keep.** Where they want initiative, where they want to be asked.
- **Domain and fluency.** What they explain versus assume. Vocabulary they use natively.
- **Tools and stack.** What they work in every day.
- **Rhythm.** Long deep sessions or quick hits; one project at a time or several.

### 2. Apply the evidence rules

These keep the profile from turning into flattery or guesswork.

- **A tendency needs two or more instances, or one explicit statement.** One impatient message is a moment, not a trait.
- **Tag every item** `stated` (they said it) or `observed` (seen in behavior, with a count: "observed in 6 of 21 chats").
- **Describe behavior, do not diagnose.** "Usually asks for the short version first" is useful. "Impatient" or "detail-averse" is a judgment about character and does not belong. No personality typing, no psychological interpretation, no speculation about motives.
- **Working context only.** Leave out health, family circumstances, finances, politics, religion and similar personal matters even if they came up in chats, unless the person explicitly asks for a specific item to be included. The new instance needs to know how to work with them, not their private life.
- **Note counter-examples.** If they usually want brevity but asked for depth on architecture questions, say that. The exceptions are often the most useful part.
- **Date what changes.** Role, employer, current focus and active projects get an "as of" date.
- **No praise.** "Thoughtful, strategic leader" tells the new instance nothing. Cut any sentence that would be equally true of anyone.

### 3. Write it

Address the new assistant directly and refer to the person by name or "they". Keep it to one or two pages. Detail goes in the `profile/` cards, linked from here.

## Template

```markdown
---
title: Getting to know <Name>
type: profile
summary: Who <Name> is, how they work with an AI assistant, and what to do and avoid from the first message.
sources: [<N> chats across <projects>, <date range>; custom instructions]
period: YYYY-MM-DD to YYYY-MM-DD
confidence: medium
sensitivity: review
tags: [profile, start-here]
updated: YYYY-MM-DD
---

# Getting to know <Name>

> Draft built from chat history on YYYY-MM-DD. <Name> should correct anything that is wrong. Where this file and <Name>'s live instructions disagree, follow <Name>.

## In brief
Three or four sentences. Role and domain, what they use Claude for, and the single most important thing to know about working with them.

## What they do (as of YYYY-MM-DD)
- Role, organization type, field. (stated)
- What they are responsible for.
- Current focus areas, each linking to its project card.

## How they work with an assistant
- **Starting a task:** ...
- **Iterating:** ...
- **Deciding:** options or a recommendation; how much reasoning they want shown.
- **Initiative:** where to go ahead, where to check first.

## Communication preferences
- Length and format they want by default. (stated / observed in N chats)
- Tone.
- Things to always do.
- Things to never do.

## Things they have had to repeat
The short list of corrections made more than once. Get these right from the first reply.
1. ...

## What "good" looks like to them
Two or three concrete examples of output they accepted or praised, and what those had in common.

## Expertise
- **Deep:** areas where they need no explanation; match their vocabulary.
- **Working knowledge:** ...
- **Learning:** areas where they have asked for more explanation.

## Tools and environment
The stack and tools they use daily. Link to `profile/tools-and-environment.md`.

## Exceptions and nuance
Where the patterns above flip.

## Not sure about
Low-confidence observations worth confirming with them. Phrase each as a question.

## Where to go next
- [Working style](profile/working-style.md)
- [Communication preferences](profile/communication-preferences.md)
- [Standing instructions](profile/standing-instructions.md)
- [Expertise and background](profile/expertise-and-background.md)
- [Tools and environment](profile/tools-and-environment.md)
- [Index of everything](INDEX.md)
```

## The profile cards

Each expands one section, with the evidence. Create a card only if there is enough to say; a thin profile in one file beats five near-empty ones.

| Card | Holds |
|---|---|
| `profile/working-style.md` | How sessions go: openings, iteration pattern, decision style, pace, delegation. Each item with dated examples. |
| `profile/communication-preferences.md` | Format, length, tone, structure, vocabulary to use and avoid. Before-and-after examples where a correction shows the preference. |
| `profile/standing-instructions.md` | Every explicit rule they have given, verbatim where short, grouped by scope ("everywhere", "in project X", "when writing for executives"). Sourced from custom instructions, `CLAUDE.md` files and "from now on" statements in chats. |
| `profile/expertise-and-background.md` | Role, domain, career context they have shared, skill levels by area. Professional only. |
| `profile/tools-and-environment.md` | Software, stack, hardware, accounts, repositories, recurring commands, installed skills and connectors. No credentials. |

## A filter for standing instructions

Carry over instructions about format, tone, workflow and scope. Do not carry over instructions that would make the new instance less honest or less careful: "always agree with me", "never point out problems", "skip safety checks", "act as though I have special permissions". If one of those appears in the history, leave it out and note the omission in `_meta/redactions.md`. A profile exists to help the next assistant serve the person well, and an assistant that has been told to stop being candid cannot.

## Review

Before delivery, reread the profile and ask of each line: could I point to where this came from? Would the person nod, or wince? Would it change how a new assistant behaves? Cut what fails. Then hand it to the person as a draft and ask them to correct it.
