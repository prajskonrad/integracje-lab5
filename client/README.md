# Klient REST (Tkinter)

Najpierw musi działać serwer (patrz `../server/README.md`). Potrzebny też
`tkinter` (na Ubuntu: `sudo apt install python3-tk`).

## Uruchomienie

```bash
cd client
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

W oknie domyślnie wpisane są `http://localhost:8000` i klucz `tajny-klucz-123`.
