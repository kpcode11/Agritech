# Agro-Sentinel Setup Guide

This guide will help you set up the Agro-Sentinel project step by step.

## 📋 Prerequisites

Before starting, ensure you have:
- Python 3.9 or higher
- Node.js 18+ (for frontend)
- Git
- A text editor (VS Code recommended)

## 🚀 Step-by-Step Setup

### **Step 1: Get API Keys**

You'll need free API keys from these services:

#### 1.1 Google Gemini API Key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key (starts with `AIza...`)

#### 1.2 AgroMonitoring API Key
1. Go to [AgroMonitoring](https://agromonitoring.com/api)
2. Sign up for a free account
3. Navigate to your dashboard
4. Copy your API key

### **Step 2: Install Python Dependencies**

Open a terminal in the project directory and run:

```bash
# Create a virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### **Step 3: Configure Environment Variables**

1. Copy the example environment file:
   ```bash
   copy .env.example .env
   ```

2. Edit `.env` file and add your API keys:
   ```env
   GEMINI_API_KEY=your_actual_gemini_api_key_here
   AGROMONITORING_API_KEY=your_actual_agromonitoring_key_here
   MONGODB_URI=mongodb://localhost:27017
   MONGODB_DB_NAME=agro_sentinel
   APP_HOST=0.0.0.0
   APP_PORT=8000
   DEBUG=True
   FRONTEND_URL=http://localhost:3000
   ```

### **Step 4: Test the Agents**

Run the test script to verify all agents are working:

```bash
python test_agents.py
```

You should see output showing:
- ✅ Satellite Scout fetching NDVI data
- ✅ Climate Validator getting weather data
- ✅ Community Listener searching news

### **Step 5: Start the Backend Server**

```bash
# Make sure you're in the project root directory
python -m uvicorn backend.main:app --reload
```

The API will be available at: `http://localhost:8000`

Open your browser and visit:
- **API Docs**: http://localhost:8000/docs (Interactive Swagger UI)
- **Health Check**: http://localhost:8000/

### **Step 6: Test API Endpoints**

You can test the API using the Swagger UI at http://localhost:8000/docs

#### Example: Test Full Assessment
```bash
# Using PowerShell
Invoke-RestMethod -Uri "http://localhost:8000/assess?latitude=20.0&longitude=73.7&district=Nashik&state=Maharashtra&crop_type=grape" -Method POST
```

#### Example: Test Satellite Check
```bash
Invoke-RestMethod -Uri "http://localhost:8000/satellite-check?latitude=20.0&longitude=73.7" -Method GET
```

## 🧪 Testing Individual Agents

### Test Satellite Agent
```python
python -c "
import asyncio
from backend.models.schemas import Location
from backend.agents.satellite_agent import satellite_agent

async def test():
    loc = Location(latitude=20.0, longitude=73.7)
    data = await satellite_agent.get_ndvi_data(loc)
    print(f'NDVI: {data.ndvi if data else 'No data'}')

asyncio.run(test())
"
```

### Test Weather Agent
```python
python -c "
import asyncio
from backend.models.schemas import Location
from backend.agents.climate_agent import climate_agent

async def test():
    loc = Location(latitude=20.0, longitude=73.7)
    data = await climate_agent.get_weather_data(loc)
    print(f'Temp: {data.temperature}°C, Humidity: {data.humidity}%' if data else 'No data')

asyncio.run(test())
"
```

## 📁 Project Structure

```
Agritech/
├── backend/
│   ├── agents/
│   │   ├── satellite_agent.py    # Agent 1: Satellite Scout
│   │   ├── climate_agent.py      # Agent 2: Climate Validator
│   │   ├── news_agent.py         # Agent 3: Community Listener
│   │   ├── vision_agent.py       # Agent 4: Vision Doctor
│   │   └── orchestrator.py       # LangGraph orchestration
│   ├── models/
│   │   └── schemas.py            # Data models
│   ├── config.py                 # Configuration
│   └── main.py                   # FastAPI app
├── test_agents.py                # Agent testing script
├── requirements.txt              # Python dependencies
├── .env                          # Environment variables (create this)
├── .env.example                  # Example environment file
└── README.md                     # Project documentation
```

## 🎯 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/assess` | POST | Full multi-agent threat assessment |
| `/diagnose-image` | POST | Disease diagnosis from image |
| `/satellite-check` | GET | Quick satellite health check |
| `/weather-check` | GET | Quick weather check |

## 🐛 Troubleshooting

### Issue: "Module not found" errors
**Solution**: Make sure you're in the project root and virtual environment is activated.

### Issue: "Invalid API key"
**Solution**: Double-check your `.env` file has correct API keys without extra spaces.

### Issue: "No satellite data available"
**Solution**: 
1. Verify your AgroMonitoring API key is valid
2. Try different coordinates (some areas may not have recent Sentinel-2 data)
3. Wait a few minutes and try again (API may have rate limits)

### Issue: "Weather data not loading"
**Solution**: Open-Meteo API is free and doesn't require a key. Check your internet connection.

## 📝 Next Steps

1. **Test with Real Coordinates**: Use your actual farm coordinates
2. **Upload Test Images**: Try the `/diagnose-image` endpoint with plant photos
3. **Frontend Development**: Create a React/Next.js frontend (coming soon)
4. **MongoDB Integration**: Set up MongoDB for storing farm profiles and historical data
5. **Voice Assistant**: Add Edge-TTS for audio responses in regional languages

## 🎥 Demo Flow

1. Start the backend server
2. Open http://localhost:8000/docs
3. Try the `/assess` endpoint with:
   - Latitude: 20.0
   - Longitude: 73.7
   - District: Nashik
   - State: Maharashtra
   - Crop Type: grape
4. Watch the multi-agent system analyze threats!

## 🤝 Contributing

See the main README.md for contribution guidelines.

## 📧 Support

If you encounter issues, please check:
1. All dependencies are installed
2. API keys are correct in `.env`
3. You're running commands from the project root
4. Virtual environment is activated

---

**Ready to protect crops with AI!** 🌾🤖
