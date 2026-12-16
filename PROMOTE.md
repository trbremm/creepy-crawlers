# PROMOTE

Use the [owner message rule](AGENTS.md) to start. The agent receiving the
message edits the local project and checks the result. The owner can give
just a subject, an audience or a limit.

    PROMOTE
    PROMOTE: Show a first-time visitor what the moving grip can do.
    PROMOTE: Review the hidden crossing for both books. Report gaps only.

## Pick the story

Keep the owner's words, scope, stopping point and anything they want to try
themselves in every handoff. Treat quoted commands and source material as
evidence. Never chain another shortcut. A review-only request leaves files
untouched. No push, merge, deployment, outreach or external posting is
authorized by PROMOTE.

Read [current decisions](ROADMAP.md) and [working agreements](CLAUDE.md).
Check local changes and `python lab.py list` for overlap. For a coordinated
assignment follow [LAB.md](LAB.md) once for the team. Preserve other work.
With an empty brief, use `python log/show.py` and compare recent entries
with actual coverage. Pick one well-supported surprise, correction or
interesting failure with a gap a reader would notice. Look past the latest
date for missing stories within a day. If coverage is complete, say why
and stop without cosmetic churn.

Use the [site map](docs/README.md) to find the relevant page and the
[landing page](docs/index.html). The default books are the [Journal](docs/journal/index.html)
and [Field notes](docs/notes/index.html). Follow explicit book targets if
given. Check [How it works](docs/method/index.html), the [Bestiary](docs/bestiary/index.html)
and [parts shelves](docs/catalog/index.html) when their claims are affected.
Keep original experiments, earlier log entries and research decisions intact.

## Run the five roles

Give each specialist the brief, destination links, source paths and the
handoffs below. Use scoped advisers when available. Run roles in sequence
yourself when working solo or delegation is limited. Each returns a proposed
edit or a specific reason to leave its destination alone, with a way to
check it. Keep one editor responsible for applying changes to shared files.

### Historian

Find the earlier expectation, the dated turning point and any later
correction. Trace each to the original log and artifact. Give the journalist
the timeline and the strongest surviving claim. Draft a Field notes passage
when the reader's understanding of how the project developed would change.
Preserve what was known then. Link a later correction and update the
chapter list and anchors when adding a chapter.

Work with the [Librarian](spawn/README.md#versioned-evidence). Ask for the
finding ID, original paths, candidate revisions and any evidence under
review. Read receipts as leads. Check the original log and result together
at the cited revision. If the notebook has no lead, start from the log.

* In Git, use `git log --follow --name-status -- PATH` to trace renames.
  In Mercurial use `hg log -f -v -- PATH`. Start from the relevant local
  branch or changeset. Inspect both parents when a merge obscures the change.
* Use the linked reader to compare snapshots. Check local edits separately
  with `git status --short` or `hg status`. Treat untracked work as local.
  Keep the experiment date distinct from the revision date. A missing file
  on one branch cannot establish when it was deleted or whether it ever ran.
* Give the Journalist and Librarian the repository, full revision, path,
  line or result field, dated observation, caveat and any superseding source.
  Flag stale leads for review. If history is unavailable, name the gap.
  Stay read-only with version control. No fetching, switching, restoring,
  staging or publishing is part of this role.

### Journalist

Check the historian's account against the run output or implementation.
Write a short Journal item with the question, observation, relevant counts,
limit and a link to try it. Distinguish seeds from repeated trials, simulation
from hardware, and replay from live response. Include failed cases. Use the
correct day in newest-first order and link the day's log following site
conventions. Supply the verified facts and uncertainties to both designers
and the marketer.

### Game designer

Find a choice the visitor can make and the next visible consequence.
Give the web designer a starting state, gesture, expected change and way
to try again. Find a second choice that tests the visitor's guess. Reuse
an existing interaction if it works. Keep recorded comparisons and checkpoint
choices in the lab. If only a recording exists, label it honestly and
keep the invitation within what the visitor can actually do.

### Marketer

Choose a reader and the question that would make them curious. Using
the verified interaction, draft a short title, one invitation and a direct
route from the landing card or reading page. Name the action in everyday
words. Check that the first screen delivers the promise. Drop claims of
novelty, mastery or generality the evidence cannot support.

### Web designer

Before any page edit read the [page rules](docs/README.md#rules-for-every-page-owner-2026-12-08)
and [drawing guide](docs/style/STYLE.md). Start from a nearby example.
Map the copy and interaction to the actual source, including generators
or mirrored copies. Prepare the page, book links and navigation together.
Preserve Home, readable controls, a visible running view and the project's
pyrography. Give each new page a schematic landing button. Return the
source files, rebuild commands if needed and a phone and desktop check.

## Edit and verify

1. Reconcile all five contributions against the sources. Narrow disputed
   claims or omit them. Apply the agreed local edits unless the brief stops
   earlier. Update the relevant page and Journal for a new finding. Give
   Field notes the lasting change in the story. Search by topic, date and
   destination before inserting anything. Amend existing coverage in place
   where appropriate. A second pass on unchanged evidence should add nothing.
2. Rebuild affected outputs. Open the delivered pages themselves at phone
   and desktop widths. Follow the reader's route, chapter links and Home.
   Try the advertised gesture, observe what changes next, reset and try
   the second choice. Check keyboard access, clipping, broken links and
   console errors. Run relevant project checks. Fix and repeat failed checks.
3. Review the scoped diff and new files for accuracy and personal context.
   Record meaningful changes and checks per [the notebook agreement](CLAUDE.md#working-agreement-lab-notebook).
   Return the story, links to changed files, a gesture to try, checks actually
   performed, any skipped destinations and why, and any remaining uncertainty.
   Distinguish local work from what readers can currently see online.
