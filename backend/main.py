"""
Main FastAPI Application
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from backend.config import settings
from backend.models.schemas import Location, ThreatAssessment
from backend.agents.orchestrator import orchestrator

# Initialize FastAPI app
app = FastAPI(
    title="Agro-Sentinel API",
    description="AI-Powered Multi-Agent Surveillance System for Proactive Crop Protection",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "online",
        "service": "Agro-Sentinel API",
        "version": "1.0.0",
        "agents": ["satellite_scout", "climate_validator", "community_listener", "vision_doctor"]
    }


@app.post("/assess", response_model=ThreatAssessment)
async def assess_farm_threat(
    latitude: float,
    longitude: float,
    crop_type: str = "",
    district: Optional[str] = None,
    state: Optional[str] = None,
    image: Optional[UploadFile] = File(None)
):
    """
    Run complete multi-agent threat assessment for a farm.
    
    Args:
        latitude: Farm latitude
        longitude: Farm longitude
        crop_type: Type of crop (e.g., "rice", "wheat", "cotton")
        district: District name (for news search)
        state: State name (for news search)
        image: Optional plant/leaf image for disease detection
        
    Returns:
        Complete threat assessment with recommendations
    """
    try:
        # Create location object
        location = Location(
            latitude=latitude,
            longitude=longitude,
            district=district,
            state=state
        )
        
        # Read image data if provided
        image_data = None
        if image:
            image_data = await image.read()
        
        # Run orchestrator
        assessment = await orchestrator.run_full_assessment(
            location=location,
            crop_type=crop_type,
            image_data=image_data
        )
        
        return assessment
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Assessment failed: {str(e)}")


@app.post("/diagnose-image")
async def diagnose_plant_image(
    image: UploadFile = File(...),
    crop_type: str = ""
):
    """
    Quick disease diagnosis from plant image only.
    
    Args:
        image: Plant/leaf image
        crop_type: Type of crop (optional)
        
    Returns:
        Disease detection result
    """
    try:
        from backend.agents.vision_agent import vision_agent
        
        image_data = await image.read()
        
        detection = await vision_agent.analyze_image(image_data, crop_type)
        
        if not detection:
            raise HTTPException(status_code=500, detail="Image analysis failed")
        
        result = vision_agent.analyze_threat(detection)
        
        return {
            "status": "success",
            "diagnosis": detection,
            "threat_assessment": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Diagnosis failed: {str(e)}")


@app.get("/satellite-check")
async def check_satellite_data(latitude: float, longitude: float):
    """Quick satellite health check for a location."""
    try:
        from backend.agents.satellite_agent import satellite_agent
        
        location = Location(latitude=latitude, longitude=longitude)
        satellite_data = await satellite_agent.get_ndvi_data(location)
        
        if not satellite_data:
            return {"status": "no_data", "message": "No satellite data available for this location"}
        
        result = satellite_agent.analyze_threat(satellite_data)
        
        return {
            "status": "success",
            "satellite_data": satellite_data,
            "analysis": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Satellite check failed: {str(e)}")


@app.get("/weather-check")
async def check_weather(latitude: float, longitude: float):
    """Quick weather and climate check for a location."""
    try:
        from backend.agents.climate_agent import climate_agent
        
        location = Location(latitude=latitude, longitude=longitude)
        weather_data = await climate_agent.get_weather_data(location)
        
        if not weather_data:
            return {"status": "no_data", "message": "No weather data available"}
        
        result = climate_agent.analyze_threat(weather_data)
        
        return {
            "status": "success",
            "weather_data": weather_data,
            "analysis": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Weather check failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug
    )
