# Stoxup | AI Finance Advisor

Stoxup is a full-stack web app that helps people understand investing. It combines live market data,
machine learning and a large language model (LLM) in one place: a market dashboard, a finance chat
assistant, a stock analyzer, a portfolio reviewer and a news summarizer.

> **Disclaimer:** Stoxup is a learning project. The predictions and AI answers are estimates for
> education only and are **not financial advice**.

---

## Features

| Page | What it does |
| --- | --- |
| **Register / Login** | Account sign-up and login. Passwords are hashed (PBKDF2). Login returns a token that is valid for 24 hours. |
| **Dashboard** | Live market cards for Nifty 50, Sensex, S&P 500, Nasdaq, Gold and USD/INR, plus shortcuts to the other pages. Data is cached for 2 minutes. |
| **Chat** | A finance assistant. Answers come from your own PDFs (stored in a search index) plus an LLM, and it remembers the last few messages so follow-up questions work. Questions like "price of Apple" are answered with live market data. |
| **Stocks** | Enter a symbol or a company name (for example `INFY.NS` or `Apple`). Shows the latest price, sector, PE ratio, market cap and a **next-day price estimate** with a BUY / HOLD / SELL signal. A button creates a written AI report. |
| **Portfolio** | Enter your holdings and amounts. Shows the allocation by stock and sector and an AI review of risk and diversification. |
| **News** | Fetches the latest finance headlines and writes an AI summary with links to the sources. |

### How the stock estimate works

The model is a small XGBoost regressor trained on three years of daily prices from Yahoo Finance.
It learns the next day's **return** from simple signals (recent returns, moving averages, volatility,
volume). The signal is BUY above +0.5%, SELL below -0.5% and HOLD in between. The "Typical Model
Error" shown is measured on data the model had not seen. It is a statistical estimate, not a forecast
you should trade on.

---

## Tech stack

- **Frontend:** React 19, Vite, React Router, Axios, React Markdown
- **Backend:** Python, FastAPI, SQLAlchemy, PostgreSQL
- **AI and data:** Groq LLM (via LangChain), FAISS vector search with Hugging Face embeddings
  (`all-MiniLM-L6-v2`), XGBoost and scikit-learn, yfinance, NewsAPI

---

## Project structure

```
finance-ai-advisor/
├── .env.example            Names of the settings the backend needs
├── .gitignore
├── README.md
├── backend/
│   ├── app/
│   │   ├── main.py         FastAPI app (start here)
│   │   ├── config.py       Reads settings and the LLM client
│   │   ├── database.py     Database connection
│   │   ├── models.py       User table
│   │   ├── schemas.py      Request validation
│   │   ├── security.py     Password hashing and login tokens
│   │   ├── routers/
│   │   │   ├── auth.py     /register and /login
│   │   │   └── advisor.py  chat, stocks, portfolio, news, markets
│   │   └── services/       The actual work
│   │       ├── rag_service.py         Chat with PDF search + LLM
│   │       ├── price_service.py       "Price of X" answers
│   │       ├── ticker_service.py      Company name -> ticker symbol
│   │       ├── stock_service.py       Stock details and AI report
│   │       ├── prediction_service.py  Next-day estimate (XGBoost)
│   │       ├── portfolio_service.py   Portfolio analysis and review
│   │       ├── news_service.py        News fetch and summary
│   │       └── market_service.py      Dashboard market cards
│   ├── scripts/
│   │   ├── create_tables.py     Creates the database tables
│   │   └── build_vector_db.py   Rebuilds the search index from the PDFs
│   ├── documents/          PDFs the chat learns from
│   ├── vectorstore/        Search index built from the PDFs
│   ├── main.py             Small shortcut so "uvicorn main:app" also works
│   └── requirements.txt
└── frontend/
    ├── .env.example        VITE_API_URL
    ├── index.html
    ├── public/             Logo, icon and images
    └── src/
        ├── main.jsx        Entry point, API address, login token handling
        ├── App.jsx         Routes
        ├── App.css         Colour theme (change the palette here)
        ├── components/     Navbar, ProtectedRoute, SketchIcon
        └── pages/          Dashboard, Chat, Stock, Portfolio, News, Login, Register
```

