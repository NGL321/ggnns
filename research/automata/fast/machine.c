/* Finds the machine behind each polymer: states that some future tells apart, where each setting leads, and what is said. */
#include "every_state.h"
#include "futures.h"

/* If the neurons take finitely many values together, this is exact: start with states that say the same, and split
   them until all in a group lead to the same groups. Returns the number of groups. */
static int split(const States *s, int *group) {
    const int n = s->count;
    int count = 0, before = -1;
    int *finer = malloc(sizeof(int) * n), *first = malloc(sizeof(int) * s->room);
    for (int round = 0; count != before; round++) {
        before = count, count = 0;
        memset(first, -1, sizeof(int) * s->room);
        for (int k = 0; k < n; k++) {
            const int *next = s->next + 4 * k;
            uint64_t mark = round ? scramble(group[k] + 1) : label(s->all[k].at[0]);
            for (int signals = 0; round && signals < 4; signals++) mark = scramble(mark * 31 + group[next[signals]]);
            int place = mark & (s->room - 1);
            for (; first[place] >= 0; place = (place + 1) & (s->room - 1)) {
                const int other = first[place];
                int same = round ? group[other] == group[k] : s->all[other].at[0] == s->all[k].at[0];
                for (int signals = 0; round && signals < 4; signals++) same &= group[s->next[4 * other + signals]] == group[next[signals]];
                if (same) break;
            }
            if (first[place] < 0) first[place] = k, finer[k] = count++;
            else finer[k] = finer[first[place]];
        }
        memcpy(group, finer, sizeof(int) * n);
    }
    free(finer), free(first);
    return count;
}

/* Otherwise states count as the same if they say the same in all futures of up to SOON steps, in the long ones, and in
   those that were added because a machine without them was wrong. */
#define TESTS 300
#define TEST 700 /* steps of a test word */
#define ADDED 60 /* futures that can be added */

typedef struct {
    int length;
    uint8_t settings[TEST];
} Word;

typedef struct {
    State state;
    uint64_t soon, later;
    int has_later, also;
} One;

typedef struct {
    const Polymer *p;
    One *all;
    int count, room, length;
    int *with_state, *with_soon;
    State *states;
    const uint8_t *futures;
    Word *added;
    int adds;
} Groups;

static State after(const Polymer *p, const State *state, const uint8_t *settings, int length) {
    State now = *state;
    for (int t = 0; t < length; t++) now = step_if_it_fits(p, &now, settings[t]);
    return now;
}

static int group_of(Groups *g, const State *state) {
    int place = label_of_state(state) & (g->room - 1);
    for (; g->with_state[place] >= 0; place = (place + 1) & (g->room - 1))
        if (!memcmp(&g->states[place], state, sizeof *state)) return g->with_state[place];
    One one = {.state = *state, .soon = hear_soon(g->p, state, SOON)};
    for (int k = 0; k < g->adds; k++) one.soon = scramble(one.soon * 31 + label(after(g->p, state, g->added[k].settings, g->added[k].length).at[0]));
    int *first = &g->with_soon[one.soon & (g->room - 1)], found = -1;
    for (int k = *first; k >= 0 && found < 0; k = g->all[k].also) {
        One *known = &g->all[k];
        if (known->soon != one.soon) continue;
        if (!known->has_later) known->later = hear_later(g->p, &known->state, g->length, g->futures), known->has_later = 1;
        if (!one.has_later) one.later = hear_later(g->p, state, g->length, g->futures), one.has_later = 1;
        if (known->later == one.later) found = k;
    }
    if (found < 0) {
        one.also = *first;
        g->all[found = *first = g->count++] = one;
    }
    g->states[place] = *state;
    return g->with_state[place] = found;
}

/* Returns 1 if no new group came up. met[t] is how many there are within t steps, or -1 if that's not known. */
static int group_states(Groups *g, int most, int *met, int steps, int *next) {
    const State rest = {{0}};
    int from = 0, ends = 0, t = 0;
    g->count = 0;
    memset(g->with_state, -1, sizeof(int) * g->room), memset(g->with_soon, -1, sizeof(int) * g->room);
    for (int i = 0; i <= steps; i++) met[i] = -1;
    group_of(g, &rest);
    met[0] = 1;
    while (t < steps && !ends) {
        const int end = g->count;
        for (int k = from; k < end && g->count <= most; k++)
            for (int signals = 0; signals < 4 && g->count <= most; signals++) {
                const State next_state = step_if_it_fits(g->p, &g->all[k].state, signals & g->p->hears);
                next[4 * k + signals] = group_of(g, &next_state);
            }
        if (g->count > most) break;
        ends = g->count == end;
        from = end;
        met[++t] = g->count;
    }
    for (int i = t; i <= steps && ends; i++) met[i] = g->count;
    return ends;
}

/* A word that drives the polymer in one way for a while, then in another, so that counters go far up and back. */
static void test_word(uint8_t *settings, uint32_t *seed) {
    static const int stays[6] = {1, 2, 4, 12, 45, 160};
    int future = 0, begin = 0, left = 0;
    for (int t = 0; t < TEST; t++, left--) {
        if (!left) {
            *seed ^= *seed << 13, *seed ^= *seed >> 17, *seed ^= *seed << 5;
            future = (*seed >> 8) % LONG_FUTURES, begin = *seed >> 24 & 7, left = stays[*seed % 6];
        }
        settings[t] = driven(future, begin + left);
    }
}

