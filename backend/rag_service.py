import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()

# Embeddings
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Load Vector Database
db = FAISS.load_local(
    "../vectorstore",
    embeddings,
    allow_dangerous_deserialization=True
)

# LLM
llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model_name="llama-3.3-70b-versatile"
)


def ask_financial_advisor(query):

    # Search similar documents
    docs_with_scores = db.similarity_search_with_score(
        query,
        k=3
    )

    # If nothing found, use LLM directly
    if len(docs_with_scores) == 0:

        response = llm.invoke(
            f"""
You are an expert Financial Advisor AI.

Answer the following question clearly and professionally.

Question:
{query}
"""
        )

        return response.content

    # Best similarity score
    best_score = docs_with_scores[0][1]

    print("Best Score:", best_score)

    # Threshold Check
    # If document is not relevant enough,
    # fallback to LLM knowledge
    if best_score > 1.0:

        response = llm.invoke(
            f"""
You are an expert Financial Advisor AI.

Answer the following question using your general financial knowledge.

Question:
{query}
"""
        )

        return response.content

    # Relevant document found
    docs = [doc for doc, score in docs_with_scores]

    context = "\n\n".join(
        [doc.page_content for doc in docs]
    )

    prompt = f"""
You are a Financial Advisor AI.

Answer the user's question using the context below.

Context:
{context}

Question:
{query}

Provide a clear and detailed answer.
"""

    response = llm.invoke(prompt)

    return response.content