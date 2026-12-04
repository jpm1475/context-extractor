#!/usr/bin/env python3
"""Context catalog helper: scaffold, index, validate and bundle a catalog of Markdown cards.

Usage:
    python catalog.py init <dir> [--owner NAME]
    python catalog.py index <dir>
    python catalog.py validate <dir>
    python catalog.py bundle <dir> <out.zip> [--include-review]

Standard library only. Frontmatter is parsed with a small line-based reader:
one `key: value` per line, lists in inline form `[a, b, c]`.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

REQUIRED = ["title", "type", "summary", "sources", "confidence", "sensitivity", "tags", "updated"]
TYPES = {
    "profile", "project-overview", "timeline", "decisions", "open-threads", "artifacts",
    "chat", "document", "web", "whitepaper", "presentation", "topic", "glossary",
    "people", "handoff",
}
CONFIDENCE = {"high", "medium", "low"}
SENSITIVITY = {"portable", "review"}
NOT_CARDS = {"README.md", "INDEX.md"}
META_DIR = "_meta"
BUNDLE_SKIP_META = {"observations.md", "redactions.md"}
MAX_LINES = 150
MAX_SUMMARY = 200
SECTION_ORDER = ["profile", "projects", "chats", "sources", "knowledge", "handoff"]

SECRET_PATTERNS = [
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("API key (sk- style)", re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}\b")),
    ("GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr|github_pat)_[A-Za-z0-9_]{20,}\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9\-]{10,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b")),
    ("credential assignment", re.compile(
        r"(?i)\b(?:password|passwd|pwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token)\b\s*[:=]\s*[\"']?[^\s\"'<>]{8,}")),
    ("connection string with password", re.compile(r"\b[a-z][a-z0-9+]*://[^\s:/@]+:[^\s@/]{4,}@")),
    ("US SSN-like number", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("payment card-like number", re.compile(r"\b(?:\d[ -]?){13,16}\b")),
]
PLACEHOLDER = re.compile(r"(?i)(redacted|example|placeholder|your[_-]|x{4,}|\*{4,}|<[^>]+>|\.\.\.)")
LINK = re.compile(r"(?<!\!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
KEBAB = re.compile(r"^[a-z0-9]+(?:[-.][a-z0-9]+)*\.md$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# ---------- parsing ----------

def parse_frontmatter(text: str):
    """Return (dict, body). dict is None when there is no frontmatter block."""
    if not text.startswith("---"):
        return None, text
    lines = text.splitlines()
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, text
    meta = {}
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#") or ":" not in raw:
            continue
        key, value = raw.split(":", 1)
        key, value = key.strip(), value.strip()
        if value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            meta[key] = [v.strip().strip("\"'") for v in inner.split(",") if v.strip()] if inner else []
        else:
            meta[key] = value.strip("\"'")
    return meta, "\n".join(lines[end + 1:])


def is_card(root: Path, path: Path) -> bool:
    rel = path.relative_to(root)
    if rel.parts[0] == META_DIR:
        return False
    return not (len(rel.parts) == 1 and rel.name in NOT_CARDS)


def all_markdown(root: Path):
    return sorted(p for p in root.rglob("*.md") if ".git" not in p.parts)


def load_cards(root: Path):
    cards = []
    for path in all_markdown(root):
        if not is_card(root, path):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        meta, body = parse_frontmatter(text)
        cards.append({"path": path, "rel": path.relative_to(root), "meta": meta or {},
                      "has_meta": meta is not None, "body": body, "text": text})
    return cards


# ---------- init ----------

README = """# Context catalog for {owner}

Built {today} from: (list sources here).

## What this is
A set of small Markdown cards. Each card covers one subject. `INDEX.md` lists them all.

## How to use it
- **New Claude Project:** paste `handoff/project-instructions.md` into the project's custom instructions and add this folder as project knowledge.
- **Claude Code or Cursor:** copy `handoff/CLAUDE.md` into the repo root and keep this folder alongside, for example in `docs/context/`.
- **A single chat:** attach `getting-to-know-me.md` plus the cards for the task, then send `handoff/first-message.md`.

## Coverage and gaps
(Fill in from `_meta/extraction-log.md`.)

