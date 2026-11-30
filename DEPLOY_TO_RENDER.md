# 🌐 Deploying SalesFlow AI to Render, Docker & Firebase Hosting

This project is configured for GitHub CI, containerized deployment on **Render** (recommended for full Python/Gradio/FastAPI + SQLite runtime), and optional **Firebase Hosting** for the static portal front-end.

---

## ⚡ Option 1: Deploy Full Stack to Render (Recommended)

### Step 1: Push your code to GitHub
```bash
git add .
git commit -m "Production ready: Render/Firebase compatible platform and verified workflows"
git push origin main
```

### Step 2: Create Web Service on Render
1. Go to [https://dashboard.render.com/](https://dashboard.render.com/) and sign in with GitHub.
2. Click **New +** → **Blueprint** (to use [`render.yaml`](render.yaml) automatically) or **Web Service**.
3. Select your GitHub repository.

### Step 3: Manual Web Service Settings (if not using Blueprint)
- **Name:** `salesflow-ai-crm`
- **Branch:** `main`
- **Runtime:** `Docker` (uses [`Dockerfile`](Dockerfile)) or `Python 3`
- **Build Command (Python runtime):** `pip install --upgrade pip && pip install -r requirements.txt`
- **Start Command:** `python app.py`
- **Health Check Path:** `/health`
- **Plan:** Free / Starter

### Step 4: Environment Variables
`render.yaml` pre-configures non-secret defaults and auto-generates `API_AUTH_TOKEN` and `WEBHOOK_HMAC_SECRET`. Add any optional secrets in the Render Dashboard:

| Key | Value | Description |
|---|---|---|
| `ENVIRONMENT` | `production` | Enables production auth guards |
| `AI_PROVIDER` | `gemini` | Primary AI provider (`gemini` or `groq`) |
| `AI_HIGH_LOAD_FALLBACK` | `true` | Deterministic fallback if LLM quota is exhausted |
| `WEB_CONCURRENCY` | `1` | Safe memory footprint for 512MB instances |
| `API_AUTH_TOKEN` | *(auto-generated)* | Bearer/`X-API-Key` token for HITL mutating endpoints |
| `WEBHOOK_HMAC_SECRET` | *(auto-generated)* | Shared secret / HMAC key for `POST /webhook/n8n` |
| `GEMINI_API_KEY` | *(Optional)* | Google Gemini API key for live LLM calls |
| `SMTP_HOST` / `SMTP_PORT` | `smtp.gmail.com` / `587` | Optional SMTP relay host & port |
| `SMTP_USER` / `SMTP_PASSWORD` | *(Optional)* | Set in Render Dashboard (never commit to Git) |

---

## 🔥 Option 2: Firebase Hosting + Cloud Run / Render Backend

Firebase Hosting serves static sites (`firebase_public/`), while the Python + Gradio + FastAPI backend runs in Docker (on Render or Google Cloud Run):

1. Deploy the backend container to Render (`render.yaml`) or Cloud Run (`Dockerfile`).
2. Copy `.firebaserc.example` to `.firebaserc` and set your Firebase project ID.
3. Deploy the static portal to Firebase Hosting:
   ```bash
   firebase deploy --only hosting
   ```
4. Set `FIREBASE_HOSTING_URL=https://your-project.web.app` on your backend so CORS allows browser requests from Firebase Hosting, or add a Cloud Run `rewrites` block inside `firebase.json`.

---

## 🔍 Available Endpoints

Once deployed, your service URL exposes:
1. **Gradio Dashboard:** `/` (6 core N8N workflows / 72 nodes, 12 industry workflows, CRM Kanban, HITL Gate, ROI Simulator, AI Copilot, Battlecards)
2. **Swagger API Docs:** `/docs`
3. **HITL Supervisory API:** `/api/hitl/pending`, `/api/hitl/approve`, `/api/hitl/reject`, `/api/hitl/edit`
4. **Live Webhook Receiver:** `/webhook/n8n`
5. **Health Check Probe:** `/health` (HTTP 200)

