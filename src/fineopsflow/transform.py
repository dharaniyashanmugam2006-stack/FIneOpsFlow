"""Pure transformation functions used by the confirmed mappings.

Design rules:
  * No function reads or writes files.
  * No function invents or defaults missing data - it raises instead.
  * Numeric values (costs, quantities) are handled as *text*, never as floats,
    so the stored 4-decimal precision is preserved exactly.
"""

from __future__ import annotations

import json
from typing import Callable


def identity(value: str) -> str:
    """Return the source value unchanged.

    Used for every confirmed mapping whose only requirement is a column rename.
    The value is deliberately NOT cast, trimmed or reformatted.
    """
    return value


def parse_tag_string(value: str) -> dict[str, str]:
    """Parse the dataset's ``"k=v;k=v;..."`` tag string into a dict.

    Surrounding whitespace is trimmed from each segment, key and value. Empty
    segments are skipped, so a trailing ``';'`` or a middle ``';;'`` is
    tolerated.

    Raises ``ValueError`` on malformed input instead of guessing, so a silent
    data corruption can never reach the output.

    Example
    -------
    >>> parse_tag_string("team=Mobile;bu=Finance")
    {'team': 'Mobile', 'bu': 'Finance'}
    >>> parse_tag_string("a=1;;b=2;")
    {'a': '1', 'b': '2'}
    """
    if value is None:
        raise ValueError("tag value is None")

    value = value.strip()
    if not value:
        raise ValueError("tag value is empty")

    tags: dict[str, str] = {}
    for raw_segment in value.split(";"):
        segment = raw_segment.strip()
        if not segment:
            # Skip empty segments: trailing ';' or ';;' in the middle.
            continue
        if "=" not in segment:
            raise ValueError(f"malformed tag segment (no '='): {segment!r}")
        key, tag_value = segment.split("=", 1)
        key = key.strip()
        tag_value = tag_value.strip()
        if not key:
            raise ValueError(f"malformed tag segment (empty key): {segment!r}")
        if key in tags:
            raise ValueError(f"duplicate tag key: {key!r}")
        tags[key] = tag_value

    if not tags:
        raise ValueError(f"no tags parsed from {value!r}")
    return tags


def tags_to_json(value: str) -> str:
    """Convert the tag string into a compact, deterministic JSON object.

    Keys are sorted so repeated runs produce byte-identical output. Surrounding
    whitespace is trimmed from tag keys and values before they are preserved in
    the JSON output.
    """
    parsed = parse_tag_string(value)
    return json.dumps(parsed, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


# Registry referenced by mappings.Mapping.transform
TRANSFORMS: dict[str, Callable[[str], str]] = {
    "identity": identity,
    "tags_to_json": tags_to_json,
}


def apply_transform(name: str, value: str) -> str:
    """Apply a named transform, failing loudly on unknown names or bad data."""
    try:
        func = TRANSFORMS[name]
    except KeyError as exc:  # pragma: no cover - defensive
        raise KeyError(f"unknown transform {name!r}") from exc
    return func(value)
