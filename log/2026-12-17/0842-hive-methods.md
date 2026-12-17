# Let the hive call numerical methods

Baseline ef4412af. Lookup found the hive arithmetic specialists and L63
on testing before adding operations. Reuse hive.consult for selection,
the compiler training rows for measurement and the unchanged held-out
Node checks for admission. The existing arithmetic specialists do not
provide numerical error or branch witnesses.

Prediction. On cold growth a sign comparison can expose why ordinary
remainder fails, and a branch check can identify which input selects
which value. Test whether local Qwen actually chooses those methods
and the right family. Count misses separately from successful search.
Check the same tools by name offline and reject malformed input.
## Results

The local Qwen3-1.7B Q8 model initially chose sensitivity for both
operations. It found spans of 1 for both modulo inputs and 5 for all
three where inputs. After adding exact operation names to descriptions
and asking for name matches, it chose remainder and branches. The
first caught 2 raw sign errors in 6 rows, zero after correction. The
second found only order [0,1,2] in 27 rows. Both runs still picked
direct first for both families. Fallback search found correct and
select, passing 120 and 576 held-out examples. This shows tool use
on two known examples. It gives no evidence of improved search speed
or general reasoning. Local inference adds one call per cold rule.

The standalone hive selected line on the three pairs below, reporting
slope 2, intercept 1 and zero maximum residual. These five methods
are supplied Python. New methods require registration and tests.
The model selects by name and has no code execution port.

## Reproduce

Run the following from the root in PowerShell with the local hive.
The temporary shelf keeps the two committed rules out of the search.

    python -m pandora methods --ask "Fit a straight line to these measurements" --rows '[[0,1],[1,3],[2,5]]'

    @'
    import tempfile
    from pathlib import Path
    from pandora.research_toy import research_compiler
    from mendel import research
    import json
    with tempfile.TemporaryDirectory() as folder:
     c=research_compiler(True)
     c.shelf=Path(folder)
     for name,entry in [('swarm/sim.py','wrap'),('volumes/leaky_funnel_probe.py','lead_trace')]:
      research.extract(Path(name).read_text(encoding='utf8'), entry, compiler=c)
      rule=json.loads(list(c.pending.values())[-1])
      print(rule['hive_first'], rule['family'])
    '@ | python -u

Offline checks passed, including 41 tests and the registered funnel toy.

    python -m unittest pandora.test_methods pandora.test_compiler_genome pandora.test_research_toy pandora.test_toy pandora.test_hive pandora.test_pandora
    python -m pandora compiler
    python -m pandora toy volumes/leaky_funnel_probe.py --check
