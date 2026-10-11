# AI Resume Analyzer – analiza CV z użyciem AI

Aplikacja webowa, która ocenia CV za pomocą modelu GPT-4 i porównuje je z ogłoszeniem o pracę: pokazuje wynik, mocne i słabe strony, brakujące słowa kluczowe oraz konkretne sugestie poprawek.

## O projekcie

Projekt portfolio, w którym przeszedłem przez pełny proces budowy aplikacji webowej: logowanie, przesyłanie plików, integrację z API OpenAI i dashboard ze statystykami.

**Jak powstał:** aplikację tworzyłem we współpracy z AI (GitHub Copilot, ChatGPT). Ja projektowałem funkcje, przepływ użytkownika i interfejs (UX/UI), testowałem aplikację i debugowałem błędy. Kod źródłowy w większości wygenerowało AI.

## Funkcje

- **Analiza CV:** przesyłanie pliku PDF, DOCX lub TXT (przeciągnij i upuść) albo wklejenie tekstu
- **Porównanie z ogłoszeniem:** dopasowane i brakujące słowa kluczowe, ocena trafności
- **Ocena przez AI:** wynik punktowy, kompletność, czytelność, lista sugestii
- **Konta użytkowników:** rejestracja i logowanie (JWT), logowanie przez Google, GitHub i inne serwisy (OAuth)
- **Bezpieczeństwo:** hashowanie haseł (bcrypt), blokada po 5 nieudanych próbach logowania, szyfrowanie przechowywanych plików CV
- **Dashboard:** historia analiz, wykresy postępów, filtrowanie i sortowanie
- **Interfejs:** tryb jasny i ciemny, wersja mobilna

## Technologie

| Warstwa | Technologie |
| --- | --- |
| Frontend | React, TypeScript, Tailwind CSS, Zustand, Vite |
| Backend | Python, FastAPI, SQLAlchemy |
| Baza danych | SQLite (dev), PostgreSQL |
| AI | OpenAI API (GPT-4) |
| Pliki | PyPDF2, python-docx |

## Uruchomienie

**Backend** (wymaga Pythona 3.10+ i klucza OpenAI API):

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
cp .env.example .env              # uzupełnij OPENAI_API_KEY i SECRET_KEY
python -m uvicorn main:app --reload --port 8000
```

**Frontend** (wymaga Node.js 18+):

```bash
cd frontend
npm install
npm run dev
```

Aplikacja: http://localhost:3001 · Dokumentacja API: http://localhost:8000/api/docs

Pełna dokumentacja techniczna (endpointy API, konfiguracja OAuth, Stripe, bezpieczeństwo): [docs/DOKUMENTACJA_TECHNICZNA.md](docs/DOKUMENTACJA_TECHNICZNA.md)

## Licencja

MIT
