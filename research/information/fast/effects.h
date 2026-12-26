/* Interventions: flip a signal long ago, or replace what a wire carries. */

static uint32_t draw(uint32_t *seed) {
    *seed ^= *seed << 13;
    *seed ^= *seed >> 17;
    *seed ^= *seed << 5;
    return *seed;
}

/* difference[signal][back]: how often the readout changes if this one signal is flipped, over random histories. */
static void flip_long_ago(const Polymer *p, int steps, int histories, uint32_t seed, double *difference) {
    State *path = malloc(sizeof(State) * (steps + 1));
    uint8_t *history = malloc(steps);
    memset(difference, 0, sizeof(double) * 2 * steps);
    for (int h = 0; h < histories; h++) {
        path[0] = (State){{0}};
        for (int t = 0; t < steps; t++) {
            history[t] = draw(&seed) >> 7 & 3;
            path[t + 1] = step(p, &path[t], history[t]);
        }
        for (int signal = 0; signal < 2; signal++)
            for (int back = 0; back < steps; back++) {
                int t = steps - 1 - back;
                State other = step(p, &path[t], history[t] ^ (1 << signal));
                for (t++; t < steps && memcmp(&other, &path[t], sizeof other); t++) other = step(p, &other, history[t]);
                difference[signal * steps + back] += t == steps && other.at[0] != path[steps].at[0];
            }
    }
    for (int i = 0; i < 2 * steps; i++) difference[i] /= histories;
    free(path), free(history);
}

typedef struct {
    whole signal, control;
    double share;
} Pair;

static whole passed(const Polymer *p, whole signal, whole control) {
    if (!p->as_weight) return control > 0 || signal < 0 ? 0 : signal;
    const whole heard = signal + CONTROL * control;
    return heard > 0 ? heard : 0;
}

/* Bits that are lost when what one of a switch's two wires carries is replaced with an independent copy.
   carried has the entropy of what comes in, and through what is lost: first the signal, then the control. */
static void strength_of_a_switch(const Polymer *p, int neuron, const State *states, int count, double *carried, double *through) {
    Pair *pairs = malloc(sizeof(Pair) * count * 4);
    int different = 0;
    for (int i = 0; i < count; i++)
        for (int signals = 0; signals < 4; signals++) {
            const int64_t outside[3] = {signals & 1, signals >> 1, 1};
            Pair one = {0, 0, 1.0 / (4.0 * count)};
            for (int j = 0; j < p->neurons + 3; j++) {
                const int64_t weight = p->weights[neuron][j];
                const whole value = j < p->neurons ? states[i].at[j] : outside[j - p->neurons];
                if (weight == CONTROL) one.control += value;
                else one.signal += weight * value;
            }
            int k = 0;
            while (k < different && (pairs[k].signal != one.signal || pairs[k].control != one.control)) k++;
            if (k == different) pairs[different++] = one;
            else pairs[k].share += one.share;
        }
    carried[0] = carried[1] = through[0] = through[1] = 0;
    for (int i = 0; i < different; i++) {
        const whole out = passed(p, pairs[i].signal, pairs[i].control);
        double same_signal = 0, same_control = 0, any_signal = 0, any_control = 0;
        for (int k = 0; k < different; k++) {
            same_signal += pairs[k].share * (pairs[k].signal == pairs[i].signal);
            same_control += pairs[k].share * (pairs[k].control == pairs[i].control);
            any_signal += pairs[k].share * (passed(p, pairs[k].signal, pairs[i].control) == out);
            any_control += pairs[k].share * (passed(p, pairs[i].signal, pairs[k].control) == out);
        }
        carried[0] -= pairs[i].share * log2(same_signal);
        carried[1] -= pairs[i].share * log2(same_control);
        through[0] -= pairs[i].share * log2(any_signal);
        through[1] -= pairs[i].share * log2(any_control);
    }
    free(pairs);
}
