/* A polymer, and one step of it in whole numbers. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define NEURONS 9 /* up to six neurons, and up to three gates */
#define CONTROL -20

typedef __int128 whole; /* room for about 30 digits */

typedef struct {
    int neurons;
    int64_t weights[NEURONS][NEURONS + 3]; /* rows hear. After the neurons come A, B and the steady push */
    int gate[NEURONS];                     /* 1, 2, ... for switches, in order. 0 for all other neurons */
    int watched;                           /* what is recorded: see `seen` */
    int as_weight;                         /* 1 if a control is an ordinary wire with a weight of -20 */
} Polymer;

enum { READOUT = -1, NOT_SHUT = 100 };

/* One step. `setting` has 1 for A and 2 for B. Returns 0 if a number gets too large.
   A switch is on or off: a control above 0 closes it, however large the signal is, and any other control does nothing.
   With `as_weight`, a control pushes with -20 instead, as in the rest of the project.
   Behind the neurons, the state keeps whether each gate was held shut (0) or not (1). */
static int step(const Polymer *p, whole *state, int setting) {
    const whole limit = (whole)1 << 100;
    const int64_t outside[3] = {setting & 1, setting >> 1 & 1, 1};
    const int n = p->neurons;
    whole after[NEURONS] = {0};
    for (int i = 0; i < n; i++) {
        whole heard = 0;
        int controlled = 0;
        for (int j = 0; j < n + 3; j++) {
            const int64_t weight = p->weights[i][j];
            if (!weight) continue;
            const whole value = j < n ? state[j] : outside[j - n];
            if (p->gate[i] && weight == CONTROL && !p->as_weight) controlled |= value > 0;
            else heard += weight * value;
        }
        if (p->gate[i]) {
            after[n + p->gate[i] - 1] = !(controlled || heard < 0);
            if (controlled || heard < 0) heard = 0;
        }
        if (heard > limit || heard < -limit) return 0;
        after[i] = heard;
    }
    memcpy(state, after, sizeof after);
    return 1;
}

static int run(const Polymer *p, whole *state, const uint8_t *word, int length) {
    for (int t = 0; t < length; t++)
        if (!step(p, state, word[t])) return 0;
    return 1;
}
