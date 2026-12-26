/* A polymer that reads a small world and pushes it. Finds weights with which the world comes to rest where it should be: at 0. */
#include "search.h"
#include "world.h"

#define FAR 50 /* a world that's this far off is lost */

/* One step of both. The world hears what the polymer said before, and the polymer hears what the world showed before. */
static void step_both(const Weighted *p, const World *w, double *now, double *state, double push) {
    double next[NEURONS] = {0};
    step(p, now, shown(w, state), 0, next);
    move(w, state, now[0] + push);
    memcpy(now, next, sizeof next);
}

/* How far the world is off on average. `worst` gets the largest distance at the ends of the segments. */
static double drive(const Weighted *p, const World *w, int steps, int segment, const double *push, const double *kick, double *worst) {
    double now[NEURONS] = {0}, state[2] = {0}, total = 0;
    *worst = 0;
    for (int t = 0; t < steps; t++) {
        state[0] += kick[t];
        step_both(p, w, now, state, push[t]);
        const double off = fabs(shown(w, state));
        if (!(off < FAR) || fabs(now[0]) > 20 * FAR) {
            *worst = INFINITY;
            return FAR * (2 - (double)t / steps); /* holding out longer is better */
        }
        total += off;
        if (t % segment >= segment - 24) *worst = fmax(*worst, off);
    }
    return total / steps;
}

/* wires      1 for every weight that's free
   world      eight numbers: see world_of
   first      how many steps the draws are judged by. The best of them, or the weights that the polymer already has if they're
              better, are then improved over all steps
   best       the best weights
   distance   how far the world is off on average with them, and `worst` the largest distance at the ends of the segments
   share      the share of all draws with which the world ends up close to 0 */
void find_all(WEIGHTED, const int *wires, const double *world, int draws, int rounds, int first, int steps, int segment, const double *push,
              const double *kick, double close, double *best, double *distance, double *worst, double *share) {
    const World w = world_of(world);
    FOR_EACH(k) {
        const Weighted plain = UNPACK(k);
        const int *free_wires = wires + (size_t)k * NEURONS * HEARD;
        Random r = random_for(k);
        Weighted top = plain;
        double end, score = drive(&top, &w, first, segment, push, kick, &end);
        int good = 0;
        for (int d = 0; d < draws; d++) {
            Weighted p = plain;
            draw(&p, free_wires, &r);
            const double now = drive(&p, &w, first, segment, push, kick, &end);
            good += end < close;
            if (now < score) score = now, top = p;
        }
        score = drive(&top, &w, steps, segment, push, kick, &end);
        for (int round = 0; round < rounds; round++) {
            Weighted p = top;
            nudge(&p, free_wires, round, rounds, &r);
            double here;
            const double now = drive(&p, &w, steps, segment, push, kick, &here);
            if (now < score) score = now, top = p, end = here;
        }
        memcpy(best + (size_t)k * NEURONS * HEARD, top.weights, sizeof top.weights);
        distance[k] = score, worst[k] = end, share[k] = (double)good / draws;
    }
}

/* The same without a search: how these polymers do with the weights that they have. */
void judge_all(WEIGHTED, const double *world, int steps, int segment, const double *push, const double *kick, double *distance,
               double *worst) {
    const World w = world_of(world);
    FOR_EACH(k) {
        const Weighted p = UNPACK(k);
        distance[k] = drive(&p, &w, steps, segment, push, kick, worst + k);
    }
}

/* readings and pushes: [polymer][step], for a look at a single run. `cut` is the step from which on the polymer no longer
   hears the world. It reads 0 instead, as if everything was fine. */
void film_all(WEIGHTED, const double *world, int steps, int cut, const double *push, const double *kick, double *readings, double *pushes) {
    const World w = world_of(world);
    FOR_EACH(k) {
        const Weighted p = UNPACK(k);
        double now[NEURONS] = {0}, state[2] = {0};
        for (int t = 0; t < steps; t++) {
            state[0] += kick[t];
            if (t < cut) step_both(&p, &w, now, state, push[t]);
            else {
                double next[NEURONS] = {0};
                step(&p, now, 0, 0, next);
                memcpy(now, next, sizeof next);
            }
            readings[(size_t)k * steps + t] = shown(&w, state);
            pushes[(size_t)k * steps + t] = now[0];
        }
    }
}
