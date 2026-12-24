# Terminal 1 (API)
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt pytest
python -m pytest
uvicorn app:app --reload
# Terminal 2 (UI)
cd web && npm install && npm run dev                # http://localhost:5173
