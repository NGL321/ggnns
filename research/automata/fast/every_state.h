/* All values that the neurons can take together, one step further at a time. */
#pragma once
#include "hashing.h"

typedef struct {
    State *all;
    int *next;  /* for each state and setting: the state that follows */
    int *table; /* finds a state by its label */
    int count, most, room;
} States;

static int number_in(States *s, const State *state) {
    int place = label_of_state(state) & (s->room - 1);
    for (; s->table[place] >= 0; place = (place + 1) & (s->room - 1))
        if (!memcmp(&s->all[s->table[place]], state, sizeof *state)) return s->table[place];
    s->all[s->count] = *state;
    return s->table[place] = s->count++;
}

/* Returns 1 if there are no more than `most` of them. Numbers that outgrow 128 bits don't count as an end. met[t] is how many come up within t steps, or -1 if that's not known. */
static int every_state(const Polymer *p, States *s, int most, int *met, int steps) {
    const State rest = {{0}};
    int from = 0, ends = 0, t = 0, fit = 1;
    s->most = most, s->count = 0, s->room = 1;
    while (s->room < 4 * most) s->room *= 2;
    s->all = malloc(sizeof(State) * (most + 8)), s->next = malloc(sizeof(int) * 4 * (most + 8)), s->table = malloc(sizeof(int) * s->room);
    memset(s->table, -1, sizeof(int) * s->room);
    for (int i = 0; i <= steps; i++) met[i] = -1;
    number_in(s, &rest);
    met[0] = 1;
    while (!ends && fit && s->count <= most) {
        const int end = s->count;
        for (int k = from; k < end && fit && s->count <= most; k++)
            for (int signals = 0; signals < 4 && fit && s->count <= most; signals++) {
                const State after = step(p, &s->all[k], signals & p->hears);
                fit = fits(&after);
                s->next[4 * k + signals] = number_in(s, &after);
            }
        ends = fit && s->count == end;
        from = end;
        if (fit && s->count <= most && ++t <= steps) met[t] = s->count;
    }
    for (int i = t; i <= steps && ends; i++) met[i] = s->count;
    return ends;
}

static void forget(States *s) {
    free(s->all), free(s->next), free(s->table);
}
