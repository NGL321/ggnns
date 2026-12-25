"""The same weights for every copy of a shape."""


class SharedWeights:
    """Remembers what the first copy was given, and gives the other copies the same."""

    def __init__(self, source):
        self.source = source
        self.given = []
        self.asked = 0

    def start_copy(self):
        """Go back to the first weights."""
        self.asked = 0

    def learned(self, count, **details):
        return self._give(lambda: self.source.learned(count, **details))

    def fixed(self, count, values):
        return self._give(lambda: self.source.fixed(count, values))

    def _give(self, ask_source):
        if self.asked == len(self.given):
            self.given.append(ask_source())
        self.asked += 1
        return self.given[self.asked - 1]
