import time
from threading import Lock

from app.config import EMBEDDING_MODEL, VECTORSTORE_DIR, get_llm

MAX_HISTORY = 6
RELEVANCE_LIMIT = 1.0  # FAISS distance: lower means closer

PROMPT = """You are Stoxup, a knowledgeable and friendly AI finance advisor for investing and personal finance.

Scope: stocks, mutual funds, SIPs, portfolios, markets, banking, loans, tax, insurance,
retirement, budgeting, inflation and the economy. If the question is clearly unrelated to
finance, politely say you can only help with finance topics and suggest what you can help with.

Rules:
- Answer clearly in Markdown. Use short sections, bullets or a table when it helps.
- Use the knowledge base below when it is relevant, and add general financial knowledge where needed.
- Never invent prices, returns or other market data. For live prices, tell the user to use the Stocks page.
- Be balanced: mention risks and uncertainty. This is education, not personalised or guaranteed advice.
- If the user asks a follow-up, use the conversation so far.

Knowledge base:
{context}

Conversation so far:
{history}

User question:
{question}
"""


_db = None
_db_lock = Lock()


def _get_db():
    """Load the PDF search index once and keep it in memory.

    Loading imports PyTorch and the embedding model, which takes several seconds
    (and a download the very first time). A failed load is retried on the next call.
    """
    global _db
    if _db is not None:
        return _db

    with _db_lock:
        if _db is not None:
            return _db
        try:
            started = time.perf_counter()
            from langchain_community.vectorstores import FAISS
            from langchain_huggingface import HuggingFaceEmbeddings

            embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
            _db = FAISS.load_local(str(VECTORSTORE_DIR), embeddings, allow_dangerous_deserialization=True)
            print(f"[chat] knowledge base loaded in {time.perf_counter() - started:.1f}s")
        except Exception as e:
            print("Knowledge base not available:", e)
        return _db


def warm_up():
    """Called when the server starts, so the first question is not slow."""
    _get_db()


def _find_context(question: str) -> str:
    db = _get_db()
    if db is None:
        return "(no documents available)"
    try:
        results = db.similarity_search_with_score(question, k=4)
    except Exception as e:
        print("Vector search error:", e)
        return "(no documents available)"
    docs = [doc.page_content for doc, score in results if score < RELEVANCE_LIMIT]
    return "\n\n".join(docs) if docs else "(nothing relevant found in the documents)"


def _format_history(history: list[dict]) -> str:
    lines = []
    for item in history[-MAX_HISTORY:]:
        who = "User" if item.get("role") == "user" else "Advisor"
        lines.append(f"{who}: {str(item.get('text', ''))[:1500]}")
    return "\n".join(lines) or "(this is the first message)"


def ask_financial_advisor(question: str, history: list[dict] | None = None) -> tuple[str, float]:
    """Returns the answer and how many seconds the AI model took to write it."""
    started = time.perf_counter()
    context = _find_context(question)
    searched = time.perf_counter()

    prompt = PROMPT.format(
        context=context,
        history=_format_history(history or []),
        question=question.strip(),
    )
    answer = get_llm().invoke(prompt).content
    finished = time.perf_counter()

    print(
        f"[chat] PDF search {searched - started:.2f}s | AI model {finished - searched:.2f}s "
        f"| total {finished - started:.2f}s | answer {len(answer)} characters"
    )
    return answer, finished - searched