/* If the machine is wrong about this word, two states are in one group that aren't the same. Finds the future that tells
   them apart and adds it. Returns 0 if the machine is right. */
static int learn(Groups *g, const int *next, const uint8_t *settings) {
    static __thread int path[TEST + 1];
    State state = {{0}};
    path[0] = 0;
    for (int t = 0; t < TEST; t++) {
        state = step(g->p, &state, settings[t]);
        if (!fits(&state)) return 0;
        path[t + 1] = next[4 * path[t] + (settings[t] & g->p->hears)];
        if (state.at[0] == g->all[path[t + 1]].state.at[0]) continue;
        for (int i = t; i >= 0; i--) { /* the same rest of the word after the state that stands for the group, and after the one that follows from it */
            const State one = after(g->p, &g->all[path[i]].state, settings + i, t + 1 - i);
            const State other = after(g->p, &g->all[path[i + 1]].state, settings + i + 1, t - i);
            if (one.at[0] == other.at[0] || !fits(&one) || !fits(&other)) continue;
            Word *word = &g->added[g->adds++];
            word->length = t - i;
            memcpy(word->settings, settings + i + 1, t - i);
            return 1;
        }
    }
    return 0;
}

/* Builds the machine again and again until it's right about all test words. Returns how many states it has, or 0 if there
   are too many. `agrees` tells if it ended. */
static int find_groups(Groups *g, int most, int *met, int steps, int *next, uint32_t seed, double *agrees) {
    uint8_t(*words)[TEST] = malloc((size_t)TESTS * TEST);
    for (int k = 0; k < TESTS; k++) test_word(words[k], &seed);
    int states = 0, start = 0;
    *agrees = 0;
    while (g->adds < ADDED && group_states(g, most, met, steps, next)) {
        int wrong = 0;
        for (int tried = 0; tried < TESTS && !wrong; tried++) {
            const int k = (start + tried) % TESTS;
            if ((wrong = learn(g, next, words[k]))) start = k;
        }
        if (wrong) continue;
        states = g->count, *agrees = 1;
        break;
    }
    free(words);
    return states;
}

/* For every polymer:
   states   how many states its machine has. 0 if it's not known to end
   exact    1 if the neurons take finitely many values together, so that nothing was left to tests
   met      how many states come up within 0, 1, 2, ... steps, or -1 once that's not known
   next     for each state and setting: the state that follows. A block of `room` states each
   says     for each state: what the readout says in it
   agrees   1 if the machine is exact, or right about all test words */
void find_all(PACKED, int steps, int most, int room, int far, int length, int *states, int *exact, int *met, int *next, double *says, double *agrees) {
    uint8_t *futures = malloc((size_t)LONG_FUTURES * length);
    for (int i = 0; i < LONG_FUTURES * length; i++) futures[i] = driven(i / length, i % length);
    FOR_EACH(k) {
        const Polymer p = UNPACK(k);
        int *leads = next + (size_t)k * 4 * room, *seen = met + (size_t)k * (steps + 1);
        double *said = says + (size_t)k * room;
        States s;
        exact[k] = every_state(&p, &s, far, seen, steps);
        agrees[k] = exact[k];
        if (exact[k]) {
            int *group = malloc(sizeof(int) * s.count);
            states[k] = split(&s, group);
            for (int state = 0; state < s.count && states[k] <= room; state++) {
                said[group[state]] = (double)s.all[state].at[0];
                for (int signals = 0; signals < 4; signals++) leads[4 * group[state] + signals] = group[s.next[4 * state + signals]];
            }
            free(group);
        } else {
            Groups g = {.p = &p, .room = 1, .length = length, .futures = futures, .all = malloc(sizeof(One) * (most + 8))};
            while (g.room < 12 * most) g.room *= 2;
            g.with_state = malloc(sizeof(int) * g.room), g.with_soon = malloc(sizeof(int) * g.room);
            g.states = malloc(sizeof(State) * g.room), g.added = malloc(sizeof(Word) * ADDED);
            int *wide = calloc((size_t)4 * (most + 8), sizeof(int));
            states[k] = find_groups(&g, most, seen, steps, wide, 88172645u + k, &agrees[k]);
            for (int state = 0; state < states[k]; state++) said[state] = (double)g.all[state].state.at[0];
            memcpy(leads, wide, sizeof(int) * 4 * states[k]);
            free(g.all), free(g.with_state), free(g.with_soon), free(g.states), free(g.added), free(wide);
        }
        forget(&s);
    }
    free(futures);
}

/* How many different values the neurons take together within 0, 1, 2, ... steps, or -1 once there are more than `far`. */
void count_states(PACKED, int steps, int far, int *met) {
    FOR_EACH(k) {
        const Polymer p = UNPACK(k);
        States s;
        every_state(&p, &s, far, met + (size_t)k * (steps + 1), steps);
        forget(&s);
    }
}
