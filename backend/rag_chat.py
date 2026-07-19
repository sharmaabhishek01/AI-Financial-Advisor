import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# Load Environment Variables
load_dotenv()

# Load Embedding Model
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Load Vector Database
db = FAISS.load_local(
    "../vectorstore",
    embeddings,
    allow_dangerous_deserialization=True
)

# Load Groq LLM
llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model_name="openai/gpt-oss-20b"
)

print("AI Financial Advisor Ready!")

while True:

    query = input("\nYou: ")

    if query.lower() == "exit":
        break

    # Retrieve Top Chunks
    docs = db.similarity_search(query, k=3)

    context = "\n\n".join(
        [doc.page_content for doc in docs]
    )

    prompt = f"""
You are an AI Financial Advisor.

Use ONLY the provided context.

If the answer is not available in the context,
reply:

'I could not find this information in the uploaded financial documents.'

Context:
{context}

Question:
{query}
"""

    response = llm.invoke(prompt)

    print("\nAI:")
    print(response.content)