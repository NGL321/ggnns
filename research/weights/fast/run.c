/* What polymers say, for signals of any strength. */
#include "weighted.h"

/* said has `steps` numbers for each polymer: its readout. All neurons start at 0. */
void run_all(WEIGHTED, int steps, const double *a, const double *b, double *said) {
    FOR_EACH(k) {
        const Weighted p = UNPACK(k);
        double now[NEURONS] = {0}, next[NEURONS] = {0};
        for (int t = 0; t < steps; t++) {
            step(&p, now, a[t], b[t], next);
            memcpy(now, next, sizeof now);
            said[(size_t)k * steps + t] = now[0];
        }
    }
}
