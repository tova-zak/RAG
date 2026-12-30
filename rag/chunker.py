"""Split a Markdown document into one chunk per "## " section."""
import re

FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)


def _split_front_matter(text: str) -> tuple[dict[str, str], str]:
    match = FRONT_MATTER.match(text)
    if not match:
        return {}, text
    fields = {}
    for line in match[1].splitlines():
        key, separator, value = line.partition(":")
        if separator and value.strip() and not line.startswith((" ", "-")):
            fields[key.strip()] = value.strip()
    return fields, text[match.end():]


def split_document(
    source: str, text: str, internal_sections: set[tuple[str, str]]
) -> list[dict]:
    fields, body = _split_front_matter(text)
    # The first part is whatever comes before the first section.
    intro, *sections = re.split(r"^## ", body, flags=re.MULTILINE)
    title = re.search(r"^# (.+)$", intro, flags=re.MULTILINE)
    title = title[1].strip() if title else fields.get("title", source)
    intro = re.sub(r"^# .+$", "", intro, flags=re.MULTILINE).strip()

    if not sections:
        raise ValueError('no "## " sections found')

    chunks = []
    for index, section in enumerate(sections):
        heading, _, content = section.partition("\n")
        heading = heading.strip()
        # Title and intro keep the chunk understandable on its own.
        parts = [f"# {title}", intro, f"## {heading}", content.strip()]
        is_internal = (source, heading) in internal_sections
        chunks.append({
            "id": f"{source}#{index}",
            "text": "\n\n".join(part for part in parts if part),
            "metadata": {
                "source": source,
                "section": heading,
                "topic": fields.get("topic", ""),
                "collected_at": fields.get("collected_at", ""),
                "audience": "internal" if is_internal else "public",
            },
        })
    return chunks
