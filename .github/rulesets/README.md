# Repository rulesets

`merge-gate-main.json` is the ruleset behind AGENTS.md "Merge gate on main" (owner, 2026-12-12). Cloud agent sessions cannot change repository settings, so the owner applies it once:

- **With the GitHub CLI** (signed in as the owner), at the repository root:
  `gh api -X POST repos/trbremm/creepy-crawlers/rulesets --input .github/rulesets/merge-gate-main.json`
  To change it later: `gh api repos/trbremm/creepy-crawlers/rulesets` lists the id, then `gh api -X PUT repos/trbremm/creepy-crawlers/rulesets/<id> --input .github/rulesets/merge-gate-main.json`.
- **In the browser:** Settings → Rules → Rulesets → New ruleset → Import a ruleset, and pick this file. Or by hand: name "Merge gate on main", enforcement Active, no bypass list, target the default branch; tick "Restrict deletions", "Block force pushes", and "Require status checks to pass" with "Require branches to be up to date before merging", adding the checks `quickstart`, `compiler-replay`, `toy-boards`, `density`, `repo-checks`.

The check names are the `name:` of jobs in `.github/workflows/`. Every one of them runs on every pull request; a required check that does not run would leave a PR waiting forever. No review is required, so agents still merge their own green PRs. The bypass list stays empty because every agent works through the owner's account: a bypass for the owner would let them all skip it.
