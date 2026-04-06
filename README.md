# AI User Interview App

Django-based AI interview application that allows users to create personal AI personas with custom knowledge bases. The AI answers questions strictly using the user's uploaded knowledge via a RAG (Retrieval-Augmented Generation) pipeline.

## Features

- **User Authentication** - Register, login, logout with session-based auth
- **Knowledge Base Management** - CRUD operations for uploading and managing knowledge
- **RAG Pipeline** - AI responses generated using only the user's knowledge base
- **Private Chat** - Chat with your AI persona using your knowledge
- **Public Chat** - Share public chat URLs so others can interact with your AI
- **Multi-User Isolation** - Strict knowledge isolation between users
- **REST API** - Full API endpoints for all features
- **Admin Panel** - Manage users, knowledge, and chat sessions

## Tech Stack

- **Backend**: Django 6.0, Django REST Framework
- **Database**: SQLite (dev) / PostgreSQL with pgvector (prod)
- **AI**: Ollama (local LLM)
- **Embeddings**: nomic-embed-text
- **Chat Model**: llama3

## Prerequisites

- Python 3.13+
- Ollama running locally with `nomic-embed-text` and `llama3` models

## Quick Start

### Local Development

1. **Clone and setup**:
```bash
cd interviewer
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. **Configure environment**:
```bash
cp .env.example .env
# Edit .env with your settings
```

3. **Run migrations**:
```bash
python manage.py migrate
```

4. **Create superuser**:
```bash
python manage.py createsuperuser
```

5. **Run development server**:
```bash
python manage.py runserver
```

6. **Access the app**:
- Web UI: http://localhost:8000
- Admin: http://localhost:8000/admin

### Docker

```bash
docker-compose up --build
```

## Project Structure

```
interviewer/
├── config/              # Django project settings
│   ├── settings.py      # Main settings
│   └── urls.py          # Root URL configuration
├── accounts/            # User authentication app
│   ├── models.py        # Custom User model
│   ├── views.py         # Login/Register views
│   ├── api_views.py     # REST API endpoints
│   └── serializers.py   # DRF serializers
├── knowledge/           # Knowledge base app
│   ├── models.py        # Knowledge model
│   ├── views.py         # CRUD views
│   ├── api_views.py     # REST API endpoints
│   ├── services/        # Embedding & similarity services
│   └── serializers.py   # DRF serializers
├── chat/                # Chat system app
│   ├── models.py        # ChatSession & Message models
│   ├── views.py         # Chat views
│   ├── api_views.py     # REST API endpoints
│   ├── services/        # RAG pipeline service
│   └── serializers.py   # DRF serializers
├── templates/           # HTML templates
├── static/              # CSS/JS files
└── media/               # Uploaded files
```

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/accounts/api/register/` | Register new user |
| POST | `/accounts/api/login/` | Login |
| POST | `/accounts/api/logout/` | Logout |
| GET/PUT | `/accounts/api/me/` | Get/update current user |

### Knowledge
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/knowledge/api/` | List user's knowledge |
| POST | `/knowledge/api/` | Create knowledge |
| GET | `/knowledge/api/<id>/` | Get knowledge detail |
| PUT/PATCH | `/knowledge/api/<id>/` | Update knowledge |
| DELETE | `/knowledge/api/<id>/` | Delete knowledge |

### Chat
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/chat/api/sessions/` | List chat sessions |
| POST | `/chat/api/sessions/` | Create session |
| GET | `/chat/api/sessions/<id>/` | Get session detail |
| DELETE | `/chat/api/sessions/<id>/` | Delete session |
| GET | `/chat/api/sessions/<id>/messages/` | Get messages |
| POST | `/chat/api/sessions/<id>/send/` | Send message |
| GET/POST | `/chat/api/public/<id>/` | Public chat |

## Environment Variables

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_ENGINE=sqlite
DB_NAME=interviewer
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
OLLAMA_CHAT_MODEL=llama3
```

## Testing

```bash
python manage.py test
```

## Security Features

- CSRF protection on all forms
- Session-based authentication
- User knowledge isolation
- Input sanitization to prevent prompt injection
- Rate limiting on API endpoints
- XSS and content-type security headers

## License

MIT
