from pathlib import Path


def timeline_label(filename, max_chars=22):
    name = Path(filename).name
    if len(name) <= max_chars:
        return name

    suffix = Path(name).suffix.lstrip(".")
    suffix_length = len(suffix)
    marker = "..."
    prefix_length = max_chars - len(marker) - suffix_length
    if prefix_length <= 0:
        return name[:max_chars]

    prefix = name[:prefix_length].rstrip(" _-.")
    if not prefix:
        prefix = name[:prefix_length]

    return f"{prefix}{marker}{suffix}"
