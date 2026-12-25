"""Choose between groups that overlap."""


def clear_boundaries(groups):
    """Leave out every group that overlaps another with an equal or smaller boundary.

    In a chain of equal parts, any cut is as good as the next, so no group is left.
    """
    return [
        group
        for group in groups
        if not any(
            other is not group and other.boundary <= group.boundary and group.overlaps(other) for other in groups
        )
    ]
