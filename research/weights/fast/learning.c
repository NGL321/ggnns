/* How far a polymer with one wrong weight is from itself with the right one, and what the slope says about it. */
#include "weighted.h"

/* How far a control opens its switch. `softness` 0: all or nothing. Otherwise a smooth step around the same level. */
static double opened(double control, double level, double softness, double *slope) {
    if (softness == 0) return *slope = 0, control > level ? 0 : 1;
    const double open = 1 / (1 + exp((control - level) / softness));
    *slope = -open * (1 - open) / softness;
    return open;
}

/* One step of the values and of their slopes with respect to the strength of the wire from `source` to `listener`. */
static void step_with_slope(const Weighted *p, int listener, int source, double unit, double softness, const double *outside,
                            const double *now, const double *slope, double *next, double *next_slope) {
    for (int i = 0; i < p->neurons; i++) {
        double heard = 0, changes = 0, open = 1, opens = 0;
        for (int j = 0; j < HEARD; j++) {
            if (j >= p->neurons && j < NEURONS) continue;
            const double value = j < NEURONS ? now[j] : outside[j - NEURONS], moves = j < NEURONS ? slope[j] : 0;
            heard += p->weights[i][j] * value;
            changes += p->weights[i][j] * moves;
            if (i == listener && j == source) changes += unit * value;
            if (isinf(p->closes[i][j])) continue;
            double steep;
            const double one = opened(value, p->closes[i][j], softness, &steep);
            opens = opens * one + open * steep * moves;
            open *= one;
        }
        if (p->is_switch[i]) {
            changes = heard > 0 ? open * changes + opens * heard : 0;
            heard = heard > 0 ? open * heard : 0;
        }
        next[i] = heard > CEILING ? CEILING : heard < -CEILING ? -CEILING : heard;
        next_slope[i] = fabs(heard) > CEILING ? 0 : changes;
    }
}

/* wires     [polymer][2]: listener and source of the weight that is wrong
   signals   [word][step][3]: A, B and the steady push
   loss      [polymer][strength]: the mean squared distance from what the polymer says with a strength of 1
   slope     [polymer][strength]: the slope of the loss, as learning by gradients would see it */
void loss_all(WEIGHTED, const int *wires, int strengths, const double *strength, double softness, int words, int steps,
              const double *signals, double *loss, double *slope) {
    FOR_EACH(k) {
        const Weighted right = UNPACK(k);
        const int listener = wires[2 * k], source = wires[2 * k + 1];
        const double unit = right.weights[listener][source];
        double *said = malloc(sizeof(double) * words * steps);
        for (int s = -1; s < strengths; s++) {
            Weighted p = right;
            if (s >= 0) p.weights[listener][source] = unit * strength[s];
            double total = 0, total_slope = 0;
            for (int word = 0; word < words; word++) {
                double now[NEURONS] = {0}, next[NEURONS] = {0}, moves[NEURONS] = {0}, next_moves[NEURONS] = {0};
                for (int t = 0; t < steps; t++) {
                    const size_t place = (size_t)word * steps + t;
                    step_with_slope(&p, listener, source, unit, softness, signals + 3 * place, now, moves, next, next_moves);
                    memcpy(now, next, sizeof now), memcpy(moves, next_moves, sizeof moves);
                    if (s < 0) {
                        said[place] = now[0];
                        continue;
                    }
                    total += (now[0] - said[place]) * (now[0] - said[place]);
                    total_slope += 2 * (now[0] - said[place]) * moves[0];
                }
            }
            if (s < 0) continue;
            loss[(size_t)k * strengths + s] = total / words / steps;
            slope[(size_t)k * strengths + s] = total_slope / words / steps;
        }
        free(said);
    }
}
