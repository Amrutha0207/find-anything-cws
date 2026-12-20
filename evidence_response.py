from typing import Any, Dict, List

from fact_lookup import SAMPLE_DOCUMENTS, lookup_fact

UNKNOWN_MESSAGE = "I do not know"


def has_complete_evidence(match: Dict[str, Any]) -> bool:
    """Verify all required evidence fields are present and non-empty."""
    required_fields = ("answer", "source_document", "document_date", "source_link")
    return all(
        isinstance(match.get(field), str) and match[field].strip() != ""
        for field in required_fields
    )


def search_with_evidence(
    query: str,
    documents: List[Dict[str, Any]] = SAMPLE_DOCUMENTS,
    min_score: float = 0.5,
) -> Dict[str, Any]:
    """
    Return a sourced answer with full evidence, or an explicit 'I do not know'
    if unsupported or missing required evidence.
    """
    matches = lookup_fact(query, documents=documents)

    # Filter to matches meeting the relevance threshold and having complete evidence
    valid_matches = [
        m for m in matches
        if m.get("score", 0) >= min_score and has_complete_evidence(m)
    ]

    if not valid_matches:
        return {
            "query": query,
            "status": "unknown",
            "answer": UNKNOWN_MESSAGE,
            "source_document": None,
            "document_date": None,
            "source_link": None,
        }

    best = valid_matches[0]
    return {
        "query": query,
        "status": "supported",
        "answer": best["answer"],
        "source_document": best["source_document"],
        "document_date": best["document_date"],
        "source_link": best["source_link"],
    }


def format_response(result: Dict[str, Any]) -> str:
    """Format the search result for staff-facing display."""
    if result["status"] != "supported":
        return f"Answer: {UNKNOWN_MESSAGE}"

    return (
        f"Answer: {result['answer']}\n"
        f"Source Document: {result['source_document']}\n"
        f"Document Date: {result['document_date']}\n"
        f"Original Link: {result['source_link']}"
    )


if __name__ == "__main__":
    test_cases = [
        ("onboarding training", SAMPLE_DOCUMENTS, "supported"),
        ("core support hours", SAMPLE_DOCUMENTS, "supported"),
        ("work remotely 4 days", SAMPLE_DOCUMENTS, "unknown"),
        ("free lunch on Fridays", SAMPLE_DOCUMENTS, "unknown"),
        (
            "travel allowance",
            [
                {
                    "id": "doc-incomplete",
                    "title": "Incomplete Policy",
                    "approved": True,
                    "date": "",  # Missing date -> must return "I do not know"
                    "url": "https://example.org/docs/incomplete",
                    "facts": ["Travel allowance is reimbursed weekly."],
                }
            ],
            "unknown",
        ),
    ]

    for query, docs, expected_status in test_cases:
        result = search_with_evidence(query, documents=docs)
        output = format_response(result)

        print(f"Query: {query}")
        print(output)
        print("-" * 40)

        assert result["status"] == expected_status, f"Failed status for: {query}"
        if expected_status == "supported":
            assert "Source Document:" in output
            assert "Document Date:" in output
            assert "Original Link:" in output
        else:
            assert output == "Answer: I do not know"

    print("All evidence and unknown-handling checks passed.")
