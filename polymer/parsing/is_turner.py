"""The test for a turner."""


def is_turner(hearing, neuron):
    """Whether the neuron and a partner push each other around in a circle.

    The two must affect each other with opposite signs, and strongly enough that their
    2 x 2 matrix has complex eigenvalues. That is what makes a signal go around
    instead of settling.
    """
    for partner, weight in hearing.others(neuron):
        back = hearing.between(neuron, partner)
        difference = hearing.between(neuron, neuron) - hearing.between(partner, partner)
        there = hearing.between(partner, neuron)
        if weight * back < 0 and difference**2 + 4 * there * back < 0:
            return True
    return False
