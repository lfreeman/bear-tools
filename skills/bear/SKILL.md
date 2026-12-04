---
name: bear
description: Search and retrieve notes from Bear.app via the local `bear` CLI. Use when the user asks to find, look up, recall, or pull information from "my bear notes", "my notes", "what I wrote about X", "did I take notes on Y", or otherwise references their Bear note archive. Do NOT use for general web research, code in this repo, or external knowledge.
---

# bear

Find information in a Bear.app note archive using the local `bear` CLI.

## Tools

The `bear` CLI is installed globally (via `uv tool install -e .` from this repo). Two commands matter for this skill:

- `bear search <term> --limit N -o json` — keyword search over title + body. Returns metadata only (title, identifier, dates) — **NO body text**. `<term>` is a substring; SQL `LIKE %term%`. Case-sensitive on macOS Bear DB. `<term>` with spaces must be quoted.
- `bear get <identifier> -o json` — fetch one note's full content including the `text` field. Returns exit 1 if not found.

Always pass `-o json` so output is machine-parseable. Pipe through `jq` when you only need a few fields.

## Workflow

When the user asks about a topic in their notes:

### 1. Search with several related terms

Bear's search is literal substring matching, so a single keyword often misses related content:
search the user's term plus the synonyms, abbreviations and co-occurring library or function
names a note on the subject would likely contain.

### 2. Run searches in parallel

Run all `bear search` calls in a single message with parallel Bash tool uses. Use `--limit 30` per term unless the user wants more.

```bash
bear search "geohash" --limit 30 -o json
bear search "postgis" --limit 30 -o json
bear search "lat/lon" --limit 30 -o json
# ...
```

### 3. Merge and rank candidates

- Parse each JSON array
- Dedupe by `identifier`
- Rank by: (a) how many search terms matched the same note, (b) how recently `modification_date` is, (c) how relevant the `title` looks
- Pick the top 3-5 candidates to fetch in full

Don't fetch every hit — note bodies can be long and burn context.

### 4. Fetch full bodies in parallel

Run `bear get <id> -o json` for the top candidates in parallel.

### 5. Synthesize the answer

- Quote relevant snippets with the note title in **bold**
- If the body has the answer, summarize it; quote verbatim only when wording matters
- Cite identifiers so the user can `bear get <id>` themselves or open in Bear via `open "bear://x-callback-url/open-note?id=<id>"`
- If nothing relevant turned up after 3-6 search variants, **say so plainly** — don't invent context

## Examples

**User:** "find any information related to geohash in my bear notes"

You should:
1. Search in parallel for: `geohash`, `geospatial`, `postgis`, `h3`, `lat/lon`, `to_spherical_geography`
2. Merge identifiers, pick top 5 by relevance
3. `bear get` the top 5 in parallel
4. Summarize what each note says about geohashing, with titles cited

**User:** "did I take notes on the cleanroom feed feature?"

You should:
1. Search for: `cleanroom`, `cleanroom feed`, `B2-8141` (if that style of ticket ID is hinted)
2. Fetch top hits, summarize

## Things that mislead

- `bear search` returns no body text, so its results alone answer only from titles — fetch the notes you rely on.
- Note bodies can be long; fetch the likely candidates, not every hit.
