/* What a polymer says from some state on. Two states are the same to it if this is always the same. */
#pragma once
#include "hashing.h"

#define SOON 5 /* all futures up to this length are tried */
#define LONG_FUTURES 76

/* One setting for a while, then another, again and again. In step with a loop, this drives a counter as far as it goes. */
static int driven(int future, int t) {
    int count = 0;
    for (int half = 0; half <= 3; half++)
        for (int one = 0; one < 4; one++)
            for (int other = one; other < 4; other++)
                for (int late = 0; late < (half ? 2 * half : 1); late++) {
                    if ((one == other) != !half) continue;
                    if (count++ == future) return half && (t + late) / half % 2 ? other : one;
                }
    return 0;
}

static uint64_t hear_soon(const Polymer *p, const State *state, int ahead) {
    uint64_t heard = scramble(label(state->at[0]) + ahead);
    for (int signals = 0; ahead && signals < 4; signals++) {
        if (signals & ~p->hears) continue;
        const State next = step_if_it_fits(p, state, signals);
        heard = scramble(heard * 31 + hear_soon(p, &next, ahead - 1) + signals);
    }
    return heard;
}

static uint64_t hear_later(const Polymer *p, const State *state, int length, const uint8_t *futures) {
    uint64_t heard = 7;
    for (int k = 0; k < LONG_FUTURES; k++) {
        State now = *state;
        for (int t = 0; t < length; t++) {
            now = step_if_it_fits(p, &now, futures[k * length + t] & p->hears);
            heard = scramble(heard ^ label(now.at[0]));
        }
    }
    return heard;
}
