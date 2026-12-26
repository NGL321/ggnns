/* What a polymer ends up doing while a setting of A and B is held. */
#include "weighted.h"

#define SETTLE 3000
#define WATCHED 1600
#define LONGEST 400 /* the longest rhythm that is looked for */
#define TRACED 4000 /* steps over which small differences are followed */

enum { REST, RHYTHM, CHAOS, UNCLEAR, GROWS, RUNS_AWAY };

static double largest(const double *now, int neurons) {
    double most = 0;
    for (int i = 0; i < neurons; i++) most = fmax(most, fabs(now[i]));
    return most;
}

/* By which factor a tiny difference grows per step, as a logarithm. Follows it through the same open and closed switches. */
static double growth_of_differences(const Weighted *p, const double *from, double a, double b) {
    double now[NEURONS], next[NEURONS], apart[NEURONS], then[NEURONS], total = 0;
    memcpy(now, from, sizeof now);
    for (int i = 0; i < NEURONS; i++) apart[i] = 1.0 / (i + 2);
    for (int t = 0; t < TRACED; t++) {
        step(p, now, a, b, next);
        double size = 0;
        for (int i = 0; i < p->neurons; i++) {
            then[i] = 0;
            if (!p->is_switch[i] || next[i] > 0)
                for (int j = 0; j < p->neurons; j++) then[i] += p->weights[i][j] * apart[j];
            size += then[i] * then[i];
        }
        size = sqrt(size);
        if (size < 1e-200) return -INFINITY;
        total += log(size);
        for (int i = 0; i < p->neurons; i++) apart[i] = then[i] / size;
        memcpy(now, next, sizeof now);
    }
    return total / TRACED;
}

/* Returns one of the names above. `length` gets the length of a rhythm, and `factor` the growth of small differences. */
static int settle(const Weighted *p, double *now, double a, double b, int *length, double *factor) {
    static __thread double seen[WATCHED][NEURONS];
    double next[NEURONS] = {0};
    *length = 0, *factor = 0;
    double halfway = 0;
    for (int t = 0; t < SETTLE; t++) {
        step(p, now, a, b, next);
        if (!memcmp(now, next, sizeof next)) return REST;
        memcpy(now, next, sizeof next);
        if (largest(now, p->neurons) > 1e9) return RUNS_AWAY;
        if (t >= SETTLE / 2 - LONGEST && t < SETTLE / 2) halfway = fmax(halfway, largest(now, p->neurons));
    }
    double most = 0;
    for (int t = 0; t < WATCHED; t++) {
        step(p, now, a, b, next);
        memcpy(now, next, sizeof next);
        memcpy(seen[t], now, sizeof next);
        most = fmax(most, largest(now, p->neurons));
    }
    if (most > 1.2 * halfway + 1e-6) return most > 1e9 ? RUNS_AWAY : GROWS;
    for (int size = 1; size <= LONGEST; size++) {
        int same = 1;
        for (int t = WATCHED - 2 * LONGEST; t + size < WATCHED && same; t++)
            for (int i = 0; i < p->neurons && same; i++) same = fabs(seen[t][i] - seen[t + size][i]) < 1e-7 * fmax(1, most);
        if (same) return *length = size, size == 1 ? REST : RHYTHM;
    }
    *factor = growth_of_differences(p, now, a, b);
    return *factor > 0.002 ? CHAOS : UNCLEAR;
}

/* [polymer][setting]: nothing, A, B, both. Every run starts at 0. */
void settle_all(WEIGHTED, int *ends, int *lengths, double *factors) {
    FOR_EACH(k) {
        const Weighted p = UNPACK(k);
        for (int setting = 0; setting < 4; setting++) {
            double now[NEURONS] = {0};
            const size_t place = (size_t)k * 4 + setting;
            ends[place] = settle(&p, now, setting & 1, setting >> 1, lengths + place, factors + place);
        }
    }
}
