"""New weights for every cable."""


class FreshWeights:
    """Gives each cable weight IDs that nothing else uses."""

    def __init__(self, blueprint):
        self.blueprint = blueprint

    def learned(self, count, **details):
        return self.blueprint.add_weights(count, **details)

    def fixed(self, count, values):
        return self.blueprint.add_weights(count, values=values, fixed=True)
