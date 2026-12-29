"""Split text into overlapping chunks without cutting words."""


def split_text(text: str, size: int, overlap: int) -> list[str]:
    if not 0 <= overlap < size // 2:
        raise ValueError("overlap must be at least 0 and less than half of size")

    text = text.strip()
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            # Prefer a paragraph, line or word boundary in the second half.
            for separator in ("\n\n", "\n", " "):
                cut = text.rfind(separator, start + size // 2, end)
                if cut != -1:
                    end = cut
                    break
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start = end - overlap
        # Move forward to the next word start.
        space = text.find(" ", start, end)
        if space != -1:
            start = space + 1
    return chunks
