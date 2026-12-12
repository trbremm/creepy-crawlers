// The generated header contains one validated board's constants in schedule order.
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
        : batch(count), state(count * cells * neurons), previous(count * cells * components) {}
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
        double* previous = board->previous.data() + fly * cells * components;
        double current[cells * components]{};
        auto port = [&](int slot) -> const double* {
            if (slot < inputs) return drives + (fly * inputs + slot) * components;
            slot -= inputs;
            if (slot < cells) return previous + slot * components;
            return current + (slot - cells) * components;
        };
        for (int c = 0; c < cells; ++c) {
            const double* x = port(ports[components*c]);
            double* h = board->state.data() + (fly * cells + c) * neurons;
            double next[neurons];
            for (int k = 0; k < neurons; ++k) {
                if (field[k]) {
                    next[k] = x[0]*fa[2*k];
                    if constexpr (components == 2) {
                        const double* y = port(ports[2*c+1]);
                        next[k] += x[1]*fa[2*k+1];
                        next[k] += y[0]*fb[2*k];
                        next[k] += y[1]*fb[2*k+1];
                    }
                } else {
                    double sum = 0.0;
                    for (int e = offsets[k]; e < offsets[k+1]; ++e)
                        sum += weights[e] * h[sources[e]];
                    next[k] = (1-alpha)*h[k] + alpha*std::tanh(gain[k]*h[k] + sum + bias[k]);
                }
                if (readable[k]) {
                    current[components*c] += next[k] * readout[2*k];
                    if constexpr (components == 2)
                        current[components*c+1] += next[k] * readout[2*k+1];
                }
            }
            std::copy_n(next, neurons, h);
        }
        std::copy_n(current, cells*components, previous);
        for (int o = 0; o < outputs; ++o)
            std::copy_n(current + components*order[o], components, output + (fly*outputs + o)*components);
    }
}
#undef API
