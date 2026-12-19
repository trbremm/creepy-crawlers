"""Developmental inventory. Descriptions only, no specialist imports or launch hooks."""

# id | display | area | supplier | ambition | input -> output | dependencies/cost | consumers | example | limits | files
_CARDS = """hive|Local Hive|living|Local Qwen|Plan and question a trial|Goal and measurements → plan or critique|Local Q8 weights, CPU inference|Grow and introspection|hive --help|Earlier reviewer prompts include supplied conclusions|hive.py
introspection|Introspection|living|Qwen and supplied retrieval|Recognise a missing ability|Observation → question, related memory and possible supplier|Hive, registry, up to 12 calls plus optional research|Needs|needs show 1|A cited field can still support a poor inference|introspection.py
needs|Needs|living|Supplied backlog, optional hive and typed search|Keep an unfinished ambition alive|Attempts → needs, help requests or a verified experimental indicator|SQLite, optional local inference and compiler|Chat, grow and hive|needs|Only the experimental indicator supports development|needs.py development.py
learn|Learn|living|Reviewed examples and supplied lookup|Remember corrections|Taught phrases → fallback routes for missed questions|Local phrase table, small CPU cost|Terminal chat, browser with routes, Monkeys|learn --help|Requires teaching or an explicitly loaded table|learn.py
catalog|Catalog|support|Supplied index|Find resources|Checkout paths → searchable entries|Git or directory scan|Chat, registry, Monkeys|list fly --kind script|Names can miss equivalent abilities|catalog.py
registry|Registry|support|Supplied contracts|Describe how operations connect|Operation name → sources, ports and limits|Catalog and board metadata|Hive, levels, discovery|port check computational|A source link does not prove execution|registry.py
language|Language|support|Supplied rules|Understand a request|Text → route or search fallback|Catalog and registry|Browser and terminal|ask How does Pandora work?|Finite phrase rules|language.py
interface|Pandora|support|Supplied interface|Let the owner direct the work|Local requests → chat, evidence and controls|CLI or loopback browser|Owner|--help|No automatic agent recruitment|__init__.py __main__.py routes.py server.py app.js index.html workbench.py workbench.css workbench.js
inventory|Anatomy|support|Supplied classifications|Separate contribution from availability|Module identity → role, limits and evidence|Static inventory and local audit|Registry, shelf and laboratory|audit|The audit uses selected cases|anatomy.py audit.py
einstein|Einstein|shelf|Designed geometry|Broaden search results|Ranked search hits → a first page spread across different folders|CPU when more than eight matches|Catalog search|ask find tree scripts|Variety of folders is a proxy for relevance|einstein.py
steampunk|SteamPunk|shelf|Supplied cache|Reduce repeated work|Repeated catalog queries → matches from a precomputed lowercase index|One session of extra RAM and setup|Opt-in chat and Monkeys|chat --help|Index is a snapshot|steampunk.py
freud|Freud|shelf|Supplied observer|Understand how a decision arose|Binary reviewer replay → recorded intermediate reads, logits and volume slots|Instrumented replay, local CPU|Levels and diagnostic viewers|freud check 010|No access to Qwen activations|freud.py
ego|Ego|shelf|Supplied cost rule|Spend effort selectively|Risk and cost of a missed error → decide whether to pay for a reference review|Small binary replay or user estimate|Diagnostic replay and Mirror transfer|ego check 011 3|Calibrated on eight scenes|ego.py
mirror|Mirror|shelf|Supplied prompts|Question the organisation of an operation|Operation and ports → draft review questions and missing links|Registry, local text|Levels and Ego|mirror notice|Drafts require interpretation|reflection.py
levels|Levels|shelf|Supplied joins and replay|Inspect the same operation across levels|Registered operation → six views, optional replay and volume comparison|Registry, optional volume CPU|Gestalt, Mirror, Spawn, Freud|levels check 010|Binary replay covers one check|levels.py difference.json
it|Project IT|shelf|Supplied inspection|Discover available resources|Local runtime → visible dependencies and optional compute checks|Local metadata, optional probe processes|Doctor, explicit runtime queries and local result compression|it|Package presence does not establish performance|it.py maintenance.py
synthesis|Synthesis|shelf|Bounded program search|Construct a reusable operation|Input and output examples → executable Python expression from known operators|CPU search with a fixed budget|Project Monkeys|show pandora/synthesis.py|Examples can underdetermine the solution|synthesis.py
creature|Creature|shelf|Local model, genome and trained relay|Connect a nervous system to a body|Creature goal → physical interventions and motor path evidence|Qwen, Node, MuJoCo, NumPy|Grow and verify|grow --help|The supported body is the toddler. Motion alone cannot prove walking|creature.py colony.cjs
frankenbolt|Frankenbolt|shelf|Designed controller|Explore a rolling robot|Goal and position → preview or downloadable BOLT controller|Browser and volume compiler|BOLT lab|show pandora/bolt.py|Preview is illustrative. Hardware stays offline|bolt.py bolt.html bolt.js bolt-controller.mjs brain.mjs
drfrankenstein|DrFrankenstein|shelf|Volume compiler|Build reusable nervous systems|Volume definitions → runnable circuits and checked artifacts|Local compiler, optional native tools|Volumes, creature relay and BOLT|show volumes/BUILDER.md|Compilation does not establish behaviour|@volumes/BUILDER.md
supernova|Supernova|library|Research method|Keep useful evidence economically|Pascal results → selective evidence archive|Recorded inputs and local storage|Pascal archive experiment|show spawn/README.md|No ordinary cognition path established|@spawn/pascal_archive.py
singularity|Singularity|library|Research method|Reuse calculations across related observations|Pascal pulse inputs → shared row calculations|Pascal replay data|Pascal transport experiment|show spawn/README.md|This record covers the Pascal line only|@spawn/README.md
chomsky|Chomsky|shelf|Volumetric parser and grammar instruments|Inspect message structure and compare conditions|Tokens → tree, diagnostics and typed instructions|Python and Node 22|Pandora and experimenters|chomsky --analyze|One trained expression grammar. Other grammars use the formal tool.|chomsky_circuits.py chomsky_school.py chomsky_school.mjs @mendel/chomsky.py @volumes/chomsky.mjs @chomsky/grammar.py @chomsky/language.py
mendel_pupil|Mendel pupil|shelf|Plastic prediction and proposal contacts|Learn a simulated fork grammar|Switches and branch request → prediction and one proposed flip|Python and Node 22|Pandora and experimenters|mendel-bench|Three artificial switches only. The compiler retains validation.|mendel_spare.py mendel_school.py mendel_school.mjs @mendel/scholar.py @volumes/mendel.mjs
cajal|Cajal|shelf|Plastic probe and report contacts in spring tissue|Investigate breaks and learn when to stop|Electrode readings → probe choices and fault reports|Python and Node 22|Pandora and experimenters|cajal-bench|One instrument family. The graph probe is a separate reference.|cajal_calibration.py cajal_stop.py cajal_stop.mjs @volumes/cajal_stop.mjs cajal_inquiry.py cajal_inquiry.mjs @volumes/cajal_inquiry.mjs cajal_school.py cajal_reversal.py cajal_school.mjs @mendel/cajal.py @volumes/cajal.mjs @cajal/__init__.py @cajal/probe.mjs @cajal/README.md @mendel/voice.py @volumes/voice.mjs
partners|Partner experiments|library|Experiment modules|Trace Partner experiments to source|Experimental inputs → measurements and controls|Varies by experiment|Pandora|show pandora/partner_link.py|See each experiment for replay dependencies and body limits.|talk_air.py talk_air.mjs pair.html pair.js pair_control.py paired_roll.py partner_bench.py partner_link.mjs partner_link.py partners.py prism.mjs prism.py prism_arena.mjs prism_arena.py prism_ir.py prism_play.py sprk.html sprk.js sprk.py voice.mjs voice.py voice_memory.py voice_play.py voice_port.py voice_probe.mjs voice_probe.py yang.py yang_roll.py yang_versions.py
aster|Aster studies|library|Experiment modules|Trace Aster studies to source|Experimental inputs → measurements and controls|Varies by experiment|Pandora|show pandora/aster.py|See each experiment for replay dependencies and body limits.|aster.py aster_atlas.mjs aster_atlas.py aster_chart.mjs aster_chart.py aster_glands.mjs aster_glands.py aster_planes.mjs aster_planes.py aster_receptors.mjs aster_receptors.py aster_resonance.mjs aster_resonance.py aster_survival.mjs aster_survival.py aster_timing.mjs aster_timing.py aster_turtles.mjs aster_turtles.py aster_turtles_port.mjs aster_turtles_port.py aster_twin.mjs
horizon|Horizon and design schools|library|Experiment modules|Trace Horizon and design schools to source|Experimental inputs → measurements and controls|Varies by experiment|Pandora|show pandora/horizon.py|See each experiment for replay dependencies and body limits.|crossing.py design_school.py designer.py designer_fair.py guilds.py horizon.py horizon_audit.py horizon_branch.py horizon_branch_tables.py horizon_flat_check.py horizon_imagine.py horizon_imagine_check.py horizon_imagine_run.py horizon_imagine_worlds.py horizon_lives.py horizon_memory.py horizon_surprise.py horizon_surprise_check.py horizon_surprise_credit.py horizon_surprise_worlds.py horizon_trace.py horizon_trace_check.py horizon_trace_trials.py horizon_transfer.py neighbours.py plastic_search.py recursive_cross.py simmer.py simmer_grids.py simmer_live.py simmer_report.py simmer_reset.py simmer_spread.py
field_studies|Body and field experiments|library|Experiment modules|Trace Body and field experiments to source|Experimental inputs → measurements and controls|Varies by experiment|Pandora|show pandora/strain.py|See each experiment for replay dependencies and body limits.|breadth_phase.mjs breadth_phase.py causal_dream.mjs causal_dream.py curved_contexts.py curved_inquiry.mjs curved_inquiry.py curved_trace.py dream_arrivals.py dream_pairs.py dream_search.mjs dream_search.py dream_transfer.mjs dream_transfer.py escher_branches.py escher_feathers.py escher_mosaic.mjs escher_mosaic.py escher_paper.mjs escher_paper.py escher_wings.mjs escher_wings.py meaning.py meaning_rank.py moire_head.py outward_buds.py question_buds.mjs question_buds.py select_distance.py select_tiles.py selective.mjs selective.py spark_boundary.py spark_boundary.mjs spark_boundary_report.py material_law.py kraken.py kraken_birth.py after_d.py after_d_long.py associative_audit.py associative_explorer.py birth_controls.py birth_twin.mjs births.py bolt_catalogue.py bridge_trial.py bud_life.py bud_modes.py bud_probes.py bud_report.py choice_replay.py choices.html choices.mjs cloud_lab.py coarse.py composition.mjs composition.py composition_roll.py composition_slip.py consequence_audit.py consequence_worlds.py consolidation.py consolidation_trials.py continuous_port.py critical.mjs critical.py critical_challenge.py critical_modes.py critical_stream.py curious.mjs curious.py deck.js drift.py drift_score.py echo_probe.mjs effort.py effort_analysis.py effort_probe.py ends.py extrapolator.mjs extrapolator.py first_body.mjs first_body.py first_want.mjs first_want.py fractal_t1.mjs fractal_t1.py harmonics.py hypercloud.py imagination.mjs imagination.py inertial_corner.py inertial_lobes.mjs inertial_lobes.py insulation.py knock.html knock.js knock.py light.html light.mjs light_audit.mjs light_lab.py light_mind.mjs light_trials.mjs light_view.py light_world.mjs lobe_corner.py lobe_paths.py lobes.mjs lobes.py middle_out.py molt.mjs molt.py molt_browser.py octet_body.mjs octet_roll.py octet_stability.py opponent.py opponent_body.mjs opposed.py order_lab.py oriented.py oriented_fine.py oriented_rehearsal.py phase_encoding.py phase_trace.mjs phase_trace.py pipeline.py port_school.py port_transfer.py precision.py preference_probe.py pressure.mjs pressure.py pressure_restart.mjs pressure_rival.mjs recall_chain.py recall_consequences.py receiver_cases.py receiver_demo.py receiver_exam.py receiver_school.py receiver_transfer.py reciprocal.py reciprocal_competition.py recollection.py recollection_content.py rehearsal_misses.py remote.js remote.py repeated_sample.py repeated_tail.py repeated_tissue.py resistance.py resistance_controls.py resistance_edge.py resistance_order.py rings.mjs rings.py roam.py roam_report.py rotation_check.py seam_births.py seam_controls.py contact_boundary.py contact_lab.mjs contact_lab.py contact_report.py convergence.py convergence_length.py convergence_report.py convergence_trial.py read_damage.mjs read_damage.py read_gate.py reread.mjs reread.py research_grade.py research_rescue.py research_tasks.py research_trial.py seam_cases.py seam_joint.py seam_port.py seam_school.mjs seam_school.py seam_timing.py turing_blocks.py turing_gate.mjs turing_gate.py turing_interrupt.py turing_stress.py seam_trials.py self_rehearsal.py self_rehearsal_probe.py sense_replay.py senses.py shadow.mjs shadow.py shadow_browser.py shadow_controls.mjs shadow_page.py shape_lab.py short_arms.py somatic_buds.py stem_echo.mjs stem_echo.py stem_modes.py strain.py strain_lab.py surface_checks.py surface_mirror.py surface_shared.py surfaces.py t1.py t1_policy.py t1_review.py t1_search.py t1_twin.mjs thump.mjs tips.py tips_audit.py transport_lab.py travel_cases.mjs travel_runtime.py travel_school.py tree_bolt.mjs tree_probe.py tree_t1.mjs tree_t1.py tuning.py tuning_audit.py tuning_delay.py unary.py unary_long.py unary_report.py want_contract.py want_trials.mjs wave_bank.py waves.py whole.py
studies|Research notebooks|library|Experimental controls|Preserve surprises and alternatives|Fixtures → comparisons, traces and diagnostic studies|Varies by study|Laboratory|show pandora/README.md|Never count fixtures as live behaviour|needs_study.py ego_study.py steampunk_study.py rediscovery.py route.board routing_examples.json suggestion_examples.json"""


