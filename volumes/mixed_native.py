"""Lower mixed schedule to one C++17 translation unit. Only numeric slots enter code."""
import ctypes

from .engine import require
from .mixed_board import WIDTH, validate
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


def source_for(board, abi):
    validate(board)
    p = board["program"]
    members, resets, steps = [], [], []
    for slot, kind in p["inputs"].values():
        y = "*in++" if WIDTH[kind] == 2 else "0."
        steps.append(f"now[{slot}] = Pair{{*in++, {y}}};")
    for dest, op, links in p["steps"]:
        args = ["Pair{}" if slot < 0 else f"history[(tick+depth-{d})%depth][{slot}]"
                for slot, d, _ in links]
        if op in board["units"]:
            ins, _ = kernel_ports(board["units"][op]["part"])
            kernel = f"part_{op}"
            members.append(f"{kernel}::Board c{dest}{{1}};")
            resets.append(f"{kernel}::field_reset(&c{dest});")
            inputs = ", ".join(f"{a}[{j}]" for a, kind in zip(args, ins) for j in range(WIDTH[kind]))
            steps.append(f"{{ double x[] = {{{inputs}}}; {kernel}::field_step(&c{dest}, x, now[{dest}].data()); }}")
        elif op == "dip_y":
            steps.append(f"now[{dest}] = Pair{{0., {args[0]}[0]}};")
        else:
            require(op in ("dip_x", "copy"), "Unsupported adapter")
            steps.append(f"now[{dest}] = {args[0]};")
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
