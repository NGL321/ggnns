/* Words are sequences of settings of A and B. Short ones build the table, and long ones put it to the test. */
#define SHORT 9
#define LONG 128
#define SYSTEMATIC 3 /* all words up to this length are used */
#define ALL_SHORT 85 /* how many those are */
#define BEAM 32

typedef struct {
    int length;
    uint8_t settings[LONG + 80];
} Word;

static uint32_t draw(uint32_t *seed) {
    *seed ^= *seed << 13;
    *seed ^= *seed >> 17;
    *seed ^= *seed << 5;
    return *seed;
}

/* The same setting for a while, then another one. */
static void fill_with_runs(uint8_t *settings, int length, int longest, uint32_t *seed) {
    for (int t = 0; t < length;) {
        const int setting = draw(seed) & 3;
        for (int left = 1 + draw(seed) % longest; left && t < length; left--) settings[t++] = setting;
    }
}

/* A short pattern again and again, then another one. */
static void fill_with_patterns(uint8_t *settings, int length, uint32_t *seed) {
    for (int t = 0; t < length;) {
        uint8_t pattern[6];
        const int size = 1 + draw(seed) % 6;
        for (int i = 0; i < size; i++) pattern[i] = draw(seed) & 3;
        const int total = size * (1 + draw(seed) % 12);
        for (int i = 0; i < total && t < length; i++) settings[t++] = pattern[i % size];
    }
}

static void fill_at_random(uint8_t *settings, int length, uint32_t *seed) {
    for (int t = 0; t < length; t++) settings[t] = draw(seed) & 3;
}

static int short_words(Word *words, int extra, uint32_t *seed) {
    int count = 1, layer = 0;
    words[0].length = 0;
    for (int length = 1; length <= SYSTEMATIC; length++) {
        const int end = count;
        for (int i = layer; i < end; i++)
            for (int setting = 0; setting < 4; setting++) {
                words[count] = words[i];
                words[count].settings[words[count].length++] = setting;
                count++;
            }
        layer = end;
    }
    for (int i = 0; i < extra; i++, count++) {
        words[count].length = SYSTEMATIC + 1 + draw(seed) % (SHORT - SYSTEMATIC);
        if (i % 2) fill_at_random(words[count].settings, words[count].length, seed);
        else fill_with_runs(words[count].settings, words[count].length, SHORT, seed);
    }
    return count;
}

typedef struct {
    whole state[NEURONS];
    int from;
    uint8_t setting;
} Candidate;

/* A number that is the same for two states only by a rare accident. */
static uint64_t mark_of(const whole *state) {
    uint64_t mark = 1469598103934665603ULL;
    for (int i = 0; i < NEURONS; i++) {
        mark = (mark ^ (uint64_t)state[i] ^ (uint64_t)(state[i] >> 64) * 31) * 0x9E3779B97F4A7C15ULL;
        mark ^= mark >> 29;
    }
    return mark;
}

static whole total_size(const whole *state, int neurons) {
    whole total = 0;
    for (int i = 0; i < neurons; i++) total += state[i] < 0 ? -state[i] : state[i];
    return total;
}

/* Finds settings that drive one neuron as far up or down as it goes, and puts the polymer into that state.
   Half of the candidates that are kept at each step are the best so far, the other half have the largest values. */
static int push(const Polymer *p, whole *state, int neuron, int direction, int steps, uint8_t *settings) {
    static __thread Candidate kept[LONG + 1][BEAM];
    int counts[LONG + 1] = {1}, t = 0;
    memcpy(kept[0][0].state, state, sizeof kept[0][0].state);
    for (; t < steps; t++) {
        Candidate next[4 * BEAM];
        uint64_t marks[4 * BEAM];
        char used[4 * BEAM] = {0};
        int count = 0, chosen = 0;
        for (int k = 0; k < counts[t]; k++)
            for (int setting = 0; setting < 4; setting++) {
                Candidate *one = &next[count];
                *one = (Candidate){.from = k, .setting = setting};
                memcpy(one->state, kept[t][k].state, sizeof one->state);
                if (!step(p, one->state, setting)) continue;
                int known = 0;
                marks[count] = mark_of(one->state);
                for (int i = 0; i < count && !known; i++) known = marks[i] == marks[count];
                count += !known;
            }
        if (!count) break;
        for (int half = 0; half < 2; half++)
            for (int r = 0; r < BEAM / 2 && chosen < count; r++) {
                int best = -1;
                whole most = 0;
                for (int i = 0; i < count; i++) {
                    const whole value = half ? total_size(next[i].state, p->neurons) : direction * next[i].state[neuron];
                    if (!used[i] && (best < 0 || value > most)) best = i, most = value;
                }
                used[best] = 1;
                kept[t + 1][chosen++] = next[best];
            }
        counts[t + 1] = chosen;
    }
    int best = 0;
    for (int k = 1; k < counts[t]; k++)
        if (direction * kept[t][k].state[neuron] > direction * kept[t][best].state[neuron]) best = k;
    memcpy(state, kept[t][best].state, sizeof kept[t][best].state);
    for (int back = t; back > 0; back--) {
        settings[back - 1] = kept[back][best].setting;
        best = kept[back][best].from;
    }
    return t;
}

/* Pushes one neuron after another to its limits. This finds gates that count. */
static void fill_with_pushes(const Polymer *p, uint8_t *settings, int length, uint32_t *seed) {
    whole state[NEURONS] = {0};
    int t = 0;
    while (t < length) {
        const int neuron = draw(seed) % p->neurons, direction = draw(seed) & 1 ? 1 : -1;
        int steps = 1 + draw(seed) % 30;
        if (steps > length - t) steps = length - t;
        const int done = push(p, state, neuron, direction, steps, settings + t);
        if (!done) break;
        t += done;
    }
    fill_at_random(settings + t, length - t, seed);
}

static void test_word(const Polymer *p, uint8_t *settings, int length, int number, uint32_t *seed) {
    switch (number % 5) {
        case 0: fill_with_pushes(p, settings, length, seed); break;
        case 1: fill_at_random(settings, length, seed); break;
        case 2: fill_with_runs(settings, length, 25, seed); break;
        case 3: fill_with_runs(settings, length, 6, seed); break;
        default: fill_with_patterns(settings, length, seed);
    }
}