def inventory():
    rows = {}
    for line in _CARDS.splitlines():
        fields = line.split("|")
        row = dict(
            zip(
                (
                    "id",
                    "name",
                    "area",
                    "supplier",
                    "ambition",
                    "contract",
                    "cost",
                    "consumers",
                    "demo",
                    "limits",
                    "files",
                ),
                fields,
                strict=True,
            )
        )
        row["files"] = [
            p[1:] if p.startswith("@") else "pandora/" + p for p in row["files"].split()
        ]
        rows[row["id"]] = row
    # Route modules listed in pandora/routes.py need no line here: each joins the
    # experiment card of its kind unless a card above already owns it.
    from pathlib import Path
    from .routes import FRANKENBOLT, LAB, INK, SEEBUG, files
    owned = {path for row in rows.values() for path in row["files"]}
    rows["cajal"]["files"].extend(["pandora/cajal_river.py", "pandora/cajal_swim.py"])
    rows["field_studies"]["files"].extend(
        "pandora/" + name + ".py" for name in (
            "branch_relay", "branch_school", "branch_valves", "chord_receiver",
            "chord_transport", "kraken_forecast", "kraken_reward", "kraken_satisfaction", "mozart",
            "mozart_chord", "ring_fixture", "valve_cajal", "valve_chomsky",
            "valve_chorus", "valve_mendel", "valve_mozart", "valve_rivers"))
    rows["chomsky"]["files"].extend(
        ["pandora/einstein_time.py", "pandora/einstein_time.mjs", "pandora/einstein_school.py"])
    rows["field_studies"]["files"].extend(
        "pandora/" + name + ".py" for name in (
            "lumen_probe", "lumen_report", "kraken_curiosity", "inward_swim", "priority_school", "valve_continuous",
            "valve_council", "mozart_access", "mozart_return", "mozart_sight"))
    # Offline probes and the shared Dreamscape simulator have no grow route.
    rows["field_studies"]["files"].extend(
        "pandora/" + name + ".py" for name in (
            "angle_runs", "mozart_angles", "mozart_neighbors", "neighbor_starts",
            "association_pairs", "association_school", "contrast_school", "resonance_school",
            "lumen_release_report", "lumen_dreamscape_report"))
    rows["partners"]["files"].extend(
        "pandora/" + name for name in (
            "partner_atlas_memory.py", "partner_thump_memory.py", "yang_dream_shift.py",
            "yang_lamp_replay.py", "yang_lamp_worlds.mjs", "yang_lamp_worlds.py",
            "yang_retention.mjs", "yang_retention.py"))
    rows["interface"]["files"].extend(
        "pandora/" + name for name in (
            "cognition.py", "cognition.cjs", "self_study.py", "recovery.py", "recovery_lab.py",
            "growth.py", "exchange.py", "conversation.py", "speech.py", "ear.py", "local_ear.py",
            "ear_trial.py", "desktop_speech.ps1", "conversation_ui/index.html",
            "conversation_ui/mic.js", "conversation_ui/page.js", "conversation_ui/page.css"))
    rows["field_studies"]["files"].extend("pandora/" + name for name in (
        "arbitration.mjs", "arbitration_live.py", "arbitration_reversal.py",
        "arbitration_school.py", "arbitration_score.py", "bug_arena.mjs",
        "bug_continuation.py", "bug_play.py", "genesis_inquiry.py", "look_exam.py",
        "look_scores.py", "look_state.py", "recovery_followup.py", "regulation_context.py",
        "retrofit.py", "seebug_look.mjs", "seebug_look.py"))
    rows["field_studies"]["files"].append("pandora/question_choice.cjs")
    for name in ("genesis", "genesis_sleep", "genesis_worker", "dream_dna", "eat",
                 "lesson_address", "lesson_exchange", "lesson_exchange_check", "lesson_growth",
                 "lesson_passive", "lesson_plate", "lesson_trace", "recursive_lab",
                 "recipe_hive", "primitive_search", "early_rings", "escher_patterns",
                 "discovery_volume", "hive_arrow", "aurora_fresh", "dreamscape_school", "dreamscape_yang_fixed",
                 "hive_school", "hive_school_exposure", "hive_school_forks",
                 "hive_school_rebuild", "hive_school_report",
                 "dreamscape", "dreamscape_audit", "dreamscape_compare", "dreamscape_corner",
                 "dreamscape_dusk", "dreamscape_effort", "dreamscape_health", "dreamscape_link",
                 "dreamscape_reads", "dreamscape_replay", "dreamscape_siblings", "dreamscape_sleep",
                 "dreamscape_sleep_cut", "dreamscape_telemetry", "dreamscape_terrain", "dreamscape_together",
                 "lumen_dreamscape", "seam_swap", "seam_triad"):
        for suffix in (".mjs", ".py"):
            path = Path(__file__).with_name(name + suffix)
            if path.is_file():
                rows["field_studies"]["files"].append("pandora/" + path.name)
    # Offline experiments, reports and shipping tools without a grow route.
    rows["field_studies"]["files"].extend(
        "pandora/" + name for name in (
            "council_harmonics.py", "darwin_demo.py", "escher_atelier.py",
            "escher_contrast.py", "escher_hatch.py", "escher_marks.mjs",
            "escher_marks.py", "escher_parts.py", "escher_polarity.py",
            "brownian.py", "brownian_large.py", "brownian_read.py", "brownian_peaks.py",
            "escher_ears.py", "escher_contours.py", "escher_elements.py", "escher_interference.py",
            "escher_language.py", "escher_rig.py",
            "escher_scenes.py", "escher_school.mjs", "escher_school.py",
            "escher_vision.mjs", "escher_vision.py", "executive_repair.py",
            "executive_transfer.py", "gauss_csv.py", "inherited_control.py",
            "inherited_midpoint.py", "inherited_skill.py", "inherited_skill_report.py",
            "phenotype_pressure.py", "pressure_offspring.py", "pressure_report.py",
            "repair_adaptation.py", "repair_audit.py", "reversible_buds.py",
            "ship.py", "spark_ii1_compare.py", "try_repair.py",
            "turnover_report.py",
        ))
    # Offline Chorus comparisons accompany the grow routes, without a new route.
    rows["field_studies"]["files"].extend(
        "pandora/chorus_" + name + ".py" for name in (
            "local", "phase", "phase_fork", "echo", "irregular", "irregular_report", "outer", "pulse_axis",
            "return", "rhythm", "rhythm_report"))
    for kind, card in ((FRANKENBOLT, "field_studies"), (LAB, "horizon"), (INK, "field_studies"), (SEEBUG, "field_studies")):
        rows[card]["files"] += [path for path in files(Path(__file__).resolve().parents[1]).get(kind, [])
                                if path not in owned]
    return rows


