# Hive 4.0 with Ouroboros • experimental offline branch

Start from the repository root in this branch with Python 3.13.
The demo grows two continuations of "moth" in RAM. The file commands
give the same context memory a longer life. Try another document and
inspect how the candidates change.

~~~powershell
python -B -m pandora hive4 demo
$m = Join-Path $env:LOCALAPPDATA 'OuroLab\public.ouro.gz'
@("the moon moth rests","the sun moth flies","a moon moth rests","a sun moth flies","one moon moth rests") | python -B -m pandora hive4 --memory $m stream
python -B -m pandora hive4 --memory $m recall "moon moth"
python -B -m pandora hive4 --memory $m recall "moth flies" --before
python -B -m pandora hive4 --memory $m similar moon
python -B -m pandora hive4 --memory $m status
~~~

For files, use an explicit list. Use UTF-8 input. In the example below
the two documents are public project notes.

~~~powershell
python -B -m pandora hive4 --memory $m eat ouroboros/WORDS.md ouroboros/MAP.md
python -B -m pandora hive4 --memory $m recall "the"
~~~

The longest matching branch is printed last. Depth zero is overall
frequency and gives no evidence about your phrase. Alternatives count
distinct observed continuations. Similar compares left and right
neighbour counts by cosine on square roots. Opposites can look similar.
No text is executed, approved as a definition or added to chat history.

## Inputs and retention

Use one writer at a time. Text enters only through explicit eat or
stream operations. A file or stdin dash in eat is a single document.
Stream reads an explicitly connected pipe and treats each nonblank line
as a document. It checkpoints every 128 new documents and at normal EOF.
Use --every 1 for immediate checkpoints at the cost of rewriting the
whole model. Interrupted batches can be replayed. Identical document
bytes count once per memory, even across restarts. Changed files add
evidence and do not subtract old versions. Keep evaluation sources apart.

The compressed JSON file holds vocabulary, counts, up to six tokens of
context per branch and document hashes. Fragments can be reconstructed.
Treat the file like the original source. Use approved public or synthetic
material, outside Git. No monitoring, private history, implicit file
discovery, prompt collection, server, or external model. Rebuild a fresh
memory from retained sources to forget a document. Memory grows with
variety, must fit in RAM and has no automatic deletion policy. This is
a Unicode tokenizer, not validated segmentation for every writing system.

## Two experiments, separate evidence

The context learner is a local hive tool. It branches after conflicting
continuations. The second experiment reuses a physical Ouroboros reader
and asks whether prediction errors should open another interpretation
of a sentence. It needs NumPy and Node 22.17 or compatible. It never
loads a personal memory or uses model guesses as creature inputs.

~~~powershell
python -B -m pandora hive4 school
python -B -m unittest ouroboros.test_intake ouroboros.test_wordmap
~~~

For the public benchmark use the pinned EWT train and test files in
[the atlas guide](WORDS.md). Only public sentence text enters the
predictor. Run both commands with the folder containing the two files.

~~~powershell
python -B -m ouroboros.intake_bench FOLDER
python -B -m ouroboros.intake_bench FOLDER --aliases
~~~

[Results, controls and failures](../log/2026-12-19/0108-hive-ouro.md)
