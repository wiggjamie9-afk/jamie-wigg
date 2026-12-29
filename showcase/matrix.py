"""Compute test coverage from expected identities, independent of pass counts."""
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    missing: tuple
    unexpected: tuple
    repeated: tuple
    failed: tuple

    @property
    def ok(self):
        return not any((self.missing, self.unexpected, self.repeated, self.failed))


def verify(expected, observations):
    """Each expected ID needs exactly one literal True result."""
    ids = list(expected)
    expected = set(ids)
    if not expected or len(ids) != len(expected):
        raise ValueError("Test plan must be non-empty with unique identifiers")
    rows = list(observations)
    counts = Counter(key for key, passed in rows)
    return Finding(
        tuple(sorted(expected - counts.keys())),
        tuple(sorted(counts.keys() - expected)),
        tuple(sorted(key for key, n in counts.items() if n > 1)),
        tuple(sorted(key for key, passed in rows if passed is not True)),
    )


def browser_plan():
    for browser in ("chromium-desktop", "chromium-phone", "firefox-phone", "webkit-phone"):
        for app in range(1, 33):
            yield f"{browser}/{app:02}"
