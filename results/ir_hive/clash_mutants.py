"""Mutation score of the fish's clash suite (LOG 2026-12-13 12:08 prediction).
Run from the repo root: python results/ir_hive/clash_mutants.py  (writes results/ir_hive/clash_mutants.json)
Each mutant is a plausible wrong build of volumes/held/fish_twowant2.json. Two arms judge it:
  clash  - volumes.clash.clashes() with the sheet unchanged (a mutant is killed if any runnable row fails)
  trace  - replay of the correct board's own outputs (s, v steps, 200 ticks, |diff| > 1e-9 kills)."""
import copy, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from volumes import clash as C
from volumes import artifacts as api

BOARD = json.loads((ROOT/"volumes/held/fish_twowant2.json").read_bytes())
SHEET = json.loads((ROOT/"volumes/ladder/twowant2.sheet.json").read_bytes())
CORD, DEM, JOINT, ROOTM = "fish/cord", "fish/cord/demodulate", "fish/joint", "fish"


def nodes(b, m):
    return b["modules"][m]["nodes"]


def m_swap_cord_in(b):
    n = nodes(b, ROOTM)["cord"]["inputs"]; n["s"], n["v"] = n["v"], n["s"]

def m_swap_joint5(b):
    n = nodes(b, ROOTM)["joint5"]["inputs"]; n["s"], n["v"] = n["v"], n["s"]

def m_mod_delay0(b):
    nodes(b, CORD)["pass_cord_modulate__delay__cq"]["inputs"][0]["delay"] = 0

def m_dem_delay0(b):
    nodes(b, DEM)["pass_cord_demodulate__delay__vq"]["inputs"][0]["delay"] = 0

def m_steer_sign(b):
    nodes(b, JOINT)["bend__gain__s"]["inputs"][1]["value"] = "3/25"

def m_decode5_y0(b):
    nodes(b, CORD)["decode5"]["inputs"]["y"] = "@y0"

def m_joint5_y6(b):
    nodes(b, ROOTM)["joint5"]["inputs"]["y"] = "body.y6"

def m_steer_gain1(b):
    nodes(b, DEM)["pass_cord_demodulate__divide__sg"]["inputs"][1]["value"] = "1"

def m_vig_offset0(b):
    nodes(b, DEM)["pass_cord_demodulate__wire__vc_c"]["inputs"][1]["value"] = "0"
    nodes(b, DEM)["pass_cord_demodulate__wire__vc"]["inputs"][1]["value"] = "0"

def m_mod_gain1(b):
    nodes(b, CORD)["pass_cord_modulate__wire__g"]["inputs"][1]["value"] = "1"

def m_bend_amp_half(b):
    nodes(b, JOINT)["bend__gain__a"]["inputs"][1]["value"] = "1/5"

def m_joint5_v0(b):
    nodes(b, ROOTM)["joint5"]["inputs"]["v"] = "cord.v0"

def c_identity(b):
    n = nodes(b, JOINT)
    n["bend__gain__s_id"] = {"op": "scale_dip", "inputs": ["bend__gain__s.out", {"value": "1"}]}
    n["bend__add__b_xb"]["inputs"] = ["bend__gain__s_id.out"]

MUTANTS = dict(M1_swap_s_v_at_cord=m_swap_cord_in, M2_swap_s_v_at_joint5=m_swap_joint5,
               M3_modulate_quarter_delay_0=m_mod_delay0, M4_demod_vigour_quarter_delay_0=m_dem_delay0,
               M5_steer_sign_flipped=m_steer_sign, M6_decode5_reads_clock_copy_0=m_decode5_y0,
               M7_joint5_bends_on_clock_copy_6=m_joint5_y6, M8_decoded_steer_gain_2_to_1=m_steer_gain1,
               M9_vigour_offset_dropped=m_vig_offset0, M10_range_adapter_1_2_dropped=m_mod_gain1,
               M11_bend_amplitude_halved=m_bend_amp_half, M12_joint5_hears_vigour_of_joint0=m_joint5_v0,
               C0_identity_inserted=c_identity)

TRACE_CASES = [dict(s=0., v=0.), dict(s=.4, v=1.), dict(s=-.4, v=.4), dict(s=.4, v=.4)]


def trace(board):
    built = api.build(board)["payload"]["board"]
    return [C.run(built, c, 200) for c in TRACE_CASES]


def diff(a, b):
    return max(abs(x[k] - y[k]) for ra, rb in zip(a, b) for x, y in zip(ra, rb) for k in x)


def main():
    ref = trace(BOARD)
    base = C.clashes(SHEET, BOARD)
    out = dict(baseline=[(r["want"], r["status"]) for r in base], mutants={})
    for name, f in MUTANTS.items():
        b = copy.deepcopy(BOARD); f(b)
        rows = C.clashes(SHEET, b)
        failed = [r["want"] for r in rows if r["status"] == "fail"]
        d = diff(ref, trace(b))
        out["mutants"][name] = dict(clash_killed=bool(failed), failed_rows=failed, trace_max_diff=d,
                                    trace_killed=d > 1e-9,
                                    rows={r["want"]: r.get("ranges") or r.get("separation") for r in rows
                                          if r["status"] != "not runnable"})
        print(f"{name:36} clash {'KILL' if failed else 'live':4} {failed}  trace diff {d:.3g}", flush=True)
    Path(__file__).with_name("clash_mutants.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
