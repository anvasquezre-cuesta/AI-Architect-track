"""Unit tests for the services layer. All green locally."""

from unittest.mock import MagicMock, patch

from app import services


def test_extract_names_returns_people():
    """NER should return person names."""
    ent1 = MagicMock(text="John Smith", label_="PERSON")
    ent2 = MagicMock(text="Acme Corp", label_="ORG")
    ent3 = MagicMock(text="Maria Garcia", label_="PERSON")
    doc = MagicMock(ents=[ent1, ent2, ent3])

    with patch.object(services, "nlp", MagicMock(return_value=doc)):
        result = services.extract_names("some text")

    assert "John Smith" in result
    assert "Maria Garcia" in result


def test_fuzzy_matching_finds_matches():
    """Obvious matches should be returned."""
    matches = services.fuzzy_match(
        ["John Smith"], [{"first_name": "John", "last_name": "Smith"}]
    )
    assert len(matches) > 0


def test_chunking_preserves_text():
    """No characters should be lost when chunking."""
    text = "the quick brown fox jumps over the lazy dog"
    chunks = services.chunk_text(text, size=10)
    assert "".join(chunks) == text