AREAS = {
    "living": "Living organs",
    "support": "Infrastructure",
    "shelf": "The Shelf",
    "library": "Research library",
}
VIEWS = {
    "organs": ("living", "support"),
    "shelf": ("shelf",),
    "laboratory": ("library",),
    "audit": tuple(AREAS),
}
# CLI aliases and import paths point to the same entry. These are navigation, never task routing.
COMMANDS = {
    "grow": "creature",
    "cajal-bench": "cajal",
    "cajal-switch": "cajal",
    "cajal-investigate": "cajal",
    "mendel-spare": "mendel_pupil",
    "chomsky": "chomsky",
    "mendel-bench": "mendel_pupil",
    "cajal-stop": "cajal",
    "verify": "creature",
    "ask": "language",
    "chat": "interface",
    "ui": "interface",
    "list": "catalog",
    "run": "interface",
    "show": "catalog",
    "brief": "catalog",
    "doctor": "it",
    "maintenance": "it",
    "port": "registry",
    "coverage": "registry",
    "audit": "inventory",
    "organs": "inventory",
    "shelf": "inventory",
    "laboratory": "inventory",
}
EVIDENCE = "pandora/results/anatomy.json"


def owner_index(cards):
    index = {}
    for k, row in cards.items():
        for path in row["files"]:
            index[path] = k
        index["pandora." + k] = k
    for cmd, key in COMMANDS.items():
        index["pandora." + cmd] = key
    index["pandora"] = "interface"
    return index


