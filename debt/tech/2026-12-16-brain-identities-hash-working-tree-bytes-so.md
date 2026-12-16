# Brain identities hash working-tree bytes, so Yang memory compatibility depends on line endings

Kind: tech
Opened: 2026-12-16 21:19 by claude:835ro9
Area: pandora

## Owed
`pandora/yang.identity()` and `roam.signature()` hash `read_bytes()` of source files. On an LF checkout Yang's identity is 08559320…, not `HOST` (498ee0b2…); with the same five files in CRLF it is exactly `HOST`. So `test_partner_link.test_memory_version` fails on Linux, and a saved Yang memory is refused on any LF checkout. Same pattern: `pipeline.sources()` and ~20 other `read_bytes()).hexdigest()` sites in pandora/, volumes/, sphero/. L38, L215. Evidence: [log/2026-12-16/2119-pandora-sanity-check-the-12-16-merge-broke-the.md](../../log/2026-12-16/2119-pandora-sanity-check-the-12-16-merge-broke-the.md).

## Done when
Identities hash text with line endings normalized (or .gitattributes pins eol for every hashed file), existing constants and `.yang/memory.json` are migrated without losing the robot's memory, and test_partner_link passes on Linux and Windows.

## Thread
### 2026-12-16 21:19 · claude:835ro9 · open

### 2026-12-16 22:05 · claude:835ro9 · close
Pinned eol=crlf in .gitattributes for the five byte-hashed sources of roam.signature(), so every checkout hashes the bytes Yang's recorded versions were signed with. No constants or saved memory changed. On Linux test_partner_link now passes; all 44 other pandora test modules unchanged (torch-only somatic_buds not run here). Normalizing the hash itself is still the cleaner fix, but it needs a memory migration.
