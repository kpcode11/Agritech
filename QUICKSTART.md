# Agro-Sentinel - Quick Start Guide

## ✅ Current Project Structure

```
Agritech/
├── backend/          # Python FastAPI backend
│   ├── agents/       # Multi-agent AI system
│   ├── models/       # Data schemas
│   └── main.py       # API entry point
├── frontend/         # Next.js React frontend
└── requirements.txt  # Python dependencies
```

## 🚀 Start the Project

### 1. Start Backend (Terminal 1)

```powershell
# Activate virtual environment
.\venv\Scripts\activate

# Start FastAPI server
python -m uvicorn backend.main:app --reload
```

Backend will run at: **http://localhost:8000**
- API Docs: http://localhost:8000/docs

### 2. Start Frontend (Terminal 2)

```powershell
# Navigate to frontend
cd frontend

# Install dependencies (first time only)
npm install

# Start development server
npm run dev
```

Frontend will run at: **http://localhost:3000**

## 🔑 Configure API Keys

Edit `.env` file:

```env
GEMINI_API_KEY=your_gemini_key_here
AGROMONITORING_API_KEY=your_agromonitoring_key_here
```

Get keys from:
- **Gemini**: https://makersuite.google.com/app/apikey
- **AgroMonitoring**: https://agromonitoring.com/api

## 📝 Test the System

1. Open http://localhost:3000
2. Enter farm coordinates (default: Mumbai)
3. Select crop type
4. Click "Assess Risk"
5. View multi-agent analysis results!

## 🎯 Features

- **🛰️ Satellite Monitoring**: Real-time NDVI analysis
- **☁️ Weather Analysis**: Climate-based pest risk assessment
- **📰 News Tracking**: Regional outbreak alerts
- **👁️ Vision AI**: Leaf disease detection (coming soon)

## 📱 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/assess` | POST | Full threat assessment |
| `/satellite-check` | GET | Satellite data only |
| `/weather-check` | GET | Weather data only |
| `/diagnose-image` | POST | Image diagnosis |

---

**Ready to protect crops!** 🌾🤖
