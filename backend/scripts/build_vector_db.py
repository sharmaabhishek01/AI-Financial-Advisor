"""Run from the backend folder:  python -m scripts.build_vector_db"""
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import DOCUMENTS_DIR, EMBEDDING_MODEL, VECTORSTORE_DIR

docs = []
for pdf in sorted(DOCUMENTS_DIR.glob("*.pdf")):
    print(f"Loading: {pdf.name}")
    docs.extend(PyPDFLoader(str(pdf)).load())

chunks = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100).split_documents(docs)
print(f"Pages: {len(docs)}, chunks: {len(chunks)}")

FAISS.from_documents(chunks, HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)).save_local(str(VECTORSTORE_DIR))
print("Vector DB created successfully")
