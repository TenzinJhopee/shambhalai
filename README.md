# བོད་ཀྱི་གཞས། — Tibetan AI Music Platform

> AI-powered Tibetan music generation platform. Built with Next.js, Django, Azure, and Meta's MusicGen.

## Tech Stack
| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14 (App Router) + TypeScript + Tailwind |
| Backend | Django 4.2 + Django REST Framework |
| AI Engine | Meta AudioCraft / MusicGen (fine-tuned) |
| Task Queue | Celery + Redis |
| Database | PostgreSQL (Azure DB) |
| Storage | Azure Blob Storage |
| Deployment | Azure App Service + Container Registry |
| CI/CD | GitHub Actions |

## Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/tibetan-ai-music.git
cd tibetan-ai-music

# 2. Copy env files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local

# 3. Start everything with Docker
docker-compose up -d

# 4. Run migrations
docker-compose exec backend python manage.py migrate

# 5. Create superuser
docker-compose exec backend python manage.py createsuperuser
```

## Access
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000/api
- **Django Admin**: http://localhost:8000/admin
- **API Docs**: http://localhost:8000/api/schema/swagger-ui/

## Project Structure
```
tibetan-ai-music/
├── frontend/          # Next.js app
├── backend/           # Django API + AI engine
├── docker/            # Dockerfiles
├── .github/workflows/ # CI/CD pipelines
└── docker-compose.yml
```

## Team
- Backend / AI / Azure — [Your Name]
- Frontend / CI/CD — [Friend's Name]

## License
MIT
