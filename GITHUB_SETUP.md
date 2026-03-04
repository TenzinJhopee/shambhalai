# 🚀 GitHub Setup Guide — Tibetan AI Music

## Step 1 — Create GitHub Repository

```bash
# On GitHub.com → New Repository
# Name: tibetan-ai-music
# Visibility: Private (recommended for portfolio project)
# Do NOT initialize with README (we have one)
```

## Step 2 — Push This Boilerplate

```bash
cd tibetan-ai-music
git init
git add .
git commit -m "🎵 Initial project boilerplate"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/tibetan-ai-music.git
git push -u origin main
```

## Step 3 — Branch Strategy

```bash
# Create branches
git checkout -b develop          # integration branch
git checkout -b feature/backend  # your branch (Django + AI)
git checkout -b feature/frontend # friend's branch (Next.js)

# Push branches
git push origin develop feature/backend feature/frontend
```

### Workflow
```
main          ← production (auto-deploys to Azure)
  └─ develop  ← staging (merge features here first)
       ├─ feature/backend   ← your work
       ├─ feature/frontend  ← friend's work
       └─ feature/auth      ← shared feature branches
```

## Step 4 — GitHub Secrets (for CI/CD)

Go to: **GitHub → Settings → Secrets and Variables → Actions**

Add these secrets:
| Secret Name | Value |
|-------------|-------|
| `ACR_LOGIN_SERVER` | `yourregistry.azurecr.io` |
| `ACR_USERNAME` | Azure Container Registry username |
| `ACR_PASSWORD` | Azure Container Registry password |
| `AZURE_BACKEND_PUBLISH_PROFILE` | Download from Azure App Service |
| `AZURE_FRONTEND_PUBLISH_PROFILE` | Download from Azure App Service |
| `AZURE_WORKER_PUBLISH_PROFILE` | Download from Azure App Service |

## Step 5 — Branch Protection Rules

Go to: **GitHub → Settings → Branches**

- Protect `main`:
  - ✅ Require pull request before merging
  - ✅ Require status checks (CI must pass)
  - ✅ Require 1 approval (your friend reviews your PR, you review hers)

## Step 6 — Project Board

Go to: **GitHub → Projects → New Project**

Use the **Board** view with columns:
- 📋 Backlog
- 🚧 In Progress  
- 👀 In Review
- ✅ Done

Pin the project board to the repo for easy access.

## Step 7 — Issue Labels

Create these labels:
- `backend` (blue) — Django/AI tasks
- `frontend` (green) — Next.js tasks  
- `ci-cd` (orange) — DevOps tasks
- `ai-model` (purple) — MusicGen tasks
- `bug` (red) — bugs
- `priority: high` (red outline)

## Daily Workflow

```bash
# Morning: pull latest
git checkout develop
git pull origin develop

# Work on your feature
git checkout feature/backend
git pull origin develop  # keep in sync

# ... make changes ...
git add .
git commit -m "feat(music): add Celery generation task"
git push origin feature/backend

# Open PR: feature/backend → develop
# Ask friend to review → merge → CI runs automatically
```

## Commit Message Convention

```
feat(scope): description     ← new feature
fix(scope): description      ← bug fix
refactor(scope): description ← refactor
docs: description            ← documentation
chore: description           ← maintenance

Examples:
feat(ai): add MusicGen Tibetan fine-tuning wrapper
fix(api): handle Celery timeout for long tracks
feat(ui): add waveform visualizer component
chore(docker): add GPU worker Dockerfile
```
