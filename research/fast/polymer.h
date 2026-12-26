/* A polymer in C, and one step of it in whole numbers. Shared by the explorations. */
#pragma once
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define NEURONS 6
#define CONTROL -20 /* only controls have this weight */

typedef __int128 whole; /* room for about 38 digits */

typedef struct {
    int neurons;
    int64_t weights[NEURONS][NEURONS + 3]; /* rows hear. After the neurons come A, B and the steady push */
    int is_switch[NEURONS];
    int hears;     /* 1 if A comes in anywhere, plus 2 if B does */
    int as_weight; /* how a control works: see `step` */
} Polymer;

typedef struct {
    whole at[NEURONS];
} State;

/* One step. `signals` has 1 for A and 2 for B.
   A switch is on or off: a control above 0 closes it, and any other control does nothing.
   With `as_weight`, a control is a wire with a weight of -20 instead. Then one below 0 pushes its switch up. */
static State step(const Polymer *p, const State *state, int signals) {
    const int n = p->neurons;
    const int64_t outside[3] = {signals & 1, signals >> 1 & 1, 1};
    State after = {{0}};
    for (int i = 0; i < n; i++) {
        whole heard = 0;
        int closed = 0;
        for (int j = 0; j < n + 3; j++) {
            const int64_t weight = p->weights[i][j];
            if (!weight) continue;
            const whole value = j < n ? state->at[j] : outside[j - n];
            if (weight == CONTROL && !p->as_weight) closed |= value > 0;
            else heard += weight * value;
        }
        after.at[i] = p->is_switch[i] && (closed || heard < 0) ? 0 : heard;
    }
    return after;
}

/* The polymers as research/packed.py hands them over. */
#define PACKED int count, const int *neurons, const int64_t *weights, const int *switches, const int *hears, int as_weight
#define UNPACK(k) unpack(k, neurons, weights, switches, hears, as_weight)
#define FOR_EACH(k) _Pragma("omp parallel for schedule(dynamic, 8)") for (int k = 0; k < count; k++)

static Polymer unpack(int k, const int *neurons, const int64_t *weights, const int *switches, const int *hears, int as_weight) {
    Polymer p = {.neurons = neurons[k], .hears = hears[k], .as_weight = as_weight};
    memcpy(p.is_switch, switches + (size_t)k * NEURONS, sizeof p.is_switch);
    memcpy(p.weights, weights + (size_t)k * NEURONS * (NEURONS + 3), sizeof p.weights);
    return p;
}
