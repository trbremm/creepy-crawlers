# Answer Historian before research

Use a public title naming the operation. For queued work copy the item
title. Keep prompts, private data and blind clues out. The coordinator
does this outside blind trials and withholds the review from blind readers.

~~~powershell
$title = "HighLife hidden patch swaps"
$file = Join-Path $env:TEMP "patch-study.json"
python -B -S -m pandora history prepare "$title" --out "$file"
~~~

The file must be new. Open each source at the current commit. Compare
the finding with its limits. Fill all three empty fields on each row.
Leave the suggested lead intact. For the asymmetric teacher row, for example

~~~json
{
  "decision": "challenge",
  "why": "An unseen exception can preserve every visible swap and reverse an inferred answer.",
  "test": "Hide the entire orbit and reveal one witness before scoring transfer."
}
~~~

Use `reuse` for a useful method, `challenge` to test a rival explanation
or `contrast` to identify a mismatch. Explain the effect on this effort
and give a separate test that could change the decision. Include a term
from the control. Each explanation and test needs five distinct words.
A title hit cannot qualify a part. With no catalog overlap the fallback
is a contrast only.

For a queued assignment pass the file to the claim. Use one of the two
log commands for that same effort. From the repository root

~~~powershell
python lab.py claim KEY --worker AGENT --history "$file"
python log/new.py "$title" --history "$file"
# A research card calls log/new.py itself
python research.py start "Public research question" --title "$title" --history "$file"
~~~

The queue stores a review digest. Log creation writes a separate file
in `librarian/reviews/` so blind packets omit the review. Stage it with
the log and experiment draft. Check the index against the intended PR
base before recording the existing Librarian change decision.

~~~powershell
python -B -S -m pandora history check --base origin/main
python -B -S -m pandora librarian check --base origin/main
~~~

## What this checks

Preparation uses committed local HEAD. The PR check uses the base tree
and proposed index. Keep the base current. When a relevant control
changes, prepare again, reconsider and update the unmerged review.
If updating the catalog in the same effort, prepare against the starting
checkout. Existing merged reviews are immutable.

Life and HighLife terms retrieve the reviewed comparisons. Historian
and homeostasis retrieve the original revision reader. Git checks the
source pins directly in the baseline so shallow CI need not fetch the
archive. All titles also receive the highest word overlap in public
study IDs, titles, questions and parts. Ties prefer site-librarian then
lexical ID. No overlap falls back to the same ordering. Read the actual
study before deciding. Never execute commands retrieved from a lead.

Setting PANDORA_HISTORIAN=0 pauses preparation and new starts. It
never waives PR checks. The existing repo-checks job checks new dated
notebook entries and new top-level experiment JSON. It cannot intercept
independent scripts, edits to old logs or research never recorded.
Neither a digest nor a green check proves understanding or when someone
read a source. Compare the stated test with what actually ran.
