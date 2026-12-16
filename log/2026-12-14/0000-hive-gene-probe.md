# Can the hive write a small genome?

Before running. Keep two input names, the parts list and compiler fixed.
Reverse only the meaning of the two signals in the goal. I expect the local
reader may copy the order of the ports. Require both designs to pass all
three-tick histories, including silence, simultaneous events and cancellation.
Swapping genomes must hurt. No prompt repair or hand edits. Test isolated
composition of supplied parts, separate from identifying a need or learning.

First and feedback trials returned identical genomes across both goals.
Both bypassed memory. Scores were 21/64 and 1/64 respectively in each round.
In the feedback round I also corrected the description of the unused relation
from copy to inversion. Neither trial used it.

Follow-up prediction. Keep the chosen part fixed. Blindly try every binding
of its inputs to body inputs and the output to any available wire. Select on
single-event histories including one silent tick after the event. I expect
one survivor per goal. Check all 64 longer histories and swapped meanings.
This adds a handwritten generic search and a supplied behavioral oracle.

Result. One of 12 wirings survived for each meaning. Each passed 64/64
three-tick histories, 8/64 under reversed meanings, and a separate four-tick
artifact replay. The hive provided the memory choice. The test harness supplied
the meaning of each goal and searched the wiring. No evidence yet that the
hive extracted that meaning or that the backlog invokes the compiler.

Run from the root with fresh output directories. Recorded trials are in
agent_shelf/information/gene_probe_01 through gene_probe_03.

    python -m agent_shelf.information.hive_gene_probe first --original
    python -m agent_shelf.information.hive_gene_probe feedback first
    python -m agent_shelf.information.hive_gene_probe search feedback --rewire

New failures include the tick index, which the original feedback lacked.
To repeat just the search, replace feedback in the last command with
agent_shelf/information/gene_probe_02.
