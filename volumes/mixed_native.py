"""Lower mixed schedule to one C++17 translation unit. Only numeric slots enter code."""
import ctypes

from .engine import require
from fractions import Fraction

from .mixed_board import tap_of, ADAPTERS, WIDTH, validate
from .portable import kernel_ports
from .native_board import header
from .portable import vector


def widths(board):
    return tuple([WIDTH[kind] for _, kind in board["program"][key].values()]
                 for key in ("inputs", "outputs"))


def step_batch(handle, rows):
    require(len(rows) == handle.shape[0], "Wrong native batch size")
    values = []
    for row in rows:
        require(row.keys() == set(handle.input_names), "Wrong native input names")
        for key, n in zip(handle.input_names, handle.input_widths):
            values.extend(vector(row[key], "dip64" if n == 1 else "arrow64", key)[:n])
    drives = (ctypes.c_double * len(values))(*values)
    output = (ctypes.c_double * (len(rows)*sum(handle.output_widths)))()
    with handle.lock:
        handle.lib.field_step(handle.state, drives, output)
    result, offset = [], 0
    for _ in rows:
        result.append({})
        for key, n in zip(handle.output_names, handle.output_widths):
            result[-1][key] = output[offset] if n == 1 else output[offset:offset+n]
            offset += n
    return result


GEOMETRY = {   # C++ for mixed_board.geometry, same operation order
    "dip_x": "Pair{{{0}[0], 0.}}", "dip_y": "Pair{{0., {0}[0]}}",
    "x_of": "Pair{{{0}[0], 0.}}", "y_of": "Pair{{{0}[1], 0.}}", "mirror_y": "Pair{{{0}[0], -{0}[1]}}",
    "scale": "Pair{{{1}*{0}[0], {1}*{0}[1]}}", "scale_dip": "Pair{{{1}*{0}[0], {1}*{0}[1]}}",
    "clip_dip": "Pair{{std::max(-{1}, std::min({1}, {0}[0])), 0.}}",
    "rotate": "turn({0}, {1})",
    "pack": "Pair{{{0}[0], {1}[0]}}",
    "shift": "Pair{{{0}[0]+{1}, {0}[1]+{1}}}", "shift_dip": "Pair{{{0}[0]+{1}, 0.}}",
    "clip": "Pair{{std::max(-{1}, std::min({1}, {0}[0])), std::max(-{1}, std::min({1}, {0}[1]))}}",
    "scale_xy": "Pair{{{1}*{0}[0], {2}*{0}[1]}}",
    "plus": "Pair{{{0}[0]+{1}[0], {0}[1]+{1}[1]}}",
    "switch": "({0}[0] >= 0.5 ? {1} : {2})",
    "times": "Pair{{{0}[0]*{1}[0], 0.}}",
    "over": "Pair{{{0}[0]/std::max({1}[0], {2}), 0.}}",
    "max": "Pair{{std::max({0}[0], {1}[0]), 0.}}",
    "threshold": "Pair{{({0}[0] > {1} ? {2} : {3}), 0.}}",
}


def source_for(board, abi):
    validate(board)
    p = board["program"]
    members, resets, steps = [], [], []
    for slot, kind in p["inputs"].values():
        y = "*in++" if WIDTH[kind] == 2 else "0."
        steps.append(f"now[{slot}] = Pair{{*in++, {y}}};")
    for dest, op, links in p["steps"]:
        def operand(link, kind):
            slot, d, init = link
            if kind == "gain":
                require(slot < 0, "Gains are constants")
                return repr(float(Fraction(init)))
            return "Pair{}" if slot < 0 else f"history[(tick+depth-{d})%depth][{slot}]"
        if tap_of(op):
            key, sl = tap_of(op)
            w = board["units"][key]["part"]["weights"]
            ks = [k for k in range(w["n"]) if w["sl"][k] == sl]
            rx = ", ".join(repr(float(w["rd"][k][0])) for k in ks)
            ry = ", ".join(repr(float(w["rd"][k][1])) for k in ks)
            idx = ", ".join(str(k) for k in ks)
            dip = kernel_ports(board["units"][key]["part"])[1] == "dip64"
            members_tap = (f"{{ static const int ix[] = {{{idx}}}; static const double rx[] = {{{rx}}}, ry[] = {{{ry}}}; "
                           f"const double* h = c{links[0][0]}.state.data(); double x = 0, y = 0; "
                           f"for (int i = 0; i < {len(ks)}; ++i) {{ x += h[ix[i]]*rx[i]; y += h[ix[i]]*ry[i]; }} "
                           f"now[{dest}] = Pair{{x, {'0.' if dip else 'y'}}}; }}")
            steps.append(members_tap)
            continue
        kinds = ADAPTERS[op][0] if op in ADAPTERS else (
            kernel_ports(board["units"][op]["part"])[0] if op in board["units"] else ("arrow64",))
        args = [operand(link, kind) for link, kind in zip(links, kinds, strict=True)]
        if op in board["units"]:
            ins, _ = kernel_ports(board["units"][op]["part"])
            kernel = f"part_{op}"
            members.append(f"{kernel}::Board c{dest}{{1}};")
            resets.append(f"{kernel}::field_reset(&c{dest});")
            inputs = ", ".join(f"{a}[{j}]" for a, kind in zip(args, ins) for j in range(WIDTH[kind]))
            steps.append(f"{{ double x[] = {{{inputs}}}; {kernel}::field_step(&c{dest}, x, now[{dest}].data()); }}")
        elif op == "copy":
            steps.append(f"now[{dest}] = {args[0]};")
        else:
            steps.append(f"now[{dest}] = {GEOMETRY[op].format(*args)};")
    for slot, kind in p["outputs"].values():
        steps.extend(f"*out++ = now[{slot}][{i}];" for i in range(WIDTH[kind]))

    namespaces = "\n".join(f"namespace part_{key} {{\n{header(unit)}\n#include \"field_board.cpp\"\n}}"
                           for key, unit in board["units"].items())
    return f"""
#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <vector>
#define FIELD_EMBEDDED
{namespaces}
#ifdef _WIN32
#define API extern "C" __declspec(dllexport)
#else
#define API extern "C" __attribute__((visibility("default")))
#endif
using Pair = std::array<double,2>;
static Pair turn(const Pair& v, const Pair& u) {{
    double ph = std::atan2(u[1], u[0]), c = std::cos(ph), s = std::sin(ph);
    return Pair{{c*v[0] - s*v[1], s*v[0] + c*v[1]}};
}}
struct Lane {{
    static constexpr int depth = {p['depth']};
    Pair history[depth][{len(p['names'])}]{{}};
    int tick = 0;
    {' '.join(members)}
    void reset() {{
        tick = 0;
        for (auto& frame : history) for (auto& pair : frame) pair = Pair{{}};
        {' '.join(resets)}
    }}
    void step(const double*& in, double*& out) {{
        auto& now = history[tick];
        {' '.join(steps)}
        tick = (tick+1)%depth;
    }}
}};
struct Board {{ std::vector<Lane> lanes; }};
API const char* field_identity() {{ return "{abi}"; }}
API Board* field_create(int batch) {{
    if (batch <= 0) return nullptr;
    try {{ return new Board{{std::vector<Lane>(batch)}}; }}
    catch (...) {{ return nullptr; }}
}}
API void field_reset(Board* b) {{ for (auto& lane : b->lanes) lane.reset(); }}
API void field_destroy(Board* b) {{ delete b; }}
API void field_step(Board* b, const double* in, double* out) {{
    for (auto& lane : b->lanes) lane.step(in, out);
}}
"""
