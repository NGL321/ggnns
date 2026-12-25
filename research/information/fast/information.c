/* Information measures for many polymers at once. All arrays have one entry, or one block, for each polymer. */
#include "polymer.h"
#include "readouts.h"
#include "situations.h"
#include "effects.h"

#define PACKED int count, const int *neurons, const int64_t *weights, const int *switches, const int *hears
#define EACH _Pragma("omp parallel for schedule(dynamic, 8)") for (int k = 0; k < count; k++)

void describe_all(PACKED, int steps, uint64_t *print, double *bits, double *read, double *difference) {
    EACH {
        const Polymer p = unpack(k, neurons, weights, switches, hears);
        const size_t block = (size_t)k * 2 * steps;
        describe(&p, steps, print + 2 * k, bits + 3 * k, read + block, difference + block);
    }
}

void count_situations_of_all(PACKED, int steps, int ahead, int most, int *number, double *bits) {
    EACH {
        const Polymer p = unpack(k, neurons, weights, switches, hears);
        count_situations(&p, steps, ahead, most, number + (size_t)k * (steps + 1), bits + (size_t)k * (steps + 1));
    }
}

void flip_long_ago_in_all(PACKED, int steps, int histories, double *difference) {
    EACH {
        const Polymer p = unpack(k, neurons, weights, switches, hears);
        flip_long_ago(&p, steps, histories, 88172645u + k, difference + (size_t)k * 2 * steps);
    }
}

static void collect(const Polymer *p, State state, int left, State *all, int *count) {
    if (!left) {
        all[(*count)++] = state;
        return;
    }
    for (int signals = 0; signals < 4; signals++) collect(p, step(p, &state, signals), left - 1, all, count);
}

/* One block of four for each neuron: carried and through, for the signal and the control. Only switches are filled in. */
void strengths_of_all(PACKED, int steps, double *carried, double *through) {
    EACH {
        const Polymer p = unpack(k, neurons, weights, switches, hears);
        State *states = malloc(sizeof(State) << 2 * steps);
        int found = 0;
        collect(&p, (State){{0}}, steps, states, &found);
        for (int i = 0; i < p.neurons; i++) {
            const size_t block = ((size_t)k * NEURONS + i) * 2;
            if (p.is_switch[i]) strength_of_a_switch(&p, i, states, found, carried + block, through + block);
        }
        free(states);
    }
}
