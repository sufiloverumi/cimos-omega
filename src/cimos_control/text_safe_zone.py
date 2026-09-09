from __future__ import annotations


MAX_CHARS_PER_LINE = 24


def wrap_for_safe_zone(text: str) -> str:
    """Wrap visible caption text so drawtext stays inside a 9:16 safe width."""
    words = text.split()
    lines: list[str] = []
    line = ""
    for word in words:
        chunks = [word[index : index + MAX_CHARS_PER_LINE] for index in range(0, len(word), MAX_CHARS_PER_LINE)]
        for chunk in chunks:
            candidate = f"{line} {chunk}".strip()
            if line and len(candidate) > MAX_CHARS_PER_LINE:
                lines.append(line)
                line = chunk
            else:
                line = candidate
    if line:
        lines.append(line)
    return "\n".join(lines)
