/* A polymer whose wires have any strength, and one step of it. */
#pragma once
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define NEURONS 6
#define HEARD (NEURONS + 3) /* after the neurons come A, B and the steady push */
#define CEILING 1e12        /* keeps polymers that run away within what numbers can hold */

typedef struct {
    int neurons;
    double weights[NEURONS][HEARD];
    int is_switch[NEURONS];
    double closes[NEURONS][HEARD]; /* for a control: it closes the switch while it's above this. For any other wire: infinity */
} Weighted;

/* A switch is on or off. A control that's high enough closes it, and any other control does nothing. */
static void step(const Weighted *p, const double *now, double a, double b, double *next) {
    const double outside[3] = {a, b, 1};
    for (int i = 0; i < p->neurons; i++) {
        double heard = 0;
        int closed = 0;
        for (int j = 0; j < HEARD; j++) {
            if (j >= p->neurons && j < NEURONS) continue;
            const double value = j < NEURONS ? now[j] : outside[j - NEURONS];
            heard += p->weights[i][j] * value;
            closed |= value > p->closes[i][j];
        }
        if (p->is_switch[i] && (closed || heard < 0)) heard = 0;
        next[i] = heard > CEILING ? CEILING : heard < -CEILING ? -CEILING : heard;
    }
}

#define WEIGHTED int count, const int *neurons, const double *weights, const int *switches, const double *closes
#define FOR_EACH(k) _Pragma("omp parallel for schedule(dynamic, 16)") for (int k = 0; k < count; k++)
#define UNPACK(k) unpack(k, neurons, weights, switches, closes)

static Weighted unpack(int k, const int *neurons, const double *weights, const int *switches, const double *closes) {
    Weighted p = {.neurons = neurons[k]};
    memcpy(p.weights, weights + (size_t)k * NEURONS * HEARD, sizeof p.weights);
    memcpy(p.is_switch, switches + (size_t)k * NEURONS, sizeof p.is_switch);
    memcpy(p.closes, closes + (size_t)k * NEURONS * HEARD, sizeof p.closes);
    return p;
}
