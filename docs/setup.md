# Setup & Execution Guide (Linux, macOS & Windows)

## 1. Prerequisites
- Python 3.11+ (3.12 recommended)
- Node.js 20+ (22 recommended) & npm
- Optional: OpenAI API key (`OPENAI_API_KEY`). If omitted, the app runs in **Mock Mode** (`AI_MODE=auto` falls back to `mock`).

## 2. Environment Configuration
Copy `.env.example` to `.env` in the project root (or `backend/.env`):
```bash
cp .env.example .env
```
On Windows PowerShell:
```powershell
Copy-Item .env.example .env
```

## 3. Backend Setup & Run
### Linux / macOS:
```bash
cd support-ticket-triage/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Windows (PowerShell):
```powershell
cd support-ticket-triage\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Backend API Docs (Swagger): `http://localhost:8000/docs`

## 4. Frontend Setup & Run
```bash
cd support-ticket-triage/frontend
npm install
npm run dev
```
Open `http://localhost:3000` in your browser.

## 5. Running Tests & Evaluation
```bash
# Run Pytest API & Agent tests (from backend/)
pytest -v

# Run 30-case evaluation benchmark (from backend/)
python -m app.evaluation.run_eval
```
