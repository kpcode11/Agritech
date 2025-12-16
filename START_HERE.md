# 🚀 Agro-Sentinel - Complete Startup Guide

## ✅ Pre-Setup Checklist

### Already Done ✓
- [x] Python virtual environment created
- [x] Python packages installed
- [x] API keys configured in `.env`
- [x] Backend code ready
- [x] Frontend created with Next.js

### What You Need to Do

#### 1. Verify Python Environment
```powershell
# Check if virtual environment is activated (you should see (venv) in your prompt)
# If not, activate it:
.\venv\Scripts\activate
```

#### 2. Test Backend API
```powershell
# Make sure you're in the project root: C:\Users\praja\OneDrive\Desktop\Agritech
# Start the backend server
python -m uvicorn backend.main:app --reload
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Test it:** Open http://localhost:8000 in your browser
- You should see: `{"status":"online","service":"Agro-Sentinel API",...}`

**View API Docs:** http://localhost:8000/docs

#### 3. Start Frontend (In a New Terminal)
```powershell
# Open a NEW PowerShell terminal (keep backend running in the first one)
cd C:\Users\praja\OneDrive\Desktop\Agritech\frontend

# Install Node.js dependencies (already done, but run if needed)
npm install

# Start the development server
npm run dev
```

**Expected Output:**
```
  ▲ Next.js 16.x.x
  - Local:        http://localhost:3000
  - Ready in Xms
```

**Open:** http://localhost:3000

---

## 🎯 Quick Start Commands

### Option A: Two Separate Terminals (Recommended)

**Terminal 1 - Backend:**
```powershell
cd C:\Users\praja\OneDrive\Desktop\Agritech
.\venv\Scripts\activate
python -m uvicorn backend.main:app --reload
```

**Terminal 2 - Frontend:**
```powershell
cd C:\Users\praja\OneDrive\Desktop\Agritech\frontend
npm run dev
```

### Option B: Single Command (Run Both Together)
```powershell
# From project root
cd C:\Users\praja\OneDrive\Desktop\Agritech
.\venv\Scripts\activate

# Start backend in background and frontend
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; .\venv\Scripts\activate; python -m uvicorn backend.main:app --reload"
cd frontend; npm run dev
```

---

## 🧪 Test the Full System

1. **Backend is running** → http://localhost:8000/docs
2. **Frontend is running** → http://localhost:3000

### Try the Multi-Agent Assessment:

1. Go to http://localhost:3000
2. You'll see the Agro-Sentinel dashboard
3. **Enter coordinates:**
   - Latitude: `19.0760` (Mumbai - default)
   - Longitude: `72.8777`
   - District: `Mumbai`
   - Crop Type: `cotton` or `rice`
4. Click **"🔍 Assess Risk"**
5. Watch the multi-agent system analyze:
   - 🛰️ Satellite data (NDVI)
   - ☁️ Weather conditions
   - 📰 Regional news

---

## 🔧 Troubleshooting

### Issue: "Module not found" (Python)
**Solution:**
```powershell
.\venv\Scripts\activate
pip install -r requirements.txt
```

### Issue: "npm command not found"
**Solution:** Install Node.js from https://nodejs.org/ (v18 or higher)

### Issue: "Port 8000 already in use"
**Solution:**
```powershell
# Find and kill the process
Get-Process -Name python | Stop-Process -Force
# Or change port in .env: APP_PORT=8001
```

### Issue: "Port 3000 already in use"
**Solution:**
```powershell
# Kill the process
netstat -ano | findstr :3000
# Note the PID and kill it
taskkill /PID <PID_NUMBER> /F
```

### Issue: Backend shows errors about API keys
**Solution:** Check `.env` file has valid API keys (yours look good!)

### Issue: Frontend can't connect to backend
**Solution:** 
- Make sure backend is running on port 8000
- Check CORS settings allow localhost:3000

---

## 📋 System Requirements

- **Python:** 3.13.x ✅ (You have this)
- **Node.js:** 18+ (Check with `node --version`)
- **RAM:** 4GB minimum
- **Internet:** Required for API calls

---

## 🎯 What Each Component Does

### Backend (Port 8000)
- **FastAPI** REST API
- **4 AI Agents:**
  - Satellite Scout (AgroMonitoring API)
  - Weather Validator (Open-Meteo API)
  - News Listener (Google News RSS)
  - Vision Doctor (Gemini AI)
- **LangGraph** orchestration

### Frontend (Port 3000)
- **Next.js** React application
- Clean dashboard UI
- Real-time risk visualization
- Farm location input
- Assessment results display

---

## 📝 Next Steps After Starting

1. **Test with your actual farm coordinates**
2. **Try different crop types**
3. **Upload leaf images** for disease detection
4. **Check the API docs** at http://localhost:8000/docs
5. **Monitor agent responses** in backend terminal logs

---

## 🆘 Need Help?

If something doesn't work:
1. Check both terminals for error messages
2. Verify API keys in `.env`
3. Ensure ports 3000 and 8000 are free
4. Make sure virtual environment is activated

---

**Ready to go! 🚀 Start with Terminal 1 (Backend) then Terminal 2 (Frontend)**
