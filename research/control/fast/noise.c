/* A polymer that reads something hidden behind noise. It says what the next reading would be without the noise. */
#include "search.h"
#include "solve.h"
#include "world.h"

#define LOST 1e6
#define FREE (NEURONS * HEARD) /* the most weights that can be free */
#define KEPT 8                 /* this many of the random draws are fitted */

/* Many runs of `length` steps, each from 0. The first `start` steps of a run don't count. `inside` has two random numbers for
   each step, which shake the state, and `outside` has one, which is added to the reading. */
typedef struct {
    int steps, length, start;
    const double *inside, *outside;
} Signals;

static int counted(const Signals *s) { return s->steps / s->length * (s->length - s->start); }

/* The mean squared error over the first `steps` steps. If there's room in `off`, it gets every single error. */
static double mistake(const Weighted *p, const World *w, const Signals *s, int steps, double *off) {
    double now[NEURONS], next[NEURONS] = {0}, state[2], total = 0;
    int count = 0;
    for (int t = 0; t < steps; t++) {
        if (t % s->length == 0) memset(now, 0, sizeof now), memset(state, 0, sizeof state);
        step(p, now, shown(w, state) + s->outside[t], 0, next);
        memcpy(now, next, sizeof now);
        move(w, state, 0);
        state[0] += s->inside[2 * t], state[1] += s->inside[2 * t + 1];
        const double one = now[0] - shown(w, state);
        if (!(fabs(one) < LOST)) return LOST * LOST * (2 - (double)t / steps); /* holding out longer is better */
        if (t % s->length < s->start) continue;
        if (off) off[count] = one;
        total += one * one, count++;
    }
    return count ? total / count : INFINITY;
}

/* Goes toward the least squared error, with careful steps (Levenberg and Marquardt). `room` holds the errors, those of a trial,
   and the slopes for every free weight. Gives the error at the end. */
static double fit(Weighted *p, const int *free_wires, const World *w, const Signals *s, int rounds, double *room) {
    const int size = counted(s);
    int spots[FREE], n = 0;
    for (int i = 0; i < FREE; i++)
        if (free_wires[i]) spots[n++] = i;
    double *off = room, *trial = room + size, *slopes = room + 2 * size, careful = 1e-2;
    double error = mistake(p, w, s, s->steps, off);
    if (error >= LOST) return error;
    for (int round = 0; round < rounds; round++) {
        for (int k = 0; k < n; k++) {
            Weighted near = *p;
            const double by = 1e-6 * fmax(fabs((&p->weights[0][0])[spots[k]]), 0.1);
            (&near.weights[0][0])[spots[k]] += by;
            const int lost = mistake(&near, w, s, s->steps, slopes + k * size) >= LOST;
            for (int t = 0; t < size; t++) slopes[k * size + t] = lost ? 0 : (slopes[k * size + t] - off[t]) / by;
        }
        double squares[FREE * FREE], right[FREE];
        for (int k = 0; k < n; k++) {
            right[k] = -dot(slopes + k * size, off, size);
            for (int l = 0; l <= k; l++) squares[k * n + l] = squares[l * n + k] = dot(slopes + k * size, slopes + l * size, size);
        }
        int better = 0;
        for (int again = 0; again < 10 && !better; again++) {
            double change[FREE];
            Weighted next = *p;
            if (solve_damped(squares, right, careful, n, change)) {
                for (int k = 0; k < n; k++) (&next.weights[0][0])[spots[k]] += change[k];
                const double now = mistake(&next, w, s, s->steps, trial);
                better = now < error;
                if (better) {
                    double *old = off;
                    *p = next, error = now, off = trial, trial = old;
                }
            }
            careful = better ? fmax(careful / 5, 1e-12) : careful * 6;
        }
        if (!better) break;
    }
    return error;
}

/* wires    1 for every weight that's free
   draws    how many random weights are tried first, and `first` how many steps they are judged by. The best few are then fitted.
            With 0 draws, only the weights that the polymers have are
   best     the best weights, and `error` the mean squared error with them */
void learn_all(WEIGHTED, const int *wires, const double *world, int draws, int rounds, int first, int steps, int length, int start,
               const double *inside, const double *outside, double *best, double *error) {
    const World w = world_of(world);
    const Signals s = {steps, length, start, inside, outside};
    FOR_EACH(k) {
        const Weighted plain = UNPACK(k);
        const int *free_wires = wires + (size_t)k * FREE;
        Random r = random_for(k);
        Weighted top[KEPT];
        double scores[KEPT];
        for (int i = 0; i < KEPT; i++) top[i] = plain, scores[i] = INFINITY;
        if (!draws) scores[0] = 0;
        for (int d = 0; d < draws; d++) {
            Weighted p = plain;
            draw(&p, free_wires, &r);
            const double now = mistake(&p, &w, &s, first, NULL);
            int worst = 0;
            for (int i = 1; i < KEPT; i++)
                if (scores[i] > scores[worst]) worst = i;
            if (now < scores[worst]) scores[worst] = now, top[worst] = p;
        }
        double *room = malloc(sizeof(double) * counted(&s) * (FREE + 2));
        error[k] = INFINITY;
        for (int i = 0; i < KEPT; i++) {
            if (scores[i] == INFINITY) continue;
            const double now = fit(&top[i], free_wires, &w, &s, rounds, room);
            if (now < error[k]) error[k] = now, memcpy(best + (size_t)k * FREE, top[i].weights, sizeof top[i].weights);
        }
        free(room);
    }
}

/* The error with the weights that they have. */
void test_all(WEIGHTED, const double *world, int steps, int length, int start, const double *inside, const double *outside, double *error) {
    const World w = world_of(world);
    const Signals s = {steps, length, start, inside, outside};
    FOR_EACH(k) {
        const Weighted p = UNPACK(k);
        error[k] = mistake(&p, &w, &s, steps, NULL);
    }
}
