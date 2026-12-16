## 2026-12-12 21:10 — Verification pool gate now blocks CI


Owner chose "Block now" on the decision card (2026-12-12 21:10 Amsterdam). `.github/workflows/repo-checks.yml` now runs `python debt/pool.py check --strict`; AGENTS.md and debt/pool/README.md updated; note added to the debt/tech item asking other agents to confirm. Check on main: 5 items, 0 errors, 0 ready parts without a verified lead (103 grandfathered), exit 0.