---

## Run it on your computer

You need **Python 3.10+**, **Node.js 18+** and a **PostgreSQL** database.

### 1. Settings

Copy `.env.example` to `.env` in the project root and fill it in. The file lists what each value is for.
You need free keys from [Groq](https://console.groq.com) and [NewsAPI](https://newsapi.org).

### 2. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate            # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python -m scripts.create_tables
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000 and its interactive docs are at http://127.0.0.1:8000/docs.
The first chat question downloads a small embedding model (about 90 MB), so it can be slow once.

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173, create an account and log in.

### Changing the chat's knowledge

Put PDF files in `backend/documents/`, then rebuild the index:

```bash
cd backend
python -m scripts.build_vector_db
```

---

## API

All routes except `/register` and `/login` need the header `Authorization: Bearer <token>`.

| Method | Route | Purpose |
| --- | --- | --- |
| POST | `/register` | Create an account |
| POST | `/login` | Returns an access token |
| POST | `/chat` | Ask the advisor (`question`, optional `history`) |
| GET | `/stock/{symbol}` | Stock details and next-day estimate |
| GET | `/stock-analysis/{symbol}` | AI-written stock report |
| POST | `/portfolio-analysis` | Analyze holdings (`{"holdings": {"AAPL": 5000}}`) |
| GET | `/financial-news` | AI news summary with sources |
| GET | `/market-overview` | Dashboard market cards |

---

## Deploying to a server

The backend and the frontend are deployed separately.

### Backend (FastAPI)

1. Make a PostgreSQL database and set these **environment variables** on the host
   (names are in `.env.example`): `DATABASE_URL`, `SECRET_KEY`, `GROQ_API_KEY`, `NEWS_API_KEY`
   and `CORS_ORIGINS` (the address of your website, for example `https://app.yourdomain.com`).
2. Install with `pip install -r backend/requirements.txt` (Python 3.10+).
3. Create the tables once: `python -m scripts.create_tables` (run from `backend/`).
4. Start it from the `backend/` folder:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
5. The `backend/vectorstore/` folder must be uploaded with the code. If you leave it out, the chat still
   works but answers only from the LLM.

The AI libraries need roughly 1 to 2 GB of memory, so choose a plan with at least 2 GB of RAM.
Use one worker process.

### Frontend (React)

1. Build with your backend address:
   ```bash
   cd frontend
   npm ci
   VITE_API_URL=https://api.yourdomain.com npm run build
   ```
   On Windows PowerShell: `$env:VITE_API_URL="https://api.yourdomain.com"; npm run build`
2. Upload the `frontend/dist/` folder to any static host.
3. Because the site has several pages, the host must send every unknown address to `index.html`.
   For nginx:
   ```nginx
   location / {
       try_files $uri /index.html;
   }
   ```
   Netlify, Vercel and similar services have a "single page app" or rewrite setting for the same purpose.

Use HTTPS for both sites. The login token is kept in the browser, so it should not travel over plain HTTP.

---

## Troubleshooting

| Problem | What to check |
| --- | --- |
| `Missing DATABASE_URL` or `Missing SECRET_KEY` when starting | The `.env` file is missing or in the wrong place. |
| Pages show "Please log in again" | The login expired (24 hours). Log in again. |
| Chat says it can't reach the server | The backend isn't running, or `VITE_API_URL` / `CORS_ORIGINS` don't match. |
| News page shows an error | `NEWS_API_KEY` is missing or invalid. |
| "The AI service is unavailable" | `GROQ_API_KEY` is missing, invalid or out of quota. |
| A stock can't be found | Use the Yahoo Finance symbol, for example `TCS.NS` for NSE or `RELIANCE.BO` for BSE. |

---

## Known limits

- The next-day estimate is a simple model and is often wrong. Do not trade on it.
- Market data comes from Yahoo Finance through `yfinance`, so it can be delayed or briefly unavailable.
- There is no password reset yet. The "Forgot password" link only shows a note.
- The login token is stored in the browser's local storage and lasts 24 hours.
