// The generated header contains one validated board's constants in schedule order.
// One generic strip kernel: field points are written from the cell's inputs, cell points
// follow the leaky tanh rule, and the out slice is read as an arrow (or its x for dip).
#ifndef FIELD_EMBEDDED
#include "field_weights.h"
#include <algorithm>
#include <cmath>
#include <cstddef>
#include <vector>

#ifdef _WIN32
#define API extern "C" __declspec(dllexport)
#else
#define API extern "C" __attribute__((visibility("default")))
#endif

#else
#define API static
#endif

struct Board {
    std::size_t batch;
    std::vector<double> state, previous;
    explicit Board(std::size_t count)
        : batch(count), state(count * cells * neurons), previous(count * cells * out_width) {}
};

API const char* field_identity() { return identity; }
API Board* field_create(int batch) {
    if (batch <= 0) return nullptr;
    try { return new Board(static_cast<std::size_t>(batch)); }
    catch (...) { return nullptr; }
}
API void field_destroy(Board* board) { delete board; }
API void field_reset(Board* board) {
    std::fill(board->state.begin(), board->state.end(), 0.0);
    std::fill(board->previous.begin(), board->previous.end(), 0.0);
}

API void field_step(Board* board, const double* drives, double* output) {
    for (std::size_t fly = 0; fly < board->batch; ++fly) {
        double* previous = board->previous.data() + fly * cells * out_width;
        double current[cells * out_width]{};
        auto port = [&](int slot) -> const double* {
            if (slot < inputs) return drives + fly * drive_stride + drive_offset[slot];
            slot -= inputs;
            if (slot < cells) return previous + slot * out_width;
            return current + (slot - cells) * out_width;
        };
        for (int c = 0; c < cells; ++c) {
            const double* x[arity];
            for (int i = 0; i < arity; ++i) x[i] = port(ports[arity*c+i]);
            double* h = board->state.data() + (fly * cells + c) * neurons;
            double next[neurons];
            current[out_width*c] = readout_const[0];
            if constexpr (out_width == 2) current[out_width*c+1] = readout_const[1];
            for (int k = 0; k < neurons; ++k) {
                if (field[k]) {
                    double value = 0.0;
                    for (int e = write_offsets[k]; e < write_offsets[k+1]; ++e) {
                        const double* in = x[write_input[e]];
                        value += in[0]*write_u[2*e];
                        if (in_width[write_input[e]] == 2) value += in[1]*write_u[2*e+1];
                    }
                    next[k] = value;
                } else {
                    double sum = 0.0;   // a cell point's own write (ribbon exports) drives it directly
                    for (int e = write_offsets[k]; e < write_offsets[k+1]; ++e) {
                        const double* in = x[write_input[e]];
                        sum += in[0]*write_u[2*e];
                        if (in_width[write_input[e]] == 2) sum += in[1]*write_u[2*e+1];
                    }
                    for (int e = offsets[k]; e < offsets[k+1]; ++e)
                        sum += weights[e] * h[sources[e]];
                    next[k] = (1-alpha)*h[k] + alpha*std::tanh(gain[k]*h[k] + sum + bias[k]);
                }
                if (readable[k]) {
                    current[out_width*c] += next[k] * readout[2*k];
                    if constexpr (out_width == 2)
                        current[out_width*c+1] += next[k] * readout[2*k+1];
                }
            }
            std::copy_n(next, neurons, h);
        }
        std::copy_n(current, cells*out_width, previous);
        for (int o = 0; o < outputs; ++o)
            std::copy_n(current + out_width*order[o], out_width, output + (fly*outputs + o)*out_width);
    }
}
#undef API
