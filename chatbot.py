import os
import anthropic
from knowledge_base import KNOWLEDGE_BASE

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

ESCALATION_PHRASES = [
    "speak to someone",
    "human agent",
    "real person",
    "manager",
    "not helpful",
    "complaint",
    "legal",
    "lawyer",
    "sue",
    "fraud",
    "urgent",
    "emergency",
]


def retrieve_relevant_knowledge(question: str, top_k: int = 3) -> list[dict]:
    question_words = set(question.lower().split())
    scored = []
    for entry in KNOWLEDGE_BASE:
        entry_text = (entry["topic"] + " " + entry["content"]).lower()
        score = sum(1 for word in question_words if word in entry_text)
        scored.append((score, entry))
    scored.sort(key=lambda x: x[0], reverse=True)
    top_entries = [entry for score, entry in scored[:top_k] if score > 0]
    return top_entries


def should_escalate(question: str) -> bool:
    question_lower = question.lower()
    return any(phrase in question_lower for phrase in ESCALATION_PHRASES)


def build_prompt(question: str, context_entries: list[dict]) -> str:
    if context_entries:
        context_block = "\n\n".join(
            f"[{entry['topic']}]\n{entry['content']}" for entry in context_entries
        )
    else:
        context_block = "No specific policy information found for this query."

    system_prompt = """You are a helpful client support assistant for FinServe, a financial services company.
Your job is to answer client questions accurately and professionally, based only on the information provided below.

Rules:
- Be concise and friendly.
- If the answer is in the provided context, use it directly.
- If the question cannot be answered from the context, say so honestly and suggest the client contact support.
- Never invent interest rates, fees, deadlines, or policy details not present in the context.
- Do not answer questions unrelated to FinServe's services.

FinServe knowledge base context:
---
{context}
---""".format(context=context_block)

    return system_prompt


def get_response(question: str, conversation_history: list[dict]) -> dict:
    if should_escalate(question):
        return {
            "answer": (
                "I understand this may be an urgent or sensitive matter. "
                "I'm flagging your request for a human agent who will follow up with you shortly. "
                "You can also reach our support team directly at support@finserve.com or +48 22 000 1234 "
                "(Mon-Fri, 8:00-18:00)."
            ),
            "escalated": True,
            "sources": [],
        }

    relevant_entries = retrieve_relevant_knowledge(question)
    system_prompt = build_prompt(question, relevant_entries)
    messages = conversation_history + [{"role": "user", "content": question}]

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1000,
        system=system_prompt,
        messages=messages,
    )

    answer = response.content[0].text
    uncertainty_signals = ["contact support", "speak to", "cannot answer", "not able to"]
    escalated = any(signal in answer.lower() for signal in uncertainty_signals)

    return {
        "answer": answer,
        "escalated": escalated,
        "sources": [entry["topic"] for entry in relevant_entries],
    }
