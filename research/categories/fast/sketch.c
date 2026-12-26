/* Runs a sketch: a few switches with straight wires between them. Each wire is a fraction of polynomials in the delay.

   A row is a sum of wires. Row 0 is the readout. Every other row belongs to a switch, as its signal or as a control. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define LONGEST 24 /* coefficients of a polynomial */
#define SOURCES 6  /* A, B, the pulse at the start, and up to three switches */
#define STEPS 44

typedef __int128 whole;

/* wires, from, into   how many wires there are, what each one carries, and to which row
   above, below        LONGEST coefficients for each
   rows, gate_of       how many rows there are, and the switch that each belongs to, or -1
   is_control          1 for a control, 0 for a signal
   order               the switches in the order in which they answer within a step
   signals             [run][step][A or B]
   carried             [wire][run][step]: what comes out of it
   said                [switch][run][step] */
void run_sketch(int wires, const int *from, const int *into, const int64_t *above, const int64_t *below, int rows, const int *gate_of,
                const int *is_control, int gates, const int *order, int runs, const int *signals, int on, double *carried, double *said) {
    int above_size[64], below_size[64];
    for (int w = 0; w < wires; w++) {
        above_size[w] = below_size[w] = LONGEST;
        while (above_size[w] && !above[w * LONGEST + above_size[w] - 1]) above_size[w]--;
        while (below_size[w] && !below[w * LONGEST + below_size[w] - 1]) below_size[w]--;
    }
    whole(*in)[STEPS] = malloc(sizeof(whole[STEPS]) * SOURCES), (*out)[STEPS] = malloc(sizeof(whole[STEPS]) * (wires + 1));
    for (int r = 0; r < runs; r++) {
        for (int t = 0; t < STEPS; t++) {
            in[0][t] = signals[2 * (r * STEPS + t)], in[1][t] = signals[2 * (r * STEPS + t) + 1], in[2][t] = t ? 0 : on;
            for (int g = 0; g <= gates; g++) { /* the readout comes last */
                const int gate = g < gates ? order[g] : -1;
                whole signal = 0;
                int shut = 0;
                for (int row = 0; row < rows; row++) {
                    if (gate_of[row] != gate) continue;
                    whole sum = 0;
                    for (int w = 0; w < wires; w++) {
                        if (into[w] != row) continue;
                        whole value = 0;
                        for (int k = 0; k < above_size[w] && k <= t; k++) value += (whole)above[w * LONGEST + k] * in[from[w]][t - k];
                        for (int k = 1; k < below_size[w] && k <= t; k++) value -= (whole)below[w * LONGEST + k] * out[w][t - k];
                        out[w][t] = value;
                        sum += value;
                    }
                    if (is_control[row]) shut |= sum > 0;
                    else signal = sum;
                }
                if (gate >= 0) in[3 + gate][t] = shut || signal < 0 ? 0 : signal;
            }
        }
        for (int w = 0; w < wires; w++)
            for (int t = 0; t < STEPS; t++) carried[((size_t)w * runs + r) * STEPS + t] = (double)out[w][t];
        for (int g = 0; g < gates; g++)
            for (int t = 0; t < STEPS; t++) said[((size_t)g * runs + r) * STEPS + t] = (double)in[3 + g][t];
    }
    free(in), free(out);
}
