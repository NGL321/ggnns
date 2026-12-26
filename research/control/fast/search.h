/* Random weights, and small changes to them. */
#pragma once
#include "../../weights/fast/weighted.h"

#define SMALLEST 0.03
#define LARGEST 2.0

typedef struct {
    uint64_t at;
} Random;

static Random random_for(int k) { return (Random){0x9E3779B97F4A7C15ULL * (k + 1)}; }

static double uniform(Random *r) {
    r->at ^= r->at << 13, r->at ^= r->at >> 7, r->at ^= r->at << 17;
    return (r->at >> 11) * 0x1.0p-53;
}

/* wires has 1 for every weight that's free */
static void draw(Weighted *p, const int *wires, Random *r) {
    for (int i = 0; i < NEURONS; i++)
        for (int j = 0; j < HEARD; j++)
            if (wires[i * HEARD + j]) p->weights[i][j] = SMALLEST * pow(LARGEST / SMALLEST, uniform(r)) * (uniform(r) < 0.5 ? -1 : 1);
}

/* Changes every free weight by a random factor. They get smaller from round to round, down to 1.4%. */
static void nudge(Weighted *p, const int *wires, int round, int rounds, Random *r) {
    const double by = 0.7 * pow(0.02, (double)round / rounds);
    for (int i = 0; i < NEURONS; i++)
        for (int j = 0; j < HEARD; j++)
            if (wires[i * HEARD + j]) p->weights[i][j] *= exp(by * (2 * uniform(r) - 1)) * (uniform(r) < 0.02 ? -1 : 1);
}
