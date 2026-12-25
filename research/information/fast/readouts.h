/* What the readout says about the signals, over all histories of a few steps. Every history is played once. */

/* A history is a number: two bits for each step, the newest step lowest. The first bit is A, the second is B. */
static void play_all(const Polymer *p, State state, int left, uint32_t history, uint64_t *readouts) {
    if (!left) {
        readouts[history] = label(state.at[0]);
        return;
    }
    for (int signals = 0; signals < 4; signals++) play_all(p, step(p, &state, signals), left - 1, history << 2 | signals, readouts);
}

/* Numbers the different readouts 0, 1, 2, ... and returns how many there are. */
static int number_them(const uint64_t *readouts, int count, int *number) {
    const int room = 2 * count; /* a power of two */
    uint64_t *keys = malloc(sizeof(uint64_t) * room);
    int *values = malloc(sizeof(int) * room), different = 0;
    memset(values, -1, sizeof(int) * room);
    for (int i = 0; i < count; i++) {
        int place = scramble(readouts[i]) & (room - 1);
        while (values[place] >= 0 && keys[place] != readouts[i]) place = (place + 1) & (room - 1);
        if (values[place] < 0) keys[place] = readouts[i], values[place] = different++;
        number[i] = values[place];
    }
    free(keys), free(values);
    return different;
}

static double entropy(const int *counts, int different, double total) {
    double bits = 0;
    for (int i = 0; i < different; i++) bits += bits_of(counts[i] / total);
    return bits;
}

/* What is still open about the readout once the whole history of one signal is known. */
static double open_after_one(const int *number, int different, int steps, int signal) {
    int *counts = calloc(different, sizeof(int)), *found = malloc(sizeof(int) << steps);
    double bits = 0;
    for (int known = 0; known < 1 << steps; known++) {
        int kinds = 0;
        for (int other = 0; other < 1 << steps; other++) {
            uint32_t history = 0;
            for (int t = 0; t < steps; t++) history |= (known >> t & 1) << (2 * t + signal) | (other >> t & 1) << (2 * t + 1 - signal);
            if (!counts[number[history]]++) found[kinds++] = number[history];
        }
        for (int i = 0; i < kinds; i++) {
            bits += bits_of(counts[found[i]] / (double)(1 << steps));
            counts[found[i]] = 0;
        }
    }
    free(counts), free(found);
    return bits / (1 << steps);
}

/* print       two numbers that are equal for polymers with the same readouts, as they are and with A and B swapped
   bits        the readout's entropy, what A's history explains of it, and what B's does
   read        for A and then for B, for each step back: bits of the readout that this one signal explains
   difference  the same order: how often the readout changes if only this signal is flipped */
static void describe(const Polymer *p, int steps, uint64_t *print, double *bits, double *read, double *difference) {
    const int count = 1 << 2 * steps;
    uint64_t *readouts = malloc(sizeof(uint64_t) * count);
    print[0] = print[1] = 1;
    for (int t = 1; t <= steps; t++) {
        play_all(p, (State){{0}}, t, 0, readouts);
        for (int h = 0; h < 1 << 2 * t; h++) {
            const int swapped = (h & 0x55555555) << 1 | (h >> 1 & 0x55555555);
            print[0] = scramble(print[0] ^ readouts[h]);
            print[1] = scramble(print[1] ^ readouts[swapped]);
        }
    }
    int *number = malloc(sizeof(int) * count);
    const int different = number_them(readouts, count, number);
    int *counts = calloc(different, sizeof(int)), *with = malloc(sizeof(int) * different);
    for (int h = 0; h < count; h++) counts[number[h]]++;
    bits[0] = entropy(counts, different, count);
    for (int signal = 0; signal < 2; signal++) {
        bits[1 + signal] = bits[0] - open_after_one(number, different, steps, signal);
        for (int back = 0; back < steps; back++) {
            const int bit = 1 << (2 * back + signal);
            int changed = 0;
            memset(with, 0, sizeof(int) * different);
            for (int h = 0; h < count; h++) {
                changed += number[h] != number[h ^ bit];
                if (h & bit) with[number[h]]++;
            }
            double open = entropy(with, different, count / 2.0);
            for (int i = 0; i < different; i++) with[i] = counts[i] - with[i];
            open = (open + entropy(with, different, count / 2.0)) / 2;
            read[signal * steps + back] = bits[0] - open;
            difference[signal * steps + back] = changed / (double)count;
        }
    }
    free(readouts), free(number), free(counts), free(with);
}
