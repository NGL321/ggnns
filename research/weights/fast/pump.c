/* Can shutting switches in some order make a polymer grow, although it never does while they stay as they are? */
#include "weighted.h"

#define LONGEST 12
#define ROUNDS 60

static void times(int n, const double *one, const double *other, double *result) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            double sum = 0;
            for (int k = 0; k < n; k++) sum += one[i * n + k] * other[k * n + j];
            result[i * n + j] = sum;
        }
}

/* By which factor this matrix grows per use in the long run: its largest eigenvalue, from its own powers. */
static double growth(int n, const double *matrix) {
    double power[NEURONS * NEURONS], next[NEURONS * NEURONS], logs = 0;
    memcpy(power, matrix, sizeof(double) * n * n);
    double weight = 1;
    for (int r = 0; r < 24; r++) { /* square it again and again */
        double most = 0;
        for (int i = 0; i < n * n; i++) most = fmax(most, fabs(power[i]));
        if (most < 1e-200) return 0;
        logs += log(most) * weight;
        for (int i = 0; i < n * n; i++) power[i] /= most;
        times(n, power, power, next);
        memcpy(power, next, sizeof(double) * n * n);
        weight /= 2;
    }
    return exp(logs);
}

/* single  the most that any set of shut switches grows per step
   any     the most that any order of up to LONGEST sets grows per step. The search keeps only orders that are still large */
void pump_all(WEIGHTED, double *single, double *any) {
    FOR_EACH(k) {
        const Weighted p = UNPACK(k);
        const int n = p.neurons, size = n * n;
        double frames[8][NEURONS * NEURONS] = {{0}};
        int shut[3], switches = 0, count = 1;
        for (int i = 0; i < n; i++)
            if (p.is_switch[i]) shut[switches++] = i, count *= 2;
        for (int f = 0; f < count; f++)
            for (int i = 0; i < n; i++) {
                int open = 1;
                for (int s = 0; s < switches; s++) open &= !(shut[s] == i && f >> s & 1);
                for (int j = 0; j < n && open; j++) frames[f][i * n + j] = p.weights[i][j];
            }
        single[k] = any[k] = 0;
        for (int f = 0; f < count; f++) single[k] = fmax(single[k], growth(n, frames[f]));
        enum { KEPT = 256 };
        double(*now)[NEURONS * NEURONS] = malloc(sizeof *now * KEPT), (*next)[NEURONS * NEURONS] = malloc(sizeof *now * KEPT * 8);
        double *sizes = malloc(sizeof(double) * KEPT * 8);
        int here = 0;
        for (int f = 0; f < count; f++) memcpy(now[here++], frames[f], sizeof(double) * size);
        for (int length = 2; length <= LONGEST; length++) {
            int made = 0;
            for (int i = 0; i < here; i++)
                for (int f = 0; f < count; f++) {
                    times(n, frames[f], now[i], next[made]);
                    double sum = 0;
                    for (int j = 0; j < size; j++) sum += next[made][j] * next[made][j];
                    sizes[made] = sum;
                    any[k] = fmax(any[k], pow(growth(n, next[made]), 1.0 / length));
                    made++;
                }
            here = 0;
            while (here < KEPT && here < made) {
                int best = 0;
                for (int i = 1; i < made; i++)
                    if (sizes[i] > sizes[best]) best = i;
                memcpy(now[here++], next[best], sizeof(double) * size);
                sizes[best] = -1;
            }
        }
        any[k] = fmax(any[k], single[k]);
        free(now), free(next), free(sizes);
    }
}
