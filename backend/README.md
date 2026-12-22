# Backend

FastAPI + LangGraph. See the [root README](../README.md) for architecture, setup and the API.

```powershell
python -m venv .venv ; .\.venv\Scripts\activate
pip install -r requirements-dev.txt
copy .env.example .env
uvicorn app.main:app --reload
pytest -q
```
