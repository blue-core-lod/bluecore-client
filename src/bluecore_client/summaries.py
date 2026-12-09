"""Read display values from Blue Core results and JSON-LD graphs."""

from collections.abc import Mapping


def title_of(item: Mapping[str, object]) -> str | None:
    """Return the first title from a search result, collection result, or graph.

    Read BIBFRAME ``title`` entries through ``mainTitle`` and unwrap JSON-LD
    ``@value`` objects. A graph-level ``mainTitle`` also works. Return ``None``
    when no title is present, and preserve an explicit empty string.
    """
    graphs = _embedded_graphs(item)
    for graph in graphs if graphs is not None else [item]:
        for key in ("title", "mainTitle"):
            title = _text(graph.get(key), "mainTitle", "@value")
            if title is not None:
                return title
    return None


def uri_of(item: Mapping[str, object]) -> str | None:
    """Return a URI or identifier from a search result, collection result, or graph.

    Look for ``uri``, ``@id``, then ``uuid`` on the result itself before
    checking its ``data`` graphs. Return ``None`` if no identifier is present.
    """
    for record in (item, *(_embedded_graphs(item) or [])):
        for key in ("uri", "@id", "uuid"):
            identifier = _text(record.get(key), "@id", "@value", skip_empty=True)
            if identifier is not None:
                return identifier
    return None


def _embedded_graphs(item: Mapping[str, object]) -> list[Mapping[str, object]] | None:
    data = item.get("data")
    if isinstance(data, Mapping):
        return [data]
    if isinstance(data, list):
        return [entry for entry in data if isinstance(entry, Mapping)]
    return None


def _text(value: object, *keys: str, skip_empty: bool = False) -> str | None:
    if isinstance(value, str):
        return value if value or not skip_empty else None
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, Mapping):
        values = [value.get(key) for key in keys]
    elif isinstance(value, list):
        values = value
    else:
        return None
    for entry in values:
        text = _text(entry, *keys, skip_empty=skip_empty)
        if text is not None:
            return text
    return None
