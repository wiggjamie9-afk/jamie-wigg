"""Measure cancellation during stereo to mono conversion."""
from math import fsum, log10, isfinite, inf


def loss(left, right):
    """Return dB lost on downmix. Undefined for silence, infinite for nulls."""
    pairs = list(zip(left, right, strict=True))
    if not pairs or not all(isfinite(x) for pair in pairs for x in pair):
        raise ValueError("Expected a finite stereo window")
    stereo = fsum((l*l + r*r)/2 for l, r in pairs)
    if stereo == 0:
        raise ValueError("Silent source window")
    mono = fsum(((l+r)/2)**2 for l, r in pairs)
    return 10 * log10(stereo / mono) if mono else inf


def extra(source, processed):
    baseline = loss(*source)
    if not isfinite(baseline):
        raise ValueError("Source cancels completely")
    return max(0.0, loss(*processed) - baseline)
