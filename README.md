# AI Financial Advisor

Chat assistant (RAG), stock prediction, portfolio review and financial news.

## Structure

    backend/
      app/          config, database, models, schemas, security
        routers/    API endpoints
        services/   chat, stocks, news, portfolio
      scripts/      create_tables, build_vector_db
      documents/    PDFs used by the chat
    frontend/src/   components and pages (React + Vite)
    vectorstore/    search index built from the PDFs

## Settings

Copy the names from `.env.example` into `.env` (or `.env.local`) in the project root.

## Run the backend

    cd backend
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python -m scripts.create_tables
    uvicorn app.main:app --reload

To rebuild the search index after changing the PDFs: `python -m scripts.build_vector_db`

## Run the frontend

    cd frontend
    npm install
    npm run dev
