# Project Monkeys

A local Python and PySide6 workbench. From the Creepy Crawlers root on Python 3.10+ with the local Pandora package present, run

```powershell
python -m pip install -r monkeys/requirements.txt
python -m monkeys
```

The first draft combines a counter and a scratchpad. Click **Run**, press **+**, type two words and watch both counts. Close the preview or press **Stop**. In the studio select **Timer** and **+ Add** to extend the editor. **Draft** replaces the editor and **Undo** restores the last change. **Save as** exports a Python file. Starter exports only need PySide6 Essentials and Python.

## Teach three phrases and try a fourth

1. Type `record daily points` in the prompt. Click **Teach phrase**, choose **counter.py** and accept. Repeat for `track daily points` and `record daily score`. This links names to the existing widget and turns on **Reviewed only**.
2. Type `track daily score with notes` and click **Draft**. Look above the editor for the three phrases behind the counter. **Run** and press **+**. The counter keeps its value only while the preview is open.
3. Change `daily` to `remote` and draft again. The editor should stay put. Switch off **Reviewed only** to compare the ordinary word matcher, which can pick the counter just from “score”.
4. To correct a guess, enter the single phrase `track daily score` and link it to **notes.py**. Draft it again. The explicit link wins. To remove a link, select it from the lessons menu, click **Teach phrase** and choose **Forget this phrase**.

Reviewed mode accepts exact starter and lesson names. For a new combination, [Pandora](../pandora/learn.py) looks for two single-word substitutions demonstrated separately on a shared base. Only links you teach count toward that evidence. Conflicting neighbors block the suggestion. Each part of a Draft or + Add request must resolve. Teach one part at a time, leaving out separators such as “and”, “with”, “plus”, commas, semicolons and +. Starter and lesson names are reserved.

Links live in the same local database as lessons. A link follows a lesson when you update its code and disappears if you switch between script and edit. Selecting a saved link enables reviewed mode. Each launch starts with ordinary matching. The [studio check](../log/2026-12-14/1659-monkeys-reviewed-phrases.md) covers both modes.

## Grow a function you have never shown it

1. Press **Ctrl+G** or **Grow Python**. Leave the Numbers examples in place. Press **Find code**. Only example inputs and outputs guide the search. Changing the function name alone does nothing to the choice.
2. Try `[12]` under **Try input**. The first guess predicts 37. If a guess is wrong, add a new example with the correct result and search again.
3. Check **Remember this operation** and click **Replace editor**. **Run** executes the exported program and its example checks. Undo restores the previous editor contents. Remembering saves the generated tree at replacement time, before any subsequent manual edits.
4. Open **Grow Python** again. Enter `invoice(xs)` and paste these examples. The outer array holds arguments, so a single list argument takes two pairs of brackets.

```text
[[2, 4]] -> 20
[[]] -> 0
[[-3, 0, 7]] -> 15
[[5]] -> 16
```

5. Search with reuse off and then on. In a clean studio with only price remembered, the first search ran out of budget. The second composed a loop and a sum in 101 attempts. Try `[[10, -5, 0, 1]]` for a fresh total of 22. Inspect the expression before accepting. A different set of operations can change the first fit.

The [Pandora synthesizer](../pandora/synthesis.py) combines typed operations in increasing size. It interprets candidates on your examples and keeps one representative per observed output vector. This can merge programs that differ elsewhere. The first fit is a hypothesis. Try the Text demo with punctuation or the Lists demo with all negative numbers. The studio shows the actual Python and never runs the editor automatically. **Try input** uses the bounded interpreter. Exported Python runs without its size limits.

Use 2–24 distinct JSON examples, 1–3 arguments, booleans, integers up to one billion in magnitude, strings up to 256 characters or flat lists of up to 64 strings or integers. Keep each column's type consistent. Search stops after size seven or 60,000 attempts. Operations include arithmetic, comparisons, string and list manipulation, filters and reductions. Search does not cover arbitrary control flow, imports, file operations or whole applications. It needs no model download.

Remembered one-argument compositions become single operations in later searches. Scalar operations can also map over a list. The twelve most recently saved names are active. Saving under the same name replaces that operation. The local database stores the operation tree, name and input type. Exported functions inline remembered operations and need only Python. The separate **Teach script** feature stores literal source.

## Teach a change

1. Draft `counter`. Change the background color in the Python editor from `#18212b` to `#003366`.
2. Type `ocean` into the prompt and click **Teach edit**. Pressing Enter would draft again.
3. Draft `notes`. Choose `ocean` from local lessons, click **+ Add**, then **Run**. The notes window now has the counter's blue background. Repeat **+ Add** to see why it stops.
4. You can also draft `timer with dice and ocean`. Edits apply in prompt order. Keep each lesson to one continuous change since the last Draft, Add or Open. The old block must match once, including indentation. Insertions use a neighboring line as an anchor.

**Teach script** associates the entire editor with a phrase. Recall it alone with **Draft**. Scripts and edits share names. Teaching again replaces the previous association. Lessons are plain text inside `lessons.sqlite` in Qt's application-local data directory (normally `%LOCALAPPDATA%\Monkeys` on Windows). Close the studio before backing up or removing this file. Avoid teaching secrets.

## Where the intelligence lives

Pandora catalogs the [starter files](seeds/) without importing them. In ordinary mode its SteamPunk search index retrieves candidate phrases from their docstrings and your lessons. Monkeys refits inverse document frequency weights locally on each change and compares word sets by weighted cosine similarity. Exact taught names take priority. One matching word can be enough, so inspect the selected sources above the editor. Neither mode understands negation or verifies that the code provides the features you intended.

The plain-language Draft path supplies the Python frame, starter implementations, prompt splitting, function naming and line differencing. Grow Python uses a separate example-based search. Neither path uses external inference or background training.

**Run executes the current text as a temporary Python script with your normal permissions.** Review code first. The studio never runs a lesson just by recalling it. Opened or saved files set the working directory for previews. The temporary filename affects sibling imports and `__file__`. Stop terminates the direct child and closing the studio stops its preview. Notes and tasks in starter windows are in memory.

Run `python -m unittest -v monkeys.test_studio monkeys.test_synthesis` for offline checks. Run `python -m monkeys.study` to repeat the [arithmetic sample](study_results.json). See the [experiment log](../log/2026-12-14/1337-monkeys-synthesizes-python-from-examples.md) for the early failures and limits.
