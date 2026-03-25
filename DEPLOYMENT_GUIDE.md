# 🚀 MLOps Deployment Guide
## Docker Compose → Cloud → CI/CD

---

## 📁 REQUIRED FOLDER STRUCTURE

Organise your project like this on your PC:

```
mlops_project/                    ← ROOT (one GitHub repo)
├── docker-compose.yml            ← runs everything together
├── .env.example                  ← copy to .env and fill in
├── .gitignore
├── .github/
│   └── workflows/
│       └── deploy.yml            ← CI/CD pipeline
│
├── nutritrack/                   ← NutriTrack app
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app.py
│   └── templates/
│       └── index.html
│
└── language_detector/            ← Language Detector app
    ├── Dockerfile
    ├── requirements.txt
    └── app/
        ├── main.py
        └── model/
            ├── model.py
            └── trained_pipeline-0.1.0.pkl
```

---

## 🐙 STEP 1 — DOCKER COMPOSE (Run all apps with one command)

### Setup
```cmd
cd mlops_project
copy .env.example .env
```
Edit `.env` and set your SQL Server password.

### Run ALL apps with one command
```cmd
docker-compose up --build
```

### Run in background (detached)
```cmd
docker-compose up --build -d
```

### Your apps will be live at:
| App | URL | Docs |
|-----|-----|------|
| NutriTrack | http://localhost:8000 | http://localhost:8000/docs |
| Language Detector | http://localhost:8001 | http://localhost:8001/docs |
| SQL Server | localhost:1433 | Connect via SSMS |

### Useful Docker Compose commands
```cmd
docker-compose ps              # see all running services
docker-compose logs            # see all logs
docker-compose logs nutritrack # logs for one service
docker-compose stop            # stop all services
docker-compose down            # stop and remove containers
docker-compose down -v         # also delete volumes (data)
docker-compose restart         # restart all services
```

---

## ☁️ STEP 2 — DEPLOY TO CLOUD

### ─────────────────────────────────────────
### OPTION A — Render.com (FREE, Recommended)
### ─────────────────────────────────────────

**Step 1 — Push to GitHub** (see Step 3 below first)

**Step 2 — Deploy NutriTrack**
1. Go to https://render.com → Sign in
2. New → Web Service → Connect GitHub repo
3. Select your repo, set:
   - Root Directory: `nutritrack`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
4. Click Create Web Service
5. Live at: `https://nutritrack-xxxx.onrender.com`

**Step 3 — Deploy Language Detector**
1. New → Web Service → same repo
2. Set:
   - Root Directory: `language_detector`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. Live at: `https://language-detector-xxxx.onrender.com`

**Get Deploy Hooks (for CI/CD)**
- Go to each service → Settings → Deploy Hook → Copy URL
- Add to GitHub Secrets as `RENDER_DEPLOY_HOOK_NUTRITRACK` and `RENDER_DEPLOY_HOOK_LANGUAGE`

---

### ─────────────────────────────────────────
### OPTION B — Railway.app (FREE tier, fastest)
### ─────────────────────────────────────────

**Deploy NutriTrack**
1. Go to https://railway.app → New Project
2. Deploy from GitHub repo
3. Add service → select repo
4. Set variables:
   - ROOT_DIRECTORY: `nutritrack`
   - START COMMAND: `uvicorn app:app --host 0.0.0.0 --port $PORT`
5. Generate domain → Live!

**Deploy Language Detector**
1. Add another service to same project
2. ROOT_DIRECTORY: `language_detector`
3. START COMMAND: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

**Deploy SQL Server on Railway**
1. New service → Database → add plugin
2. Search "MSSQL" or use custom Docker image:
   - Image: `mcr.microsoft.com/mssql/server:2022-latest`
   - Variables: `ACCEPT_EULA=Y`, `SA_PASSWORD=YourPassword123!`

---

### ─────────────────────────────────────────
### OPTION C — Azure (Enterprise grade)
### ─────────────────────────────────────────

