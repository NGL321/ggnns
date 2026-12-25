"""The test for a switch."""


def is_switch(flat, hearing, neuron, push):
    """Whether one sender decides if the neuron can speak at all.

    Only a ReLU can be silenced. With every sender as loud as its `top`, either one sender's
    inhibition is enough to silence the neuron, or the neuron is silent until one sender speaks.
    """
    others = hearing.others(neuron)
    if flat.responses[neuron] != "relu" or len(others) < 2:
        return False

    loudest = [(weight, weight * flat.tops[sender]) for sender, weight in others]
    total = push + sum(signal for weight, signal in loudest if weight > 0)
    if total <= 0:
        return False
    can_silence = any(weight < 0 and total + signal <= 0 for weight, signal in loudest)
    has_to_speak = push < 0 and any(weight > 0 and total - signal <= 0 for weight, signal in loudest)
    return can_silence or has_to_speak
