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
    # 1. Only approved documents are selected
    approved = get_approved_documents(SAMPLE_DOCUMENTS)
    assert len(approved) > 0, "Expected at least one approved document."
    assert all(doc.get("approved") is True for doc in approved), "Unapproved doc leaked!"

    # 2. Supported query returns a fact from an approved source
    supported = lookup_fact("onboarding training")
    assert len(supported) > 0, "Expected a match from approved doc-001."
    assert supported[0]["source_document"] == "CWS Staff Onboarding Policy"

    # 3. Unapproved document (doc-003) is never returned
    blocked = lookup_fact("work remotely 4 days")
    assert blocked == [], "Unapproved document content should never be returned."

    # 4. Mixed custom sources still block unapproved docs even on exact keyword matches
    mixed_docs = [
        {
            "id": "approved-1",
            "title": "Approved Policy",
            "approved": True,
            "date": "2026-01-01",
            "url": "https://example.org/approved",
            "facts": ["Office opens at 9 AM."],
        },
        {
            "id": "unapproved-1",
            "title": "Unapproved Draft",
            "approved": False,
            "date": "2026-01-02",
            "url": "https://example.org/draft",
            "facts": ["Secret bonus policy is doubled."],
        },
    ]
    assert lookup_fact("office opens", documents=mixed_docs)[0]["source_document"] == "Approved Policy"
    assert lookup_fact("secret bonus policy", documents=mixed_docs) == []

    print("All approved-source checks passed.")
