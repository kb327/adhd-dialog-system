# ADHD Dialog System

Projekt systemu dialogowego wspierającego organizację zadań oraz utrzymanie koncentracji u osób z ADHD.

## Opis projektu

System umożliwia prowadzenie rozmowy z użytkownikiem, zarządzanie zadaniami, uruchamianie trybu skupienia oraz tworzenie przypomnień. Aplikacja została zaprojektowana z myślą o osobach mających trudności z organizacją czasu, planowaniem działań oraz utrzymaniem uwagi.

Projekt składa się z kilku współpracujących modułów odpowiedzialnych za interfejs użytkownika, logikę biznesową, zarządzanie dialogiem oraz obsługę modeli AI.

## Technologie

* Frontend: Vue 3 + Vite
* Backend aplikacyjny: Django + Django REST Framework
* Backend dialogowy: Rasa Open Source
* Moduł AI: Flask + Groq API
* Baza danych: PostgreSQL
* Języki programowania: Python, JavaScript
* Komunikacja między modułami: REST API

## Struktura projektu

```text
adhd-dialog-system/
├── ai_service/          # moduł AI oparty o Flask i Groq API
├── backend/             # Rasa, intencje, domena, akcje i modele dialogowe
├── django_backend/      # backend Django REST API
├── frontend/            # aplikacja webowa Vue
├── docker-compose.yml
└── README.md
```

## Wymagania środowiskowe

Przed uruchomieniem projektu należy zainstalować:

* Python 3.10 lub nowszy
* Node.js oraz npm
* PostgreSQL
* Git

Opcjonalnie:

* pgAdmin (do zarządzania bazą danych PostgreSQL)

## Konfiguracja bazy danych

Projekt wykorzystuje bazę danych PostgreSQL.

Przed pierwszym uruchomieniem należy:

1. Uruchomić serwer PostgreSQL.
2. Upewnić się, że serwer działa pod adresem:

```text
localhost:5433
```

3. Utworzyć bazę danych:

```sql
CREATE DATABASE adhd_dialog_db;
```

4. Skonfigurować połączenie z bazą danych w pliku:

```text
django_backend/config/settings.py
```

Przykładowa konfiguracja:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'adhd_dialog_db',
        'USER': 'postgres',
        'PASSWORD': 'twoje_haslo',
        'HOST': 'localhost',
        'PORT': '5433',
    }
}
```

5. Wykonać migracje Django:

```bash
cd django_backend

python manage.py migrate
```

## Instalacja zależności

### Django Backend

```bash
cd django_backend

python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt
```

### Rasa Backend

```bash
cd backend

python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt

rasa train
```

### AI Service

```bash
cd ai_service

python -m venv .venv_ai
.venv_ai\Scripts\activate

pip install -r requirements.txt
```

### Frontend

```bash
cd frontend

npm install
```

## Uruchamianie projektu

Projekt uruchamiany jest lokalnie z wykorzystaniem kilku niezależnych usług.

### Terminal 1 – Django Backend

```bash
cd django_backend

.venv\Scripts\activate

python manage.py runserver
```

Domyślny adres:

```text
http://127.0.0.1:8000
```

### Terminal 2 – Rasa Server

```bash
cd backend

.venv\Scripts\activate

rasa run --enable-api --cors "*"
```

Domyślny adres:

```text
http://localhost:5005
```

### Terminal 3 – Rasa Action Server

```bash
cd backend

.venv\Scripts\activate

rasa run actions
```

Domyślny adres:

```text
http://localhost:5055
```

### Terminal 4 – AI Service

```bash
cd ai_service

.venv_ai\Scripts\activate

python app.py
```

### Terminal 5 – Frontend

```bash
cd frontend

npm run dev
```

Po uruchomieniu wszystkich komponentów aplikacja będzie dostępna pod adresem wskazanym przez serwer Vite (najczęściej `http://localhost:5173`).

## Informacja dotycząca Docker

W projekcie znajdują się pliki Dockerfile oraz plik `docker-compose.yml`, przygotowane podczas wcześniejszych etapów prac nad systemem.

Ostateczna wersja projektu nie została wdrożona z wykorzystaniem konteneryzacji. System był rozwijany, uruchamiany oraz testowany lokalnie z wykorzystaniem oddzielnie uruchamianych usług.

Ze względu na złożoność konfiguracji środowiska Rasa, zależności związane z WSL oraz problemy występujące podczas uruchamiania Docker Desktop, konteneryzacja nie została wykorzystana w wersji końcowej projektu.

Rekomendowanym sposobem uruchamiania systemu jest uruchamianie poszczególnych komponentów lokalnie w osobnych terminalach.

## Autor

Katarzyna Bobińska

Wojskowa Akademia Techniczna
Wydział Cybernetyki
Standardy w Projektowaniu Systemów Dialogowych
