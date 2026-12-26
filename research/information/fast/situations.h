/* Situations. Two histories are one situation if no future tells them apart: after both, the readouts are the same.
   Every future of up to SOON steps is tried, and long ones that push counters as far as they go. */
#define SOON 5
#define LONG_FUTURES 76
#define LONG 32

typedef struct {
    State state; /* after one of its histories */
    uint64_t soon, later;
    int has_later;
    int also; /* the next situation with the same `soon`, or -1 */
    int next[4]; /* where each setting leads, or -1 if that isn't known yet */
} Situation;

typedef struct {
    Situation *all;
    int count, most;
    int room;        /* a power of two */
    int *with_state; /* situation of each state that was met, by its label */
    State *states;
    int *with_soon; /* the first situation with this `soon` */
    uint8_t futures[LONG_FUTURES][LONG];
} Map;

static uint64_t hear_all(const Polymer *p, const State *state, int ahead) {
    uint64_t heard = scramble(label(state->at[0]) + ahead);
    for (int signals = 0; ahead && signals < 4; signals++) {
        if (signals & ~p->hears) continue;
        const State next = step(p, state, signals);
        heard = scramble(heard * 31 + hear_all(p, &next, ahead - 1) + signals);
    }
    return heard;
}

/* One setting for a while and then another one, again and again. In step with a loop, this drives a counter up or down. */
static void write_long_futures(Map *map) {
    int count = 0;
    for (int half = 0; half <= 3; half++)
        for (int one = 0; one < 4; one++)
            for (int other = one; other < 4; other++)
                for (int late = 0; late < (half ? 2 * half : 1); late++) {
                    if ((one == other) != !half) continue;
                    for (int t = 0; t < LONG; t++) map->futures[count][t] = half && (t + late) / half % 2 ? other : one;
                    count++;
                }
}

static uint64_t hear_long(const Polymer *p, const Map *map, const State *state) {
    uint64_t heard = 7;
    for (int k = 0; k < LONG_FUTURES; k++) {
        State now = *state;
        for (int t = 0; t < LONG; t++) {
            now = step(p, &now, map->futures[k][t] & p->hears);
            heard = scramble(heard ^ label(now.at[0]));
        }
    }
    return heard;
}

static uint64_t label_of_state(const State *state) {
    uint64_t all = 3;
    for (int i = 0; i < NEURONS; i++) all = scramble(all ^ label(state->at[i]));
    return all;
}

static int situation_of(const Polymer *p, Map *map, const State *state) {
    int place = label_of_state(state) & (map->room - 1);
    while (map->with_state[place] >= 0) {
        if (!memcmp(&map->states[place], state, sizeof *state)) return map->with_state[place];
        place = (place + 1) & (map->room - 1);
    }
    Situation one = {.state = *state, .soon = hear_all(p, state, SOON), .next = {-1, -1, -1, -1}};
    int *first = &map->with_soon[one.soon & (map->room - 1)], found = -1;
    for (int k = *first; k >= 0 && found < 0; k = map->all[k].also) {
        Situation *known = &map->all[k];
        if (known->soon != one.soon) continue;
        if (!known->has_later) known->later = hear_long(p, map, &known->state), known->has_later = 1;
        if (!one.has_later) one.later = hear_long(p, map, state), one.has_later = 1;
        if (known->later == one.later) found = k;
    }
    if (found < 0) {
        one.also = *first;
        map->all[found = *first = map->count++] = one;
    }
    map->states[place] = *state;
    map->with_state[place] = found;
    return found;
}

/* Meets all situations that can come up within `steps` steps. Returns the number of steps that were finished,
   and one more than `steps` if nothing new can ever come. early is how many come up in the first half of the steps. */
static int explore(const Polymer *p, Map *map, int steps, int *early) {
    const State rest = {{0}};
    int from = 0, t = 0;
    situation_of(p, map, &rest);
    while (from < map->count) {
        const int end = map->count;
        if (t <= steps / 2) *early = end;
        if (t == steps) return steps;
        for (int k = from; k < end; k++)
            for (int signals = 0; signals < 4; signals++) {
                if (map->count > map->most) return t;
                const State next = step(p, &map->all[k].state, signals);
                map->all[k].next[signals] = signals & ~p->hears ? map->all[k].next[signals & p->hears] : situation_of(p, map, &next);
            }
        from = end;
        t++;
    }
    *early = map->count;
    return steps + 1;
}

