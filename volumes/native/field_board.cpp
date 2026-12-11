// The generated header contains one validated board's constants in schedule order.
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

struct Board {
    std::size_t batch;
    std::vector<double> state, previous;
    explicit Board(std::size_t count)
        : batch(count), state(count * cells * neurons), previous(count * cells * 2) {}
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
        double* previous = board->previous.data() + fly * cells * 2;
        double current[cells * 2]{};
        auto port = [&](int slot) {
            return slot < inputs ? drives + (fly * inputs + slot) * 2
                                 : static_cast<const double*>(previous + (slot - inputs) * 2);
        };
        for (int c = 0; c < cells; ++c) {
            const double* x = port(ports[2*c]);
            const double* y = port(ports[2*c+1]);
            double* h = board->state.data() + (fly * cells + c) * neurons;
            double next[neurons];
            for (int k = 0; k < neurons; ++k) {
                if (field[k]) {
                    next[k] = x[0]*fa[2*k] + x[1]*fa[2*k+1] + y[0]*fb[2*k] + y[1]*fb[2*k+1];
                } else {
                    double sum = 0.0;
                    for (int e = offsets[k]; e < offsets[k+1]; ++e)
                        sum += weights[e] * h[sources[e]];
                    next[k] = (1-alpha)*h[k] + alpha*std::tanh(gain[k]*h[k] + sum + bias[k]);
                }
                if (readable[k]) {
                    current[2*c] += next[k] * readout[2*k];
                    current[2*c+1] += next[k] * readout[2*k+1];
                }
            }
            std::copy_n(next, neurons, h);
        }
        std::copy_n(current, cells*2, previous);
        for (int o = 0; o < outputs; ++o)
            std::copy_n(current + 2*order[o], 2, output + (fly*outputs + o)*2);
    }
}
