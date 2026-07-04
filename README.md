# DataNova — AI Data Analyst

DataNova is a beginner-friendly but production-style AI data analyst web app.
Upload a CSV, preview it, ask questions in natural language, and get
pandas-powered analysis, insights, and Plotly charts back in a chat UI.

## Stack

- **Backend:** FastAPI, Pandas, Plotly, OpenAI (single-agent architecture)
- **Frontend:** React + Vite, Tailwind CSS, Plotly.js
- **AI:** OpenAI API (model configurable, defaults to `gpt-5-mini`)

## Project Structure

```
datanova/
├── backend/
│   ├── app/
│   │   ├── agents/          # Single AI analyst agent
│   │   ├── routes/          # FastAPI routers (upload, analyze, health)
│   │   ├── services/        # Pandas + dataset storage helpers
│   │   ├── config.py
│   │   └── main.py
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── components/      # Upload, Chat, Preview, Chart
    │   ├── api.js
    │   ├── App.jsx
    │   ├── main.jsx
    │   └── index.css
    ├── index.html
    ├── package.json
    ├── tailwind.config.js
    ├── postcss.config.js
    └── vite.config.js
```

## Quick Start

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env         # then edit .env and add your OPENAI_API_KEY
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

App: http://localhost:5173

## API

- `GET  /health` — service health check
- `POST /upload` — multipart CSV upload, returns `dataset_id` + preview
- `POST /analyze` — `{ dataset_id, question }`, returns `{ answer, insights, chart, table }`

## Notes

- Single-agent architecture: one `AnalystAgent` decides the pandas plan,
  executes it safely, and asks the LLM to summarize results.
- Uploads are stored locally in `backend/app/uploads/`.
- Generated code from the LLM runs in a restricted namespace — review
  `services/executor.py` before exposing to untrusted users.
