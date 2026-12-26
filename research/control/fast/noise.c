/* A polymer that reads something hidden behind noise. It says what the next reading would be without the noise. */
#include "search.h"
#include "world.h"

#define LOST 1e6

/* The mean squared error. `inside` has two random numbers for each step, which shake the state, and `outside` has one, which is
   added to the reading. */
static double mistake(const Weighted *p, const World *w, int steps, int start, const double *inside, const double *outside) {
    double now[NEURONS] = {0}, next[NEURONS] = {0}, state[2] = {0}, total = 0;
    for (int t = 0; t < steps; t++) {
        step(p, now, shown(w, state) + outside[t], 0, next);
        memcpy(now, next, sizeof now);
        move(w, state, 0);
        state[0] += inside[2 * t], state[1] += inside[2 * t + 1];
        const double off = shown(w, state) - now[0];
        if (!(fabs(off) < LOST)) return LOST * LOST * (2 - (double)t / steps); /* holding out longer is better */
        if (t >= start) total += off * off;
    }
    return total / (steps - start);
}

/* wires    1 for every weight that's free
   draws    how many random weights are tried first. With 0, it starts from the weights that they have
   first    how many steps the draws are judged by. The best of them is then improved over all steps
   best     the best weights, and `error` the mean squared error with them */
void learn_all(WEIGHTED, const int *wires, const double *world, int draws, int rounds, int first, int steps, int start,
               const double *inside, const double *outside, double *best, double *error) {
    const World w = world_of(world);
    FOR_EACH(k) {
        const Weighted plain = UNPACK(k);
        const int *free_wires = wires + (size_t)k * NEURONS * HEARD;
        Random r = random_for(k);
        Weighted top = plain;
        double score = INFINITY;
        for (int d = 0; d < draws; d++) {
            Weighted p = plain;
            draw(&p, free_wires, &r);
            const double now = mistake(&p, &w, first, start, inside, outside);
            if (now < score) score = now, top = p;
        }
        score = mistake(&top, &w, steps, start, inside, outside);
        for (int round = 0; round < rounds; round++) {
            Weighted p = top;
            nudge(&p, free_wires, round, rounds, &r);
            const double now = mistake(&p, &w, steps, start, inside, outside);
            if (now < score) score = now, top = p;
        }
        memcpy(best + (size_t)k * NEURONS * HEARD, top.weights, sizeof top.weights);
        error[k] = score;
    }
}

/* The same without a search: the error with the weights that they have. */
void test_all(WEIGHTED, const double *world, int steps, int start, const double *inside, const double *outside, double *error) {
    const World w = world_of(world);
    FOR_EACH(k) {
        const Weighted p = UNPACK(k);
        error[k] = mistake(&p, &w, steps, start, inside, outside);
    }
}
