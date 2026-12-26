/* Which switches are held shut at every step, and the pattern in which that repeats in the end. */
#include "polymer.h" /* research/fast */

#define STEPS 400
#define LONGEST 60 /* the longest pattern that is looked for */

/* A bit for each switch that is held shut in the coming step: its control is up, or what it hears is below 0.
   Hearing exactly 0 doesn't count. Then the switch is open, and nothing comes. */
static int held_shut(const Polymer *p, const State *state, int signals) {
    const int64_t outside[3] = {signals & 1, signals >> 1 & 1, 1};
    int shut = 0;
    for (int i = 0; i < p->neurons; i++) {
        if (!p->is_switch[i]) continue;
        whole heard = 0;
        int closed = 0;
        for (int j = 0; j < p->neurons + 3; j++) {
            const int64_t weight = p->weights[i][j];
            const whole value = j < p->neurons ? state->at[j] : outside[j - p->neurons];
            if (weight == CONTROL && !p->as_weight) closed |= value > 0;
            else heard += weight * value;
        }
        if (closed || heard < 0) shut |= 1 << i;
    }
    return shut;
}

static int too_large(const Polymer *p, const State *state) {
    const whole limit = (whole)1 << 115;
    for (int i = 0; i < p->neurons; i++)
        if (state->at[i] > limit || state->at[i] < -limit) return 1;
    return 0;
}

/* The shortest pattern that the last half of the record repeats at least three times, or 0. */
static int repeats_after(const int *record, int steps) {
    const int from = steps / 2, left = steps - from;
    for (int size = 1; size <= LONGEST && 3 * size <= left; size++) {
        int same = 1;
        for (int t = from; t + size < steps && same; t++) same = record[t] == record[t + size];
        if (same) return size;
    }
    return 0;
}

/* settings  what is heard at each step: `steps` numbers that are used for every polymer
   period    how long the pattern is, or 0 if there is none
   begins    from which step on it repeats
   shut      the pattern itself, one number for each step
   ran       how many steps were made before a value got too large */
void film_all(PACKED, const int *settings, int *period, int *begins, int *shut, int *ran) {
    FOR_EACH(k) {
        const Polymer p = UNPACK(k);
        State state = {{0}};
        int record[STEPS], t = 0;
        for (; t < STEPS && !too_large(&p, &state); t++) {
            record[t] = held_shut(&p, &state, settings[t]);
            state = step(&p, &state, settings[t]);
        }
        ran[k] = t;
        const int size = period[k] = repeats_after(record, t);
        if (!size) continue;
        int from = t - size;
        while (from > 0 && record[from - 1] == record[from - 1 + size]) from--;
        begins[k] = from;
        for (int i = 0; i < size; i++) shut[(size_t)k * LONGEST + i] = record[from + i];
    }
}
