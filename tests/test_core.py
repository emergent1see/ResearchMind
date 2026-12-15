from app.core import ResearchMind


def test_split_text(tmp_path):
    engine = ResearchMind(str(tmp_path / "test.db"))
    text = "word " * 500
    chunks = engine._split_text(text)
    assert len(chunks) > 1
    assert all(chunks)


def test_empty_library_search(tmp_path):
    engine = ResearchMind(str(tmp_path / "test.db"))
    assert engine.search("What is this paper about?") == []


def test_invalid_short_question(tmp_path):
    engine = ResearchMind(str(tmp_path / "test.db"))
    try:
        engine.search("hi")
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError")
