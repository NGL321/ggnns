"""The polynomial whose roots are the eigenvalues."""


def characteristic(matrix):
    """Coefficients for a matrix of whole numbers, highest power first, without rounding (Faddeev-LeVerrier)."""
    rows = [[round(value) for value in row] for row in matrix.tolist()]
    size = range(len(rows))
    coefficients = [1]
    product = [[0] * len(rows) for _ in size]
    for step in size:
        for place in size:
            product[place][place] += coefficients[-1]
        product = [[sum(row[k] * product[k][j] for k in size if row[k]) for j in size] for row in rows]
        coefficients.append(-sum(product[place][place] for place in size) // (step + 1))
    return tuple(coefficients)