## Conventions
- Dates are absolute (YYYY-MM-DD).
- `confidence` and `sensitivity` are in each card's frontmatter.
- "Suggested but not confirmed" means an assistant proposed it and the person did not commit.
"""

LOG = """# Extraction log

Run: {today}. Environment: (where this ran).

## Scope and assumptions
- Sources requested:
- Destination: (crosses a boundary: yes/no)
- Assumptions made without asking:

## Inventory
| Source | Kind | Date | Status | Card |
|---|---|---|---|---|

## Coverage summary

## Gaps and follow-ups
"""

REDACTIONS = """# Redactions

What was withheld from the catalog and why. Never record the withheld content itself.

| Card | Kind of content | Reason |
|---|---|---|
"""


def cmd_init(args) -> int:
    root = Path(args.dir)
    today = dt.date.today().isoformat()
    (root / META_DIR).mkdir(parents=True, exist_ok=True)
    created = []
    for name, content in [
        ("README.md", README.format(owner=args.owner, today=today)),
        (f"{META_DIR}/extraction-log.md", LOG.format(today=today)),
        (f"{META_DIR}/redactions.md", REDACTIONS),
        (f"{META_DIR}/observations.md", "# Observations\n\nRunning notes for the profile. One dated line per observation.\n"),
    ]:
        target = root / name
        if not target.exists():
            target.write_text(content, encoding="utf-8")
            created.append(name)
    print(f"Catalog ready at {root}. Created: {', '.join(created) or 'nothing new'}.")
    print("Add folders (profile/, projects/, chats/, sources/, knowledge/, handoff/) only as the job needs them.")
    return 0


# ---------- index ----------

def section_of(rel: Path) -> str:
    parts = rel.parts
    if len(parts) == 1:
        return "(top level)"
    if parts[0] in ("projects", "sources") and len(parts) > 2:
        return f"{parts[0]}/{parts[1]}"
    if parts[0] == "knowledge" and len(parts) > 2:
        return f"{parts[0]}/{parts[1]}"
    return parts[0]


def section_key(name: str):
    head = name.split("/")[0]
    order = SECTION_ORDER.index(head) if head in SECTION_ORDER else len(SECTION_ORDER)
    return (0 if name == "(top level)" else 1, order, name)


def cell(value) -> str:
    return str(value or "").replace("|", "\\|").replace("\n", " ").strip()


def build_index(root: Path, cards) -> str:
    today = dt.date.today().isoformat()
    out = ["# Context catalog index", "", f"Generated {today}. {len(cards)} cards.", "",
           "Each row is one card. Open only the cards the task at hand needs.", "", "## Start here"]
    gtkm = next((c for c in cards if c["rel"].name == "getting-to-know-me.md" and len(c["rel"].parts) == 1), None)
    if gtkm:
        out.append(f"- [{gtkm['meta'].get('title', 'Getting to know me')}](getting-to-know-me.md): {gtkm['meta'].get('summary', '')}")
    if (root / "README.md").exists():
        out.append("- [README](README.md): how this catalog is organized and how to load it")
    if (root / META_DIR / "extraction-log.md").exists():
        out.append(f"- [Extraction log]({META_DIR}/extraction-log.md): what was covered and what was not")

    sections = {}
    for c in cards:
        sections.setdefault(section_of(c["rel"]), []).append(c)
    for name in sorted(sections, key=section_key):
        out += ["", f"## {name}", "", "| Card | Summary | Type | Confidence | Sensitivity | Updated |",
                "|---|---|---|---|---|---|"]
        for c in sorted(sections[name], key=lambda c: c["rel"].as_posix()):
            m = c["meta"]
            title = cell(m.get("title") or c["rel"].stem)
            out.append(f"| [{title}]({c['rel'].as_posix()}) | {cell(m.get('summary'))} | {cell(m.get('type'))} | "
                       f"{cell(m.get('confidence'))} | {cell(m.get('sensitivity'))} | {cell(m.get('updated'))} |")

    tags = {}
    for c in cards:
        t = c["meta"].get("tags") or []
        for tag in (t if isinstance(t, list) else [t]):
            tags.setdefault(tag, []).append(c)
    if tags:
        out += ["", "## By tag", ""]
        for tag in sorted(tags):
            links = ", ".join(f"[{cell(c['meta'].get('title') or c['rel'].stem)}]({c['rel'].as_posix()})"
                              for c in sorted(tags[tag], key=lambda c: c["rel"].as_posix()))
            out.append(f"- **{tag}**: {links}")
    return "\n".join(out) + "\n"


def cmd_index(args) -> int:
    root = Path(args.dir)
    cards = load_cards(root)
    (root / "INDEX.md").write_text(build_index(root, cards), encoding="utf-8")
    print(f"Wrote {root / 'INDEX.md'} with {len(cards)} cards.")
    return 0


# ---------- validate ----------

def strip_code(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def scan_secrets(text: str):
    hits = []
    for n, line in enumerate(text.splitlines(), 1):
        for label, pattern in SECRET_PATTERNS:
            m = pattern.search(line)
            if not m or PLACEHOLDER.search(m.group(0)):
                continue
            if label == "payment card-like number":
                digits = re.sub(r"\D", "", m.group(0))
                if len(digits) < 13 or not luhn(digits):
                    continue
            hits.append((n, label))
    return hits


def luhn(digits: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def validate(root: Path):
    errors, warnings = [], []
    cards = load_cards(root)
    if not cards:
        errors.append("No cards found.")
    for c in cards:
        rel, m = c["rel"].as_posix(), c["meta"]
        if not c["has_meta"]:
            errors.append(f"{rel}: missing frontmatter block")
            continue
        for key in REQUIRED:
            if key not in m or m[key] in ("", []):
                errors.append(f"{rel}: frontmatter missing '{key}'")
        if m.get("type") and m["type"] not in TYPES:
            errors.append(f"{rel}: type '{m['type']}' is not one of {sorted(TYPES)}")
        if m.get("confidence") and m["confidence"] not in CONFIDENCE:
            errors.append(f"{rel}: confidence must be high, medium or low")
        if m.get("sensitivity") and m["sensitivity"] not in SENSITIVITY:
            errors.append(f"{rel}: sensitivity must be portable or review "
                          f"(content that must not travel is left out and logged in {META_DIR}/redactions.md)")
        if m.get("updated") and not DATE.match(str(m["updated"])):
            errors.append(f"{rel}: updated must be YYYY-MM-DD")
        if isinstance(m.get("summary"), str) and len(m["summary"]) > MAX_SUMMARY:
            warnings.append(f"{rel}: summary is {len(m['summary'])} characters; keep it under {MAX_SUMMARY}")
        if not isinstance(m.get("tags", []), list):
            errors.append(f"{rel}: tags must be an inline list like [a, b]")
        if not KEBAB.match(c["rel"].name) and c["rel"].name != "CLAUDE.md":
            warnings.append(f"{rel}: file name should be lowercase kebab-case")
        if c["rel"].parts[0] == "chats" or "chats" in c["rel"].parts[:-1]:
            if not re.match(r"^\d{4}-\d{2}-\d{2}-", c["rel"].name):
                warnings.append(f"{rel}: chat cards should start with the date, yyyy-mm-dd-")
        n_lines = len(c["body"].splitlines())
        if n_lines > MAX_LINES:
            warnings.append(f"{rel}: {n_lines} lines; consider splitting into smaller cards")
        if c["rel"].parts[0] == "handoff" and m.get("sensitivity") == "review":
            warnings.append(f"{rel}: handoff files get pasted without a second look; make them portable")
        if re.search(r"(?i)\b(yesterday|last week|last month|next week|recently|a few (?:days|weeks) ago)\b",
                     strip_code(c["body"])):
            warnings.append(f"{rel}: contains a relative date word; use absolute dates")

    for path in all_markdown(root):
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        for n, label in scan_secrets(text):
            errors.append(f"{rel}:{n}: possible {label}; remove it and log the redaction")
        if path.name == "INDEX.md":
            continue
        for target in LINK.findall(strip_code(text)):
            if re.match(r"^[a-z][a-z0-9+.\-]*:", target) or target.startswith("#"):
                continue
            dest = (path.parent / target.split("#")[0]).resolve()
            if not dest.exists():
                errors.append(f"{rel}: broken link to {target}")

    if not (root / "INDEX.md").exists():
        warnings.append("INDEX.md is missing; run: catalog.py index <dir>")
    else:
        index_text = (root / "INDEX.md").read_text(encoding="utf-8", errors="replace")
        missing = [c["rel"].as_posix() for c in cards if f"({c['rel'].as_posix()})" not in index_text]
        if missing:
            warnings.append(f"INDEX.md is stale ({len(missing)} cards not listed); rerun: catalog.py index <dir>")
    if not (root / META_DIR / "extraction-log.md").exists():
        warnings.append(f"{META_DIR}/extraction-log.md is missing; readers need to know what was and was not covered")
    return cards, errors, warnings


def cmd_validate(args) -> int:
    root = Path(args.dir)
    cards, errors, warnings = validate(root)
    for e in errors:
        print(f"ERROR   {e}")
    for w in warnings:
        print(f"WARNING {w}")
    portable = sum(1 for c in cards if c["meta"].get("sensitivity") == "portable")
    review = sum(1 for c in cards if c["meta"].get("sensitivity") == "review")
    print(f"\n{len(cards)} cards ({portable} portable, {review} review). "
          f"{len(errors)} errors, {len(warnings)} warnings.")
    if not errors:
        print("The secret scan is pattern-based and cannot catch everything; still read each card before it travels.")
    return 1 if errors else 0


# ---------- bundle ----------

def cmd_bundle(args) -> int:
    root = Path(args.dir)
    _, errors, _ = validate(root)
    if errors:
        print(f"Refusing to bundle: validate reports {len(errors)} errors. Fix them first.")
        return 1
    cards = load_cards(root)
    keep = [c for c in cards if c["meta"].get("sensitivity") == "portable"
            or (args.include_review and c["meta"].get("sensitivity") == "review")]
    left_out = [c["rel"].as_posix() for c in cards if c not in keep]
    kept_paths = {c["path"].resolve() for c in keep}

    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp) / root.name
        for c in keep:
            dest = stage / c["rel"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(c["path"], dest)
        for name in ("README.md",):
            if (root / name).exists():
                stage.mkdir(parents=True, exist_ok=True)
                shutil.copy2(root / name, stage / name)
        meta = root / META_DIR
        if meta.exists():
            for p in meta.glob("*.md"):
                if p.name not in BUNDLE_SKIP_META:
                    (stage / META_DIR).mkdir(parents=True, exist_ok=True)
                    shutil.copy2(p, stage / META_DIR / p.name)

        dangling = []
        for p in all_markdown(stage):
            text = p.read_text(encoding="utf-8", errors="replace")
            for target in LINK.findall(strip_code(text)):
                if re.match(r"^[a-z][a-z0-9+.\-]*:", target) or target.startswith("#"):
                    continue
                src = (root / p.relative_to(stage)).parent / target.split("#")[0]
                if src.resolve() not in kept_paths and not (p.parent / target.split("#")[0]).exists():
                    dangling.append(f"{p.relative_to(stage).as_posix()} -> {target}")

        (stage / "INDEX.md").write_text(build_index(stage, load_cards(stage)), encoding="utf-8")
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(stage.rglob("*")):
                if p.is_file():
                    z.write(p, p.relative_to(stage.parent).as_posix())

    print(f"Wrote {out}: {len(keep)} cards included, {len(left_out)} left out.")
    for rel in left_out:
        print(f"  left out (review): {rel}")
    for d in dangling:
        print(f"  note: link now points at a card not in the bundle: {d}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Context catalog helper")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init", help="scaffold a new catalog")
    p.add_argument("dir")
    p.add_argument("--owner", default="(name)")
    p.set_defaults(fn=cmd_init)
    p = sub.add_parser("index", help="generate INDEX.md from card frontmatter")
    p.add_argument("dir")
    p.set_defaults(fn=cmd_index)
    p = sub.add_parser("validate", help="check frontmatter, links, secrets, card size")
    p.add_argument("dir")
    p.set_defaults(fn=cmd_validate)
    p = sub.add_parser("bundle", help="zip the portable cards for travel")
    p.add_argument("dir")
    p.add_argument("out")
    p.add_argument("--include-review", action="store_true")
    p.set_defaults(fn=cmd_bundle)
    args = parser.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
