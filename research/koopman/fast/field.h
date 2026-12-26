/* Exact arithmetic modulo a prime. A rank computed this way is right unless a miss of one in two billion happens. */
#define PRIME 2147483647ULL

static uint64_t residue(whole value) {
    whole rest = value % (whole)PRIME;
    return (uint64_t)(rest < 0 ? rest + PRIME : rest);
}

static uint64_t inverse(uint64_t value) {
    uint64_t result = 1;
    for (uint64_t power = PRIME - 2; power; power >>= 1) {
        if (power & 1) result = result * value % PRIME;
        value = value * value % PRIME;
    }
    return result;
}

/* row += factor * other */
static void add_row(uint64_t *row, const uint64_t *other, uint64_t factor, int length) {
    for (int j = 0; j < length; j++) row[j] = (row[j] + factor * other[j]) % PRIME;
}

static void scale_row(uint64_t *row, uint64_t factor, int length) {
    for (int j = 0; j < length; j++) row[j] = row[j] * factor % PRIME;
}

/* Rows and columns that carry the rank of a table, the earliest ones first. The table is used up. */
static int independent(uint64_t *table, int rows, int columns, int *row_of, int *column_of) {
    int rank = 0;
    for (int i = 0; i < rows; i++) {
        uint64_t *row = table + (size_t)i * columns;
        for (int k = 0; k < rank; k++) {
            const uint64_t factor = row[column_of[k]];
            if (factor) add_row(row, table + (size_t)row_of[k] * columns, PRIME - factor, columns);
        }
        int first = 0;
        while (first < columns && !row[first]) first++;
        if (first == columns) continue;
        scale_row(row, inverse(row[first]), columns);
        row_of[rank] = i;
        column_of[rank++] = first;
    }
    return rank;
}

static void swap_rows(uint64_t *matrix, int one, int other, int columns) {
    for (int j = 0; j < columns; j++) {
        const uint64_t kept = matrix[one * columns + j];
        matrix[one * columns + j] = matrix[other * columns + j];
        matrix[other * columns + j] = kept;
    }
}

/* Solves square * x = right for x, which takes the place of `right`. Returns 0 if it can't be solved. */
static int solve(uint64_t *square, uint64_t *right, int size, int columns) {
    for (int c = 0; c < size; c++) {
        int pivot = c;
        while (pivot < size && !square[pivot * size + c]) pivot++;
        if (pivot == size) return 0;
        swap_rows(square, c, pivot, size);
        swap_rows(right, c, pivot, columns);
        const uint64_t factor = inverse(square[c * size + c]);
        scale_row(square + c * size, factor, size);
        scale_row(right + c * columns, factor, columns);
        for (int i = 0; i < size; i++) {
            const uint64_t entry = square[i * size + c];
            if (i == c || !entry) continue;
            add_row(square + i * size, square + c * size, PRIME - entry, size);
            add_row(right + i * columns, right + c * columns, PRIME - entry, columns);
        }
    }
    return 1;
}
