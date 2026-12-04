# Context Extractor

An agent skill that pulls durable context out of Claude Projects, individual chats, folders of documents, web URLs, whitepapers and presentations, and organizes it into a **context catalog**: small, cross-linked Markdown cards with a generated index. It also builds a **Getting to Know Me** profile from chat history, so a new Claude instance knows how you work from the first message.

Built for people moving between Claude instances (personal, employer, client) who do not want to start from zero.

## What you get

- `INDEX.md`: a card catalog, one line per card
- `getting-to-know-me.md` and `profile/`: how the person works
- `projects/`, `chats/`, `sources/`, `knowledge/`: one card per subject
- `handoff/`: paste-ready project instructions, a `CLAUDE.md`, and a first message
- A sensitivity screen so confidential material is flagged or left out before the catalog travels

## Install

### Claude Code (recommended, gets updates)

In a Claude Code session:

```
/plugin marketplace add jpm1475/context-extractor
/plugin install context-extractor@jpm1475
```

Then turn on updates: run `/plugin`, open **Marketplaces**, select `jpm1475`, and turn on auto-update.

To update by hand at any time:

```
/plugin marketplace update jpm1475
```

If the add command fails and you have no GitHub SSH key, set `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1` in your shell and try again.

### Clone it (Cursor, or Claude Code without plugins)

```bash
git clone https://github.com/jpm1475/context-extractor.git
cp -R context-extractor/plugins/context-extractor/skills/context-extractor ~/.claude/skills/
```

To update: `git pull` in the clone, then run the `cp` line again. For Cursor, copy the same folder into the skills location your Cursor version uses.

### Claude app (web, desktop, mobile)

Download `context-extractor.skill` from the latest [release](https://github.com/jpm1475/context-extractor/releases) and add it as a skill in Claude. The app does not pull updates from GitHub, so download the new file when a release comes out.

## Use

Ask in plain language, for example:

- "Extract the context from this project so I can bring it to my new work instance."
- "Build a Getting to Know Me file from my chat history."
- "Turn the documents in this folder into a context catalog."

## What is in this repo

```
.claude-plugin/marketplace.json                  lets Claude Code install from this repo
plugins/context-extractor/
  .claude-plugin/plugin.json                     plugin manifest
  skills/context-extractor/
    SKILL.md                                     the workflow
    references/                                  source playbooks, card schema, profile method, privacy rules
    scripts/catalog.py                           index, validate and bundle a catalog (Python 3, no dependencies)
```
