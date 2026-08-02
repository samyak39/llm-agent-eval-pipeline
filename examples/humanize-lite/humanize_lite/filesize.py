"""Human-readable file sizes — a small, self-contained reimplementation of the
kind of utility found in the popular `humanize` library (MIT). Used here only as
a realistic target for the evaluation pipeline."""

SUFFIXES = ["B", "kB", "MB", "GB", "TB", "PB"]


def naturalsize(value):
    """Convert a byte count into a human-readable string.

    >>> naturalsize(1000)
    '1.0 kB'
    >>> naturalsize(1500000)
    '1.5 MB'
    """
    bytes_ = float(value)
    # BUG: negative sizes are not handled — a negative value falls through the
    # loop and is returned with the wrong (or no) suffix. Real humanize handles
    # the sign explicitly. This is the issue the agent must fix.
    for i, suffix in enumerate(SUFFIXES):
        unit = 1000 ** (i + 1)
        if bytes_ < unit:
            return f"{bytes_ / (1000 ** i):.1f} {suffix}"
    return f"{bytes_ / (1000 ** (len(SUFFIXES) - 1)):.1f} {SUFFIXES[-1]}"
