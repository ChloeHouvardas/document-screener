from __future__ import annotations

from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class Chunk:
    chunk_index: int
    char_start: int
    char_end: int
    text: str

    @property
    def chunk_char_count(self) -> int:
        return len(self.text)

    def to_dict(self) -> dict:
        data = asdict(self)
        data["chunk_char_count"] = self.chunk_char_count
        return data


def chunk_text(text: str, max_chars: int = 3500, overlap_chars: int = 300) -> list[Chunk]:
    normalized = "\n".join(line.rstrip() for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")).strip()
    if not normalized:
        return []
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")
    if overlap_chars < 0:
        raise ValueError("overlap_chars cannot be negative")
    if overlap_chars >= max_chars:
        raise ValueError("overlap_chars must be smaller than max_chars")

    chunks: list[Chunk] = []
    start = 0
    index = 0
    text_len = len(normalized)
    while start < text_len:
        hard_end = min(start + max_chars, text_len)
        end = _prefer_boundary(normalized, start, hard_end, max_chars)
        chunk = normalized[start:end].strip()
        if chunk:
            chunks.append(Chunk(index, start, end, chunk))
            index += 1
        if end >= text_len:
            break
        start = max(0, end - overlap_chars)
        if start >= end:
            start = end
    return chunks


def _prefer_boundary(text: str, start: int, hard_end: int, max_chars: int) -> int:
    if hard_end >= len(text):
        return hard_end
    search_start = start + int(max_chars * 0.65)
    if search_start >= hard_end:
        return hard_end
    candidates = [
        text.rfind("\n\n", search_start, hard_end),
        text.rfind(". ", search_start, hard_end),
        text.rfind("\n", search_start, hard_end),
        text.rfind(" ", search_start, hard_end),
    ]
    best = max(candidates)
    return best + 1 if best > search_start else hard_end