**Prerequisites**
```cmd
# Install Azure CLI
winget install Microsoft.AzureCLI

# Login
az login
```

**Step 1 — Create Resource Group**
```cmd
az group create --name mlops-rg --location southeastasia
```

**Step 2 — Create Container Registry (ACR)**
```cmd
az acr create --resource-group mlops-rg --name mlopRegistry --sku Basic
az acr login --name mlopRegistry
```

**Step 3 — Build & Push images to ACR**
```cmd
# NutriTrack
docker build -t mlopRegistry.azurecr.io/nutritrack:latest ./nutritrack
docker push mlopRegistry.azurecr.io/nutritrack:latest

# Language Detector
docker build -t mlopRegistry.azurecr.io/language-detector:latest ./language_detector
docker push mlopRegistry.azurecr.io/language-detector:latest
```

**Step 4 — Deploy to Azure Container Apps**
```cmd
# Install extension
az extension add --name containerapp

# Create environment
az containerapp env create --name mlops-env --resource-group mlops-rg --location southeastasia

# Deploy NutriTrack
az containerapp create \
  --name nutritrack \
  --resource-group mlops-rg \
  --environment mlops-env \
  --image mlopRegistry.azurecr.io/nutritrack:latest \
  --target-port 8000 \
  --ingress external \
  --min-replicas 1

# Deploy Language Detector
az containerapp create \
  --name language-detector \
  --resource-group mlops-rg \
  --environment mlops-env \
  --image mlopRegistry.azurecr.io/language-detector:latest \
  --target-port 80 \
  --ingress external \
  --min-replicas 1
```

**Step 5 — Deploy SQL Server on Azure**
```cmd
az sql server create \
  --name mlops-sqlserver \
  --resource-group mlops-rg \
  --location southeastasia \
  --admin-user sqladmin \
  --admin-password YourPassword123!

az sql db create \
  --resource-group mlops-rg \
  --server mlops-sqlserver \
  --name mlopsdb \
  --edition Basic
```

---

## 🔄 STEP 3 — CI/CD PIPELINE (Auto deploy on code push)

### Push your project to GitHub

```cmd
cd mlops_project

git init
git add .
git commit -m "Initial commit — MLOps project"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/mlops-project.git
git push -u origin main
```

### Add GitHub Secrets
Go to your repo → Settings → Secrets and variables → Actions → New secret

| Secret Name | Value |
|-------------|-------|
| `RENDER_DEPLOY_HOOK_NUTRITRACK` | Render deploy hook URL for NutriTrack |
| `RENDER_DEPLOY_HOOK_LANGUAGE` | Render deploy hook URL for Language Detector |

### How the CI/CD pipeline works

Every time you push code to `main`:

```
git push origin main
        ↓
GitHub Actions triggers automatically
        ↓
Job 1: 🔨 Build & Test
  → Install dependencies
  → Run import tests
  → Verify apps load correctly
        ↓
Job 2: 🐳 Docker Build
  → Build NutriTrack image
  → Build Language Detector image
  → Verify both build successfully
        ↓
Job 3: ☁️ Deploy to Render
  → Trigger Render deploy hook for NutriTrack
  → Trigger Render deploy hook for Language Detector
        ↓
Job 4: 📣 Notify
  → Print pipeline summary
```

### Test the pipeline
```cmd
# Make a small change
echo "# Updated" >> README.md
git add .
git commit -m "Test CI/CD pipeline"
git push origin main
```

Then go to your repo → Actions tab → watch it run live!

---

## 📊 SUMMARY — All services running

| Service | Local | Render | Railway | Azure |
|---------|-------|--------|---------|-------|
| NutriTrack | :8000 | ✅ Free | ✅ Free | ✅ Paid |
| Language Detector | :8001 | ✅ Free | ✅ Free | ✅ Paid |
| SQL Server | :1433 | ❌ N/A | ✅ Plugin | ✅ Paid |
| CI/CD | GitHub Actions | ✅ Deploy Hook | ✅ Auto | ✅ Azure DevOps |
