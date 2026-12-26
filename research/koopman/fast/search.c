/* Finds the smallest linear system that says the same as a polymer, with one matrix for each setting of A and B.

   Its numbers are measurements: what would be recorded after a certain future. Start with measurements from short
   words, and test the system on long ones. Whenever it is wrong, exactly one measurement was missing, and the word
   shows which. If that never ends, there is no finite system. */
#include "polymer.h"
#include "field.h"
#include "words.h"

#define LARGEST 72
#define SHORT_WORDS 400

typedef struct {
    int size;
    whole pasts[LARGEST + 1][NEURONS];                 /* states that tell all measurements apart */
    Word futures[LARGEST + 1];                         /* the measurements */
    uint64_t now[LARGEST + 1][LARGEST + 1];            /* what each past gives for each measurement */
    uint64_t later[4][LARGEST + 1][LARGEST + 1];       /* the same after one more step, for each setting */
    int filled;                                        /* how many rows and columns of these tables are done */
    uint64_t change[(LARGEST + 1) * (4 * LARGEST + 5)]; /* the matrices side by side, and then the record */
    int unfolded;                                      /* longest past or future in use */
} Linear;

static uint64_t seen(const Polymer *p, const whole *state) {
    if (p->watched == READOUT) return residue(state[0]);
    if (p->watched < NOT_SHUT) return state[p->watched] > 0;
    return state[p->neurons + p->watched - NOT_SHUT] > 0;
}

/* What is recorded after the word, or -1 if a number gets too large on the way. */
static int64_t after(const Polymer *p, const whole *state, const Word *word) {
    whole copy[NEURONS];
    memcpy(copy, state, sizeof copy);
    return run(p, copy, word->settings, word->length) ? (int64_t)seen(p, copy) : -1;
}

/* Takes the first measurements from a table of short pasts and futures. Also counts how many the table needs
   when pasts and futures have at most 0, 1, 2 or 3 steps. Returns 0 if there are too many. */
static int begin(const Polymer *p, Linear *linear, int extra, uint32_t *seed, int *by_length) {
    static const int up_to[SYSTEMATIC + 1] = {1, 5, 21, ALL_SHORT};
    Word *pasts = malloc(sizeof(Word) * SHORT_WORDS), *futures = malloc(sizeof(Word) * SHORT_WORDS);
    whole(*states)[NEURONS] = calloc(SHORT_WORDS, sizeof *states);
    int *lengths = malloc(sizeof(int) * SHORT_WORDS), different = 0;
    const int count = short_words(pasts, extra, seed);
    short_words(futures, extra, seed);
    for (int i = 0; i < count; i++) {
        run(p, states[different], pasts[i].settings, pasts[i].length);
        int known = 0;
        for (int j = 0; j < different && !known; j++) known = !memcmp(states[j], states[different], sizeof *states);
        if (known) memset(states[different], 0, sizeof *states);
        else lengths[different++] = pasts[i].length;
    }
    const size_t bytes = sizeof(uint64_t) * different * count;
    uint64_t *table = malloc(bytes), *work = malloc(bytes);
    int *rows = malloc(sizeof(int) * count), *columns = malloc(sizeof(int) * count);
    for (int i = 0; i < different; i++)
        for (int j = 0; j < count; j++) table[(size_t)i * count + j] = (uint64_t)after(p, states[i], &futures[j]);
    for (int length = 0; length <= SYSTEMATIC; length++) {
        int some = 0;
        while (some < different && lengths[some] <= length) some++;
        for (int i = 0; i < some; i++) memcpy(work + (size_t)i * up_to[length], table + (size_t)i * count, sizeof(uint64_t) * up_to[length]);
        by_length[length] = independent(work, some, up_to[length], rows, columns);
    }
    memcpy(work, table, bytes);
    linear->size = independent(work, different, count, rows, columns);
    linear->filled = linear->unfolded = 0;
    for (int k = 0; k < linear->size && k <= LARGEST; k++) {
        memcpy(linear->pasts[k], states[rows[k]], sizeof *states);
        linear->futures[k] = futures[columns[k]];
        if (lengths[rows[k]] > linear->unfolded) linear->unfolded = lengths[rows[k]];
        if (futures[columns[k]].length > linear->unfolded) linear->unfolded = futures[columns[k]].length;
    }
    free(pasts), free(futures), free(states), free(lengths), free(table), free(work), free(rows), free(columns);
    return linear->size < LARGEST;
}

/* Works out the matrices. Returns 0 if a number gets too large. */
static int work_out(const Polymer *p, Linear *linear) {
    const int size = linear->size, wide = 4 * size + 1;
    for (int i = 0; i < size; i++)
        for (int j = i < linear->filled ? linear->filled : 0; j < size; j++) {
            const int64_t value = after(p, linear->pasts[i], &linear->futures[j]);
            if (value < 0) return 0;
            linear->now[i][j] = value;
            for (int setting = 0; setting < 4; setting++) {
                whole state[NEURONS];
                memcpy(state, linear->pasts[i], sizeof state);
                const int64_t more = step(p, state, setting) ? after(p, state, &linear->futures[j]) : -1;
                if (more < 0) return 0;
                linear->later[setting][i][j] = more;
            }
        }
    linear->filled = size;
    uint64_t *square = malloc(sizeof(uint64_t) * size * size);
    for (int i = 0; i < size; i++) {
        memcpy(square + i * size, linear->now[i], sizeof(uint64_t) * size);
        for (int setting = 0; setting < 4; setting++)
            memcpy(linear->change + i * wide + setting * size, linear->later[setting][i], sizeof(uint64_t) * size);
        linear->change[i * wide + 4 * size] = seen(p, linear->pasts[i]);
    }
    const int solved = solve(square, linear->change, size, wide);
    free(square);
    return solved;
}