def available(row, root):
    return all((root / p).is_file() for p in row["files"])


def snapshot():
    import json

    from .catalog import ROOT

    path = ROOT / EVIDENCE
    return json.loads(path.read_bytes()) if path.exists() else {}


def records(entries):
    if not hasattr(entries, "registry"):
        return []
    cards = entries.registry.cards
    results = snapshot()
    return [
        dict(
            row,
            available=available(row, entries.root),
            area_name=AREAS[row["area"]],
            evidence=results.get(k, {"verdict": "inconclusive", "test": "No saved comparison"}),
        )
        for k, row in cards.items()
    ]


def arguments(sub):
    for name in VIEWS:
        cmd = sub.add_parser(
            name,
            help={
                "organs": "live loop and infrastructure",
                "shelf": "working specialists",
                "laboratory": "experiments and diagnostic comparisons",
                "audit": "repeat local comparisons",
            }[name],
        )
        cmd.add_argument("component", nargs="?")
        cmd.add_argument("--json", action="store_true")
        if name == "audit":
            cmd.add_argument(
                "--body", action="store_true", help="also replay the saved local toddler trial"
            )


def command(entries, opts):
    import json

    rows = records(entries)
    if opts.action == "laboratory":
        # Include the measurements for the working modules as well as archived methods.
        rows.sort(key=lambda r: r["area"] != "library")
    else:
        rows = [r for r in rows if r["area"] in VIEWS[opts.action]]
    if opts.component:
        name = opts.component.casefold()
        rows = [r for r in rows if name in (r["id"], r["name"].casefold(), "pandora." + r["id"])]
        if not rows:
            raise ValueError("No matching component here. Try python -m pandora audit")
    if opts.action == "audit":
        from .audit import run

        results = run(entries, [r["id"] for r in rows], opts.body)
        for row in rows:
            row["evidence"] = results[row["id"]]
    if opts.json:
        print(json.dumps(rows, indent=2))
    else:
        for r in rows:
            test = r["evidence"]
            print(f"{r['name']} · {r['area_name']} · {test['verdict']}")
            print("  " + r["contract"])
            if opts.action == "audit" or opts.component:
                print("  " + r["supplier"] + " · " + test["test"])
            if opts.component:
                for key in ("ambition", "consumers", "cost", "limits"):
                    print("  " + key.title() + " · " + r[key])
                print("  python -m pandora " + r["demo"])
                print("  " + " · ".join(r["files"]))
                print(json.dumps(test, indent=2))
    return 0
