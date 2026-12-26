/* A small world with a state of up to two numbers. It hears one push, and shows one reading. */
#pragma once
#include <string.h>

typedef struct {
    double moves[2][2], pushed[2], shown[2];
} World;

static World world_of(const double *numbers) {
    World w;
    memcpy(w.moves, numbers, sizeof w.moves);
    memcpy(w.pushed, numbers + 4, sizeof w.pushed);
    memcpy(w.shown, numbers + 6, sizeof w.shown);
    return w;
}

static double shown(const World *w, const double *state) { return w->shown[0] * state[0] + w->shown[1] * state[1]; }

static void move(const World *w, double *state, double push) {
    const double first = w->moves[0][0] * state[0] + w->moves[0][1] * state[1] + w->pushed[0] * push;
    state[1] = w->moves[1][0] * state[0] + w->moves[1][1] * state[1] + w->pushed[1] * push;
    state[0] = first;
}