static void advance(const Linear *linear, uint64_t *values, int setting) {
    const int size = linear->size, wide = 4 * size + 1;
    uint64_t next[LARGEST + 1] = {0};
    for (int i = 0; i < size; i++)
        if (values[i])
            for (int j = 0; j < size; j++) next[j] = (next[j] + values[i] * linear->change[i * wide + setting * size + j]) % PRIME;
    memcpy(values, next, sizeof(uint64_t) * size);
}

static uint64_t record(const Linear *linear, const uint64_t *values) {
    const int size = linear->size, wide = 4 * size + 1;
    uint64_t total = 0;
    for (int i = 0; i < size; i++) total = (total + values[i] * linear->change[i * wide + 4 * size]) % PRIME;
    return total;
}

static void measure_at_rest(const Polymer *p, const Linear *linear, uint64_t *values) {
    const whole rest[NEURONS] = {0};
    for (int j = 0; j < linear->size; j++) values[j] = (uint64_t)after(p, rest, &linear->futures[j]);
}

/* The first step after which the linear system is wrong about the polymer, or -1. */
static int first_miss(const Polymer *p, const Linear *linear, const uint8_t *settings, int length) {
    uint64_t values[LARGEST + 1];
    whole state[NEURONS] = {0};
    measure_at_rest(p, linear, values);
    for (int t = 0; t < length && step(p, state, settings[t]); t++) {
        advance(linear, values, settings[t]);
        if (record(linear, values) != seen(p, state)) return t;
    }
    return -1;
}

/* Finds the step at which one of the measurements goes wrong, and adds the measurement that was missing there. */
static int learn(const Polymer *p, Linear *linear, const uint8_t *settings, int miss) {
    uint64_t values[LARGEST + 1];
    whole state[NEURONS] = {0};
    const int size = linear->size;
    measure_at_rest(p, linear, values);
    for (int t = 0; t <= miss; t++) {
        whole before[NEURONS];
        memcpy(before, state, sizeof before);
        step(p, state, settings[t]);
        advance(linear, values, settings[t]);
        for (int j = 0; j < size; j++) {
            const Word *future = &linear->futures[j];
            const int64_t value = after(p, state, future);
            if (value < 0 || (uint64_t)value == values[j]) continue;
            Word *added = &linear->futures[size];
            added->length = future->length + 1;
            added->settings[0] = settings[t];
            memcpy(added->settings + 1, future->settings, future->length);
            memcpy(linear->pasts[size], before, sizeof before);
            linear->size++;
            if (t > linear->unfolded) linear->unfolded = t;
            if (added->length > linear->unfolded) linear->unfolded = added->length;
            return 1;
        }
    }
    return 0;
}

/* The size of the smallest linear system for words of this length. It stops once `most` measurements aren't enough,
   and returns minus the size that it reached. */
static int find(const Polymer *p, int most, int extra, int tests, int length, uint32_t seed, int *by_length, int *unfolded) {
    Linear *linear = malloc(sizeof *linear);
    int fits = begin(p, linear, extra, &seed, by_length) && linear->size < most;
    uint8_t(*words)[LONG] = malloc(sizeof *words * tests);
    for (int i = 0; i < tests; i++) test_word(p, words[i], length, i, &seed);
    int start = 0;
    while (fits) {
        int miss = -1, i = start;
        if (!(fits = work_out(p, linear))) break;
        for (int tried = 0; tried < tests && miss < 0; tried++, i = (i + 1) % tests) {
            miss = first_miss(p, linear, words[i], length);
            if (miss >= 0) fits = learn(p, linear, words[i], miss) && linear->size < most;
        }
        if (miss < 0) break;
        start = (i + tests - 1) % tests; /* the same word may show more */
    }
    const int size = fits ? linear->size : -linear->size;
    *unfolded = linear->unfolded;
    free(words), free(linear);
    return size ? size : fits ? 0 : -1;
}

/* All polymers at once. The arrays have one entry, or one block, for each. No `most` can be above LARGEST. */
void find_all(int count, const int *neurons, const int64_t *weights, const int *gates, const int *watched, int as_weight,
              const int *most, int extra, int tests, int length, int seed, int *sizes, int *by_length, int *unfolded) {
#pragma omp parallel for schedule(dynamic, 8)
    for (int k = 0; k < count; k++) {
        Polymer p = {.neurons = neurons[k], .watched = watched[k], .as_weight = as_weight};
        for (int i = 0; i < p.neurons; i++) {
            p.gate[i] = gates[k * NEURONS + i];
            memcpy(p.weights[i], weights + ((size_t)k * NEURONS + i) * (NEURONS + 3), sizeof p.weights[i]);
        }
        sizes[k] = find(&p, most[k], extra, tests, length, 2463534242u + (k + 131071u * seed) * 7919u, by_length + (SYSTEMATIC + 1) * k, unfolded + k);
    }
}