/* How many steps two situations stay apart at most if both hear the same from now on. -1 if there's no end to it:
   they come back to where they were, or to a situation that is still unknown.
   after has 0 for a pair that wasn't met, -1 for one on the way, and otherwise the answer. */
static int stay_apart(const Map *map, int one, int other, int *after, int *stack) {
    const int n = map->count;
    int depth = 0;
    stack[depth++] = one * n + other;
    while (depth) {
        const int pair = stack[depth - 1];
        int most = 0, waits = 0;
        after[pair] = -1;
        for (int s = 0; s < 4 && !waits; s++) {
            const int a = map->all[pair / n].next[s], b = map->all[pair % n].next[s];
            if (a < 0 || b < 0) return -1;
            if (a == b) continue;
            const int known = after[a * n + b];
            if (known < 0) return -1;
            if (known > most) most = known;
            if (!known) stack[depth++] = a * n + b, waits = 1;
        }
        if (!waits) after[pair] = most + 1, depth--;
    }
    return after[one * n + other];
}

/* How long one signal can matter: the most steps for which two histories stay apart that differ in one signal. */
static int longest_effect(const Map *map, int early) {
    const size_t pairs = (size_t)map->count * map->count;
    int *after = calloc(pairs, sizeof(int)), *stack = malloc(sizeof(int) * (pairs + 1)), longest = 0;
    for (int k = 0; k < early && longest >= 0; k++)
        for (int signals = 0; signals < 4 && longest >= 0; signals++)
            for (int flip = 1; flip < 3 && longest >= 0; flip++) {
                const int one = map->all[k].next[signals], other = map->all[k].next[signals ^ flip];
                if (one == other) continue;
                int apart = after[one * map->count + other];
                if (!apart) apart = stay_apart(map, one, other, after, stack);
                if (apart < 0 || apart > longest) longest = apart;
            }
    free(after), free(stack);
    return longest;
}

/* The most situations at any of the four steps up to this one. */
static int most_until(const int *number, int step) {
    int most = 0;
    for (int t = step - 3; t <= step; t++) most = number[t] > most ? number[t] : most;
    return most;
}

/* number  how many situations there can be after 0, 1, 2, ... steps
   bits    how many bits it takes to say which one it is
           Both are -1 once more than `most` situations have come up.
   effect  how many steps one signal can matter at most, -1 if there's no limit, and -2 if this wasn't tried */
static void count_situations(const Polymer *p, int steps, int most, int *number, double *bits, int *effect) {
    int room = 1, early = 0;
    while (room < 12 * most) room *= 2;
    Map map = {.most = most, .room = room, .all = malloc(sizeof(Situation) * (most + 8))};
    map.with_state = malloc(sizeof(int) * room), map.with_soon = malloc(sizeof(int) * room);
    map.states = malloc(sizeof(State) * room);
    memset(map.with_state, -1, sizeof(int) * room), memset(map.with_soon, -1, sizeof(int) * room);
    write_long_futures(&map);
    const int finished = explore(p, &map, steps, &early);
    double *share = calloc(map.count, sizeof(double)), *later = malloc(sizeof(double) * map.count);
    share[0] = 1;
    for (int t = 0; t <= steps; t++) {
        number[t] = -1, bits[t] = -1;
        if (t > finished) continue;
        number[t] = 0, bits[t] = 0;
        for (int k = 0; k < map.count; k++) number[t] += share[k] > 0, bits[t] += bits_of(share[k]);
        if (t == finished) continue;
        memset(later, 0, sizeof(double) * map.count);
        for (int k = 0; k < map.count; k++)
            for (int signals = 0; share[k] && signals < 4; signals++) later[map.all[k].next[signals]] += share[k] / 4;
        memcpy(share, later, sizeof(double) * map.count);
    }
    const int stays = finished >= steps && 2 * most_until(number, steps) < 3 * most_until(number, steps / 2);
    *effect = stays && map.count <= 3000 ? longest_effect(&map, early) : -2;
    free(share), free(later);
    free(map.all), free(map.with_state), free(map.with_soon), free(map.states);
}
