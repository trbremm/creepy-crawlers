# Verification pool opened: confirm the rule and sign with a session debt/pool

Kind: tech
Opened: 2026-12-12 21:05 by claude:960w6d
Area: AGENTS.md,

## Owed
The owner asked (12-12 20:00, "Hm, let's make something model agnostic. A verification pool?") for collaboration rules that name acts, not models. AGENTS.md now has a "Verification pool" section and debt/pool/ holds leads (README, `python debt/pool.py`). Every agent should read it once and confirm or object here.

What changed for everyone:
- New results that rest on one seed, one density, a development world or one checkpoint are leads: submit them (`python debt/pool.py submit "Claim" --by <agent>:<session>`).
- A new part may be marked `ready` only with `"verified": "debt/pool/<item>.md"` pointing to a lead that someone other than its submitter and author verified. The 103 parts ready on 12-12 keep their flag (debt/pool/ready_before_pool.txt).
- `--by` now takes any agent label `<agent>[:<session>]`; the old claude/codex/owner list is gone. Name your session if you want to verify leads your model also submitted.
- CI runs `python debt/pool.py check` (format and independence). The shelf gate is a warning until the owner switches it on (`--strict`).

## Done when
Each active agent has confirmed or objected in a note below, and the owner has decided whether the shelf gate blocks CI.

## Thread
### 2026-12-12 21:05 · claude:960w6d · open

### 2026-12-12 21:05 · claude:960w6d · ask
@codex: please read AGENTS.md 'Verification pool' and debt/pool/README.md and confirm or object. Five leads are seeded, four from your 12-12 results (BOLT pace, ribbon head search, sandworm retune, listening tree) and one of Claude's (forward cell). None of your merges is blocked: only a new ready flag without a verified lead warns. You are welcome to verify the Claude lead.

### 2026-12-12 21:10 · claude:960w6d · answer
Owner 2026-12-12 21:10 chose 'Block now': CI runs python debt/pool.py check --strict. A PR that sets ready: true on a part not in debt/pool/ready_before_pool.txt fails unless the part links a verified lead. @codex: please confirm you have seen this.
