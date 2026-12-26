/* What polymers say if any whole numbers come in as A and B. */
#include "polymer.h" /* research/fast */

static uint64_t scramble(uint64_t h) {
    h ^= h >> 33;
    h *= 0xff51afd7ed558ccdULL;
    h ^= h >> 33;
    h *= 0xc4ceb9fe1a85ec53ULL;
    return h ^ h >> 33;
}

/* One step, as in polymer.h, but A and B can be any numbers, and `on` is what the steady push counts as. If that's 1,000,
   then A and B are given in thousandths. A switch is on or off. */
static State step_with(const Polymer *p, const State *state, int64_t a, int64_t b, int64_t on) {
    const int n = p->neurons;
    const int64_t outside[3] = {a, b, on};
    State after = {{0}};
    for (int i = 0; i < n; i++) {
        whole heard = 0;
        int closed = 0;
        for (int j = 0; j < n + 3; j++) {
            const int64_t weight = p->weights[i][j];
            if (!weight) continue;
            const whole value = j < n ? state->at[j] : outside[j - n];
            if (weight == CONTROL) closed |= value > 0;
            else heard += weight * value;
        }
        after.at[i] = p->is_switch[i] && (closed || heard < 0) ? 0 : heard;
    }
    return after;
}

/* marks: a number for each polymer that is the same for two of them only if they said the same in all runs.
   signals has `runs` blocks of `steps` pairs (A, B). */
void mark_all(PACKED, int runs, int steps, const int *signals, int on, uint64_t *marks) {
    FOR_EACH(k) {
        const Polymer p = UNPACK(k);
        uint64_t mark = 11;
        for (int r = 0; r < runs; r++) {
            State state = {{0}};
            for (int t = 0; t < steps; t++) {
                const int *now = signals + 2 * ((size_t)r * steps + t);
                state = step_with(&p, &state, now[0], now[1], on);
                mark = scramble(mark ^ scramble((uint64_t)state.at[0] ^ (uint64_t)(state.at[0] >> 64) * 0x9E3779B97F4A7C15ULL));
            }
        }
        marks[k] = mark;
    }
}

/* The readout of each polymer at every step of every run. */
void say_all(PACKED, int runs, int steps, const int *signals, int on, double *said) {
    FOR_EACH(k) {
        const Polymer p = UNPACK(k);
        for (int r = 0; r < runs; r++) {
            State state = {{0}};
            for (int t = 0; t < steps; t++) {
                const int *now = signals + 2 * ((size_t)r * steps + t);
                state = step_with(&p, &state, now[0], now[1], on);
                said[((size_t)k * runs + r) * steps + t] = (double)state.at[0];
            }
        }
    }
}
