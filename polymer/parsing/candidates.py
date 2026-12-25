"""The rules that parsing tries."""

from math import isqrt

from ..rules import Axis, copy, each, every, full, pick, ring, slide

STRIDES = range(1, 5)


def candidates(senders, listeners, numbers):
    """Lists of axes that might describe a cable, simplest first.

    senders, listeners   how many neurons are at each end
    numbers              how many different weights the wires use
    """
    if numbers == 1:
        yield from _choices_of_senders(senders, listeners)
    yield from _one_axis(senders, listeners, numbers)
    yield from _several_axes(senders, listeners, numbers)


def _choices_of_senders(senders, listeners):
    """Cables that only copy: everything in order, or evenly spaced picks along one axis."""
    if senders == listeners:
        yield [Axis(senders, listeners, copy)]
    for before in _divisors(listeners):
        if senders % before:
            continue
        for after in _divisors(listeners // before):
            if senders // before % after:
                continue
            for stride in STRIDES:
                for start in range(-2, 4):
                    outer = [Axis(before, before, copy)] if before > 1 else []
                    inner = [Axis(after, after, copy)] if after > 1 else []
                    chosen = Axis(senders // before // after, listeners // before // after, pick(stride, start))
                    yield [*outer, chosen, *inner]


def _one_axis(senders, listeners, numbers):
    one_to_one = [copy, each] if senders == listeners else []
    rings = [ring(numbers)] if senders == listeners and 1 < numbers <= senders else []
    slides = _slides(senders, listeners, widest=min(senders, numbers))
    for rule in [*one_to_one, full, every, *rings, *slides]:
        yield [Axis(senders, listeners, rule)]


def _several_axes(senders, listeners, numbers):
    """A first axis for channels or copies, then one or two axes for places."""
    for outer_senders in _divisors(senders):
        for outer_listeners in _divisors(listeners):
            inner_senders, inner_listeners = senders // outer_senders, listeners // outer_listeners
            for rule in (each, copy, full, every):
                if rule in (each, copy) and outer_senders != outer_listeners:
                    continue
                if outer_senders == outer_listeners == 1 and rule != full:
                    continue
                outer = Axis(outer_senders, outer_listeners, rule)
                left, remainder = divmod(numbers, outer.number_count())
                if remainder:
                    continue
                is_copies = rule in (each, copy) and outer_senders > 1
                if is_copies and inner_senders * inner_listeners == left:
                    yield [outer, Axis(inner_senders, inner_listeners, full)]
                for axes in _places(inner_senders, inner_listeners, left):
                    yield [outer, *axes]


def _places(senders, listeners, numbers):
    """One axis, or two equal ones for a square image."""
    for rule in _place_rules(senders, listeners, widest=min(senders, numbers)):
        if rule.number_count(senders, listeners) == numbers:
            yield [Axis(senders, listeners, rule)]

    side_in, side_out, width = isqrt(senders), isqrt(listeners), isqrt(numbers)
    if senders > 1 and (side_in**2, side_out**2, width**2) == (senders, listeners, numbers):
        for rule in _place_rules(side_in, side_out, widest=width):
            if rule.number_count(side_in, side_out) == width:
                yield [Axis(side_in, side_out, rule)] * 2


def _place_rules(senders, listeners, widest):
    if senders == listeners:
        yield copy
        yield from (ring(width) for width in range(2, widest + 1))
    yield every
    yield from _slides(senders, listeners, widest)


def _slides(senders, listeners, widest):
    """Every sliding window that fits.

    Windows that don't overlap are skipped: those are copies of a small full cable.
    """
    for width in range(1, widest + 1):
        for stride in STRIDES:
            for pad in range(width // 2 + 1):
                rule = slide(width, stride, pad)
                fits = rule.listeners_for(senders) == listeners
                if fits and not stride == width > 1:
                    yield rule


def _divisors(number):
    return [divisor for divisor in range(1, number + 1) if number % divisor == 0]
