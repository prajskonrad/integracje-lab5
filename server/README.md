# ERP Orders API (serwer)

## Uruchomienie

```bash
cd server
docker compose up -d  # baza danych
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Serwer działa na http://localhost:8000, dokumentacja na http://localhost:8000/docs

Klucz do nagłówka `X-API-KEY`: `tajny_klucz`
