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
    # 1. Supported query includes complete evidence (source, date, link)
    supported = search_with_evidence("onboarding training")
    assert supported["status"] == "supported"
    assert supported["source_document"] == "CWS Staff Onboarding Policy"
    assert supported["document_date"] == "2026-01-15"
    assert supported["source_link"] == "https://example.org/docs/cws-onboarding-policy"
    formatted = format_response(supported)
    assert "Source Document:" in formatted
    assert "Document Date:" in formatted
    assert "Original Link:" in formatted

    # 2. Unapproved-only query returns explicit "I do not know"
    unapproved = search_with_evidence("work remotely 4 days")
    assert unapproved["status"] == "unknown"
    assert unapproved["answer"] == "I do not know"
    assert format_response(unapproved) == "Answer: I do not know"

    # 3. Unsupported query not in any document returns "I do not know"
    unsupported = search_with_evidence("free lunch on Fridays")
    assert unsupported["status"] == "unknown"
    assert unsupported["answer"] == "I do not know"
    assert format_response(unsupported) == "Answer: I do not know"

    # 4. Missing required evidence (empty date or link) returns "I do not know"
    incomplete_docs = [
        {
            "id": "doc-incomplete",
            "title": "Incomplete Policy",
            "approved": True,
            "date": "",  # Missing date
            "url": "https://example.org/docs/incomplete",
            "facts": ["Travel allowance is reimbursed weekly."],
        }
    ]
    missing_evidence = search_with_evidence("travel allowance", documents=incomplete_docs)
    assert missing_evidence["status"] == "unknown"
    assert missing_evidence["answer"] == "I do not know"

    print("All evidence and unknown-handling checks passed.")
