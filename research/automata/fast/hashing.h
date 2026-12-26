/* Labels for states: two of them are the same only by a rare accident. */
#pragma once
#include "polymer.h" /* research/fast */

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

static uint64_t label_of_state(const State *state) {
    uint64_t all = 3;
    for (int i = 0; i < NEURONS; i++) all = scramble(all ^ label(state->at[i]));
    return all;
}

/* Numbers that keep growing don't fit into 128 bits after a while. Whatever comes after that isn't used. */
static int fits(const State *state) {
    const whole limit = (whole)1 << 120;
    for (int i = 0; i < NEURONS; i++)
        if (state->at[i] > limit || state->at[i] < -limit) return 0;
    return 1;
}

/* One step, or none if the numbers are too large already. */
static State step_if_it_fits(const Polymer *p, const State *state, int signals) {
    return fits(state) ? step(p, state, signals) : *state;
}
