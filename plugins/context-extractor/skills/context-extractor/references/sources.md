# Source playbooks

How to reach, read and card each kind of source. Tool names differ between environments and change over time, so each section describes the capability to look for. Check what you actually have before promising coverage, and record anything out of reach in `_meta/extraction-log.md`.

## Contents

1. Know your environment
2. Claude Projects
3. Individual chats
4. Folders of documents
5. Web URLs
6. Whitepapers
7. Presentations
8. When a source is out of reach

---

## 1. Know your environment

| Environment | Chat history | Project knowledge | Local files |
|---|---|---|---|
| Claude app (chat, web or desktop) | Past-chat tools: search by topic, list by recency, open a conversation | Project tool or docs shown in context; custom instructions are in your context | Uploaded attachments; a connected folder if the desktop app is linked |
| Claude Code / Cursor on the person's machine | Local session transcripts (see section 3) | `CLAUDE.md`, `AGENTS.md`, `.cursor/rules/`, memory files, the repo itself | Direct filesystem access |
| Any environment, no history tools | An account data export the person downloads and attaches (see section 8) | Pasted or attached | Attached |

Two limits to know and to tell the user about up front:

- **Project scope.** Inside a Claude Project, past-chat tools usually see only that Project's chats. Outside any Project, they see only non-project chats. "All my projects" therefore means running the extraction once per Project (the catalogs merge cleanly, one folder per project) or working from a data export.
- **Listing caps.** Recency listing is paged and has a practical ceiling. Count what you listed, compare it with what the person expects, and say so if history clearly goes back further than you reached.

## 2. Claude Projects

A Project has four layers. Capture each.

1. **Custom instructions** (what the person told Claude to do in this Project). These are standing preferences in their purest form. Card them in `projects/<slug>/overview.md` and feed them into `profile/standing-instructions.md`.
2. **Project knowledge docs.** List them, read each, and write one source card per doc under `sources/documents/` (or summarize small ones inside the project overview). Record doc name and date.
3. **Chat history.** The main event. Method:
   - List all chats in the Project by recency, paging until the list ends or the tool stops. Record title and date of each in the log.
   - Run several topic searches using words from the Project description, doc titles and chat titles, to surface older chats that listing missed.
   - Triage: mark each chat `central` (decisions, long working sessions, corrections), `supporting` (one-off questions that add a fact or two), or `skip` (trivial, duplicate, abandoned after one message).
   - Read `central` chats in full, start to end where the tools allow, and give each its own chat card. Fold `supporting` chats into the timeline with one line each. List `skip` chats in the log only.
4. **Project memory**, if the environment has it. Treat as high-signal summary, but verify surprising items against the chats.

Then write the project-level cards (overview, timeline, decisions, open threads, artifacts) from the chat cards, not from memory of reading.

Reading order that works: newest five chats first (current state), then oldest three (origin and original intent), then the rest by centrality. This gives the arc early, so later chats are read with the right frame.

## 3. Individual chats

**In the Claude app.** If the chat is the current one, it is in your context: card it directly. If the person points at another chat by link or title, open it with the conversation-reading tool; if only a title is given, search for it first.

**In Claude Code.** Session transcripts are typically stored as JSONL under `~/.claude/projects/<encoded-project-path>/`, one file per session. Confirm by listing the directory rather than assuming, since locations change between versions. Each line is one event; user and assistant messages carry the text, tool calls can mostly be skipped. Read with a small script that prints role, timestamp and text, so you are not paging raw JSON. Also read `~/.claude/CLAUDE.md` and the project's `CLAUDE.md`: those are the person's standing instructions for Claude Code.

**In Cursor.** Look for `.cursor/rules/`, `.cursorrules` and `AGENTS.md` in the repo. These hold standing instructions. Cursor chat history is not reliably readable from disk; ask the person to export or paste what matters.

**What to pull from any chat** (this is the chat card, see `card-schema.md`):

- The goal: what the person was trying to get done.
- The outcome: what was produced or concluded. Link or name the artifact.
- Decisions the person made, with the reason given.
- Corrections: every time they redirected the assistant. These are the richest signal about preferences.
- Facts about their world: people, systems, constraints, deadlines.
- Open threads: anything left unfinished or explicitly deferred.

Skip the mechanics (which tool ran, how many retries) unless a hard-won workaround is worth keeping.

## 4. Folders of documents

