from app.core import ResearchMind

def test_retrieval_and_page_citation():
    r = ResearchMind()
    r.add_text("paper.pdf", 4, "Retrieval augmented generation uses retrieved documents to ground language model answers.")
    r.add_text("other.pdf", 1, "Photosynthesis converts sunlight into chemical energy.")
    hit = r.search("retrieval augmented generation")[0]
    assert hit["document"] == "paper.pdf" and hit["page"] == 4

def test_empty_index_abstains():
    assert not ResearchMind().answer("What is this?")["citations"]
