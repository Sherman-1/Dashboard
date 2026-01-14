# Deployment Guide

## Quick Deploy to Render.com

### Step 1: Push to GitHub
```bash
cd /Users/simonherman/Documents/Dashboard
git init
git add .
git commit -m "Initial commit - Microprotein Dashboard"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/Dashboard.git
git push -u origin main
```

### Step 2: Deploy Backend on Render

1. Go to [render.com](https://render.com) → Sign in with GitHub
2. Click **"New +"** → **"Web Service"**
3. Connect your `Dashboard` repository
4. Configure:
   - **Name**: `microprotein-api`
   - **Root Directory**: `backend`
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r ../requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Click **"Create Web Service"**
6. Wait for deploy → Note the URL (e.g., `https://microprotein-api.onrender.com`)

### Step 3: Deploy Frontend on Render

1. Click **"New +"** → **"Static Site"**
2. Connect the same `Dashboard` repository
3. Configure:
   - **Name**: `microprotein-dashboard`
   - **Root Directory**: `frontend`
   - **Build Command**: `npm install && npm run build`
   - **Publish Directory**: `dist`
4. Add Environment Variable:
   - **Key**: `VITE_API_URL`
   - **Value**: `https://microprotein-api.onrender.com/api` (use YOUR backend URL)
5. Click **"Create Static Site"**

### Step 4: Share!

Your dashboard will be live at something like:
`https://microprotein-dashboard.onrender.com`

---

## Important Notes

- **Cold Starts**: Free tier sleeps after 15min inactivity. First load takes ~30s.
- **CSV Data**: The 4 CSV files are bundled with the backend and auto-load on startup.
- **CORS**: Already configured to allow all origins.

## Alternative: One-Click Deploy (Blueprint)

If you prefer, the `render.yaml` file in this repo allows one-click deployment:
1. Push to GitHub
2. Go to Render Dashboard → **"Blueprints"** → **"New Blueprint Instance"**
3. Connect repo → Both services deploy automatically!

(Note: You'll still need to update the frontend's `VITE_API_URL` after backend deploys)