1. List the folder recursively first. Record every file with type and size in the log.
2. Group by apparent purpose (specs, research, meeting notes, data, drafts). Ignore build output, dependencies, caches, binaries and `.git`.
3. Triage by filename, modified date and first page. Newest and most-referenced documents first.
4. Read each with the right tool for its type: PDFs with a PDF text extractor (rasterize pages if it is scanned or layout-heavy), Word files via a docx reader or `pandoc`, spreadsheets via a spreadsheet library (card the structure and meaning of the sheets, not the rows), plain text and Markdown directly.
5. One source card per document that matters, under `sources/documents/`. For a set of near-duplicates or versions, card the latest and note the lineage in one line.
6. If the folder has its own structure that carries meaning (by client, by quarter), mirror it one level deep under `sources/documents/`.

For folders with hundreds of files, card the top 20 to 40 by importance, and list the rest in the log with one line each. Say so in the README.

## 5. Web URLs

1. Fetch the page with the web-fetch tool. If it fails (login wall, blocked, script-rendered), try a browser tool if you have one; otherwise mark it `unreachable` and ask the person to save the page as PDF and attach it. Do not route around a site that declines access.
2. Record: title, author or publisher, publication date if shown, the URL, and the date you retrieved it. Web pages change; the retrieval date tells the reader which version this digest reflects.
3. Card under `sources/web/`: what the page argues or documents, the specifics worth keeping (numbers, definitions, steps), and why it matters to the person's work if that is known.
4. Summarize in your own words and link back. Do not paste the article.
5. A documentation site or multi-page resource: card the entry page, list the sub-pages that matter with one line each, and fetch more only if the person's work depends on them.

## 6. Whitepapers

Whitepapers and research papers have a predictable shape. Use it.

- **Citation**: title, authors, organization, date, version, link or filename.
- **The claim**: the thesis in two or three sentences.
- **Evidence and method**: how they support it; sample sizes, data sources, benchmarks.
- **Key findings**: the specific numbers and results, each with page or section reference so a reader can verify.
- **Definitions and frameworks**: terms or models the paper introduces (also add these to `knowledge/glossary.md`).
- **Limitations and bias**: what the paper does not show, and who published it. A vendor whitepaper is marketing with footnotes; say whose it is.
- **Relevance**: how this connects to the person's projects, if known.

Read the abstract, introduction and conclusion first, then figures and tables, then the body. For long papers (over 40 pages), card it as a parent card plus one card per major section under `sources/whitepapers/<slug>/`.

## 7. Presentations

A deck is an argument in sequence, and half of it is often in the speaker notes.

- Extract slide text **and** speaker notes (`python-pptx`, or a pptx-reading skill if one is available). For PDF-exported decks, extract text, and rasterize slides whose content is mostly visual.
- Look at charts and diagrams, do not just read their titles. Describe what each key visual shows and the number or relationship it conveys.
- Card under `sources/presentations/`:
  - **Context**: who presented, to whom, when, for what purpose, if known.
  - **Narrative arc**: the storyline in five to eight lines.
  - **Slide-by-slide outline**: one line per slide or per section for long decks, noting slide numbers.
  - **Key data and claims**: with slide numbers.
  - **Asks and decisions**: what the deck wants from its audience.
  - **Voice and visual conventions**, if the deck is the person's own work: this feeds the profile (how they structure an argument, how dense their slides are).

If the person authored the deck, it is evidence of how they think and present. Note that in `_meta/observations.md`.

## 8. When a source is out of reach

Do not quietly shrink the job. Pick the best fallback, tell the person, and log it.

| Problem | Fallback |
|---|---|
| Need chats from other Projects | Run this skill inside each Project and merge the folders; or use an account data export |
| No past-chat tools at all | Ask the person to request an account data export (Claude settings, privacy or data controls section) and attach the archive; it typically contains conversations and projects as JSON. Inspect the files before assuming their structure, then parse with a script |
| History goes back further than listing reaches | Use topic searches with terms from early work; ask the person for the names of older chats that mattered |
| Page will not load | Ask for a saved PDF or pasted text |
| Scanned PDF or image-only slides | Rasterize and read the pages visually; run OCR if available; mark confidence `medium` |
| File too large to read whole | Read structure first (table of contents, headings, sheet names), then the sections that matter; record which parts were read |
| Employer or client system forbids export | Stop and tell the person. See `privacy-and-portability.md` |
