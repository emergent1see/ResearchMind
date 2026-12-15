from app.engine import split_text

def test_chunks_are_created():
    chunks = split_text("A research sentence. " * 100, size=180, overlap=25)
    assert len(chunks) > 1
    assert all(x.strip() for x in chunks)

def test_empty_text():
    assert split_text("  ") == []
