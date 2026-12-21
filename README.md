# AI IT Helpdesk — Django + Ollama + Llama 3.1

Starter application with Django authentication, conversation history, local Ollama inference and human-support ticket escalation.

## Requirements
- Python 3.11+
- Ollama installed and running
- Hardware capable of running the selected Llama 3.1 model

## Setup

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

# Copy .env.example to .env and set a strong DJANGO_SECRET_KEY
# Windows: Copy-Item .env.example .env
# macOS/Linux: cp .env.example .env

ollama pull llama3.1:8b

# In another terminal, if Ollama is not already running:
ollama serve

python manage.py makemigrations helpdesk
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
## using Gunicorn to run the app
gunicorn --bind 0.0.0.0:8000 config.wsgi

Open http://127.0.0.1:8000/ and sign in with the superuser account.
Admin: http://127.0.0.1:8000/admin/

## Flow
1. User signs in and opens AI Support.
2. Django stores the user's message.
3. `helpdesk/services/ollama_service.py` sends recent conversation context to Ollama's `/api/chat` endpoint.
4. The response is stored and displayed in the chat.
5. The user can request human support; staff review tickets in Django Admin.

## Before production
Use PostgreSQL, HTTPS, secure cookies, a strong secret key, restricted `ALLOWED_HOSTS`, backups, logging, rate limiting, and role-based access controls. Add retention controls and review privacy requirements. The AI only provides advice; it does not remotely execute commands or modify devices. The starter uses Bootstrap CDN; serve Bootstrap locally for offline deployments.
