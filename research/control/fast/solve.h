/* Small systems of linear equations. */
#pragma once
#include <math.h>
#include <string.h>

#define LARGEST_SYSTEM 64

static double dot(const double *a, const double *b, int n) {
    double sum = 0;
#pragma omp simd reduction(+ : sum)
    for (int i = 0; i < n; i++) sum += a[i] * b[i];
    return sum;
}

/* Solves (squares + careful * its diagonal) x = right, for a symmetric matrix. Gives 0 if that's impossible. */
static int solve_damped(const double *squares, const double *right, double careful, int n, double *x) {
    double lower[LARGEST_SYSTEM * LARGEST_SYSTEM] = {0};
    for (int i = 0; i < n; i++) {
        for (int j = 0; j <= i; j++) {
            double left = squares[i * n + j] + (i == j) * (careful * squares[i * n + i] + 1e-14);
            for (int k = 0; k < j; k++) left -= lower[i * n + k] * lower[j * n + k];
            if (i == j) {
                if (!(left > 0)) return 0;
                lower[i * n + i] = sqrt(left);
            } else lower[i * n + j] = left / lower[j * n + j];
        }
        x[i] = right[i];
        for (int k = 0; k < i; k++) x[i] -= lower[i * n + k] * x[k];
        x[i] /= lower[i * n + i];
    }
    for (int i = n - 1; i >= 0; i--) {
        for (int k = i + 1; k < n; k++) x[i] -= lower[k * n + i] * x[k];
        x[i] /= lower[i * n + i];
    }
    return 1;
}
