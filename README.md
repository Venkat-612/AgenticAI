Agentic AI Insights Generator
=============================

FastAPI service that analyzes a student's academic and extracurricular profile and suggests multi-direction career/talent pathways with actionable roadmaps. Uses a lightweight RAG over CSV datasets with FAISS + SentenceTransformers.

Quickstart (Local)
------------------

### Windows (PowerShell)
```powershell
# 1. Activate virtual environment
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the API
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### macOS / Linux
```bash
# 1. Activate virtual environment
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the API
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Try endpoints
```bash
curl http://localhost:8000/student/CSE22001/profile
curl http://localhost:8000/student/CSE22001/employment-stats
curl http://localhost:8000/student/CSE22001/multi-path-suggestions
curl http://localhost:8000/student/CSE22001/roadmap
```

Or open in browser: **http://localhost:8000**

Deployment
----------

### Option 1: Deploy to Render (Free Tier - Recommended)

1. **Push to GitHub** (if not already done):
   ```bash
   git add .
   git commit -m "Add deployment config"
   git push origin main
   ```

2. **Create a Render account** at https://render.com

3. **Deploy the app**:
   - Go to Dashboard → New → Web Service
   - Connect your GitHub repo
   - Configure:
     - **Name**: `agentic-ai-insights`
     - **Environment**: `Python 3.10`
     - **Build command**: `pip install -r requirements.txt`
     - **Start command**: `gunicorn -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:$PORT app.main:app`
     - **Free plan**: Select "Free"
   - Click "Deploy Web Service"

4. **Your live URL** will be: `https://agentic-ai-insights.onrender.com`

### Option 2: Deploy to Railway (Free Trial - $5/month)

1. **Push to GitHub**

2. **Create Railway account** at https://railway.app

3. **Connect GitHub repo** and select your project

4. **Railway auto-detects** `requirements.txt` and `Procfile`

5. **Your live URL** will be auto-generated, e.g., `https://your-app.railway.app`

### Option 3: Deploy to Heroku (Paid - ~$7/month minimum)

1. **Install Heroku CLI**

2. **Login and create app**:
   ```bash
   heroku login
   heroku create agentic-ai-insights
   ```

3. **Deploy**:
   ```bash
   git push heroku main
   ```

### Option 4: Deploy with Docker (Any cloud or local)

**Dockerfile**:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Build and run**:
```bash
docker build -t agentic-ai .
docker run -p 8000:8000 agentic-ai
```

**Deploy to Google Cloud Run, AWS, or Azure** using your Docker image.

Notes
-----
- The vector index is built automatically on first query and cached in `vectors/`.
- Update CSVs in `data/` to add more students, employment stats, scholarships, and events.
- You can change the embedding model via `EMBEDDING_MODEL` env var.
- On Render/Railway free tier, the app may sleep after 15 min of inactivity; wake it by making a request.

