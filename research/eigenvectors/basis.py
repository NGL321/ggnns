"""All eigenvectors of a matrix side by side."""

import numpy as np


def basis(eigenvectors):
    """(vectors as columns, what each one listens to as rows).

    The rows say how much of each vector there is in a given state.
    """
    vectors = np.array([vector for one in eigenvectors for vector in (one.vector, *one.before)]).T
    return vectors, np.linalg.inv(vectors)
