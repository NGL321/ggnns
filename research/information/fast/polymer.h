/* A polymer, and one step of it in whole numbers. */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define NEURONS 6

typedef __int128 whole; /* room for about 36 digits */

typedef struct {
    int neurons;
    int64_t weights[NEURONS][NEURONS + 3]; /* rows hear. After the neurons come A, B and the steady push */
    int is_switch[NEURONS];
    int hears; /* 1 if A comes in anywhere, plus 2 if B does */
} Polymer;

typedef struct {
    whole at[NEURONS];
} State;

/* One step. `signals` has 1 for A and 2 for B. */
static State step(const Polymer *p, const State *state, int signals) {
    const int n = p->neurons;
    const int64_t outside[3] = {signals & 1, signals >> 1 & 1, 1};
    State after = {{0}};
    for (int i = 0; i < n; i++) {
        whole heard = 0;
        for (int j = 0; j < n; j++)
            if (p->weights[i][j]) heard += p->weights[i][j] * state->at[j];
        for (int j = 0; j < 3; j++) heard += p->weights[i][n + j] * outside[j];
        after.at[i] = p->is_switch[i] && heard < 0 ? 0 : heard;
    }
    return after;
}

static uint64_t scramble(uint64_t h) {
    h ^= h >> 33;
    h *= 0xff51afd7ed558ccdULL;
    h ^= h >> 33;
    h *= 0xc4ceb9fe1a85ec53ULL;
    return h ^ h >> 33;
}

static uint64_t label(whole value) {
    return scramble((uint64_t)value * 0x9E3779B97F4A7C15ULL ^ scramble((uint64_t)(value >> 64) + 1));
}

static double bits_of(double share) { return share > 0 ? -share * log2(share) : 0; }

static Polymer unpack(int k, const int *neurons, const int64_t *weights, const int *switches, const int *hears) {
    Polymer p = {.neurons = neurons[k], .hears = hears[k]};
    memcpy(p.is_switch, switches + (size_t)k * NEURONS, sizeof p.is_switch);
    memcpy(p.weights, weights + (size_t)k * NEURONS * (NEURONS + 3), sizeof p.weights);
    return p;
}
