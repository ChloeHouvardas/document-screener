from screener.chunking import chunk_text


def test_chunk_text_is_deterministic():
    text = "Sentence one. " * 200
    first = [chunk.to_dict() for chunk in chunk_text(text, max_chars=300, overlap_chars=50)]
    second = [chunk.to_dict() for chunk in chunk_text(text, max_chars=300, overlap_chars=50)]
    assert first == second


def test_chunk_text_handles_empty_text():
    assert chunk_text("   ") == []
