"""Pandora's experiment routes for `grow --test`, kept in one place.

Add a route here and nowhere else: the command line, `verify` and the anatomy
inventory read this table. A route module is pandora/<name>.py with
grow(request, out) and verify(folder); a same-named .mjs worker is picked up too.

Kinds say what the experiment is about, not which code runs it:
- "Frankenbolt": a body test in the rolling twin (or the ball itself).
- "Seebug": an offline contact memory joined to a walking visual bug.
- "Lab": a hive or designer experiment that searches, proposes or chooses
  among recipes. It has no body of its own. For old commands these routes
  also accept --body Frankenbolt.
"""

FRANKENBOLT = "Frankenbolt"
LAB = "Lab"
SEEBUG = "Seebug"

_LAB = ("curved_time", "darwin_school", "turing_school", "turing_compression", "chomsky_school", "mendel_spare", "mendel_school", "cajal_stop", "cajal_inquiry", "cajal_school", "cajal_reversal", "gauss", "gauss_calibration", "gauss_refresh", "design_school", "designer", "designer_fair", "guilds", "plastic_search", "neighbours",
        "crossing", "recursive_cross")

_ORDER = (
    "curved_time",
    "darwin_school", "turing_school", "turing_compression", "chomsky_school", "mendel_spare", "mendel_school", "cajal_stop", "cajal_inquiry", "cajal_school", "cajal_reversal", "gauss", "gauss_calibration", "gauss_refresh",
    "shadow", "molt", "pressure", "critical", "surfaces", "opponent", "tips", "unary",
    "simmer", "somatic_buds", "curious", "whole", "roam", "births", "seam_births",
    "resistance", "drift", "hypercloud", "effort", "critical_stream", "octet_roll",
    "lobes", "inertial_lobes", "extrapolator", "imagination", "tree_t1", "fractal_t1",
    "harmonics", "stem_modes", "phase_trace", "stem_echo", "recollection", "reciprocal",
    "recall_chain", "after_d", "self_rehearsal", "oriented_rehearsal", "horizon",
    "oriented", "oriented_fine", "composition", "composition_roll", "composition_slip",
    "design_school", "designer", "designer_fair", "guilds", "plastic_search", "neighbours", "crossing",
    "recursive_cross", "simmer_grids", "simmer_spread", "aster", "aster_glands",
    "aster_timing", "aster_resonance", "aster_survival", "aster_turtles",
    "aster_turtles_port", "aster_planes", "aster_receptors", "aster_chart", "aster_atlas",
    "prism", "prism_ir", "prism_arena", "partner_link", "voice", "voice_port", "talk_air", "spark_adaptive", "spark_ii", "lumen", "lumen_release", "aurora",
    "partner_atlas", "partner_thump", "yang_dream",
    "chorus", "chorus_ladder", "chorus_zeta", "chorus_grow", "chorus_valve", "chorus_pack", "chorus_levels", "chorus_slow", "chorus_arrow", "chorus_moire", "chorus_choice",
)

ROUTES = {name: (LAB if name in _LAB else FRANKENBOLT) for name in _ORDER}
INK = "InkCritters"
ROUTES["ink_critters"] = INK
ROUTES["ink_inward"] = INK
ROUTES["quill_school"] = INK
ROUTES["quill_glands"] = INK
ROUTES["quill_anticipation"] = INK
ROUTES["bug_consequence"] = SEEBUG
ROUTES["seebug_recovery"] = SEEBUG
ROUTES["seebug_learned"] = SEEBUG
ROUTES["seebug_trend"] = SEEBUG
ROUTES["seebug_difficulty"] = SEEBUG
ROUTES["seebug_truth"] = SEEBUG
BODIES = (FRANKENBOLT, LAB, INK, SEEBUG)


def accepts(name, body):
    """True if `--body body --test name` is a valid pair."""
    kind = ROUTES.get(name)
    return kind is not None and (body == kind or (kind == LAB and body == FRANKENBOLT))


def module(name, reference=False):
    """The module that runs a route. `lobes` runs the inertial version unless --reference."""
    return "inertial_lobes" if name == "lobes" and not reference else name


def files(root):
    """Route modules and their workers, as anatomy paths, grouped by kind."""
    out = {}
    for name, kind in ROUTES.items():
        for suffix in (".py", ".mjs"):
            if (root / "pandora" / (name + suffix)).is_file():
                out.setdefault(kind, []).append("pandora/" + name + suffix)
    return out
