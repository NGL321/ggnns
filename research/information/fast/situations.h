/* How many situations a polymer has to tell apart. Two histories are one situation if no future of up to `ahead` steps
   makes the readouts differ. */

typedef struct {
    State state;
    uint64_t future; /* equal if all futures sound the same */
    double share;    /* of all histories that lead here */
} Situation;

static uint64_t listen(const Polymer *p, const State *state, int ahead) {
    uint64_t heard = scramble(label(state->at[0]) + ahead);
    for (int signals = 0; ahead && signals < 4; signals++) {
        if (signals & ~p->hears) continue;
        const State next = step(p, state, signals);
        heard = scramble(heard * 31 + listen(p, &next, ahead - 1) + signals);
    }
    return heard;
}

static int by_state(const void *one, const void *other) {
    return memcmp(&((const Situation *)one)->state, &((const Situation *)other)->state, sizeof(State));
}

static int by_future(const void *one, const void *other) {
    const uint64_t a = ((const Situation *)one)->future, b = ((const Situation *)other)->future;
    return a < b ? -1 : a > b;
}

static int merge(Situation *all, int count, int (*order)(const void *, const void *)) {
    int kept = 0;
    qsort(all, count, sizeof(Situation), order);
    for (int i = 0; i < count; i++) {
        if (kept && !order(&all[kept - 1], &all[i])) all[kept - 1].share += all[i].share;
        else all[kept++] = all[i];
    }
    return kept;
}

/* number and bits get one entry for each step, from 0 on. They stay at -1 once there are more than `most`. */
static void count_situations(const Polymer *p, int steps, int ahead, int most, int *number, double *bits) {
    const int settings = 1 << ((p->hears & 1) + (p->hears >> 1));
    Situation *now = calloc(1, sizeof(Situation));
    int count = 1;
    now[0].share = 1;
    for (int t = 0; t <= steps; t++) number[t] = -1, bits[t] = -1;
    number[0] = 1, bits[0] = 0;
    for (int t = 1; t <= steps && count <= most; t++) {
        Situation *next = malloc(sizeof(Situation) * 4 * count);
        int found = 0;
        for (int i = 0; i < count; i++)
            for (int signals = 0; signals < 4; signals++)
                if (!(signals & ~p->hears)) next[found++] = (Situation){step(p, &now[i].state, signals), 0, now[i].share / settings};
        found = merge(next, found, by_state);
        for (int i = 0; i < found; i++) next[i].future = listen(p, &next[i].state, ahead);
        free(now);
        now = next;
        number[t] = count = merge(now, found, by_future);
        bits[t] = 0;
        for (int i = 0; i < count; i++) bits[t] += bits_of(now[i].share);
    }
    free(now);
}
