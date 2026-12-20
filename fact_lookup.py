import re
from typing import Any, Dict, List

# Replace these placeholders with your actual approved sample inventory from Task 3.
# Only documents with approved=True will ever be searched.
SAMPLE_DOCUMENTS: List[Dict[str, Any]] = [
    {
        "id": "doc-001",
        "title": "CWS Staff Onboarding Policy",
        "approved": True,
        "date": "2026-01-15",
        "url": "https://example.org/docs/cws-onboarding-policy",
        "facts": [
            "New staff must complete onboarding training within 14 days of their start date.",
            "All staff accounts require two-factor authentication (2FA).",
        ],
    },
    {
        "id": "doc-002",
        "title": "Office Hours & Support Schedule",
        "approved": True,
        "date": "2026-03-01",
        "url": "https://example.org/docs/office-hours",
        "facts": [
            "Core support hours are Monday to Friday, 9:00 AM to 5:00 PM.",
            "IT helpdesk requests are answered within 1 business day.",
        ],
    },
    {
        "id": "doc-003",
        "title": "Draft Remote Work Memo (Unapproved)",
        "approved": False,  # Excluded from search
        "date": "2026-04-10",
        "url": "https://example.org/docs/draft-remote-work",
        "facts": [
            "Staff may work remotely up to 4 days per week.",
        ],
    },
]


def _tokenize(text: str) -> set[str]:
    """Lowercase alphanumeric tokens for simple keyword matching."""
    stop_words = {"the", "a", "an", "is", "are", "to", "of", "for", "in", "on", "and", "or", "what", "when", "how"}
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {w for w in words if w not in stop_words}


def get_approved_documents(documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return only documents explicitly marked as approved."""
    return [doc for doc in documents if doc.get("approved") is True]


def lookup_fact(
    query: str,
    documents: List[Dict[str, Any]] = SAMPLE_DOCUMENTS,
) -> List[Dict[str, Any]]:
    """
    Search approved documents for facts matching the query.
    Returns matched fact records ordered by token overlap score.
    Never searches unapproved documents.
    """
    query_tokens = _tokenize(query)
    if not query_tokens:
        return []

    approved_docs = get_approved_documents(documents)
    matches: List[Dict[str, Any]] = []

    for doc in approved_docs:
        for fact in doc.get("facts", []):
            fact_tokens = _tokenize(fact)
            overlap = query_tokens.intersection(fact_tokens)
            if overlap:
                score = len(overlap) / len(query_tokens)
                matches.append(
                    {
                        "answer": fact,
                        "source_document": doc.get("title"),
                        "document_date": doc.get("date"),
                        "source_link": doc.get("url"),
                        "score": round(score, 2),
                    }
                )

    matches.sort(key=lambda item: item["score"], reverse=True)
    return matches


if __name__ == "__main__":
    test_query = "onboarding training"
    print(f"Query: {test_query}")
    print(lookup_fact(test_query))